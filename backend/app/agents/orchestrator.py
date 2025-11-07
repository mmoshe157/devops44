"""
Task orchestrator using LangGraph to coordinate multiple agents
"""
from typing import Dict, Any, Optional
from langgraph.graph import StateGraph, END
# from langgraph.checkpoint.postgres import PostgresSaver  # Not available in current version
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.base import AgentState, BaseAgent
from app.agents.planner import PlannerAgent
from app.agents.devops import DevOpsAgent
from app.agents.it_agent import ITAgent
from app.agents.validation import ValidationAgent
from app.agents.debug import DebugAgent
from app.core.config import settings


class TaskOrchestrator:
    """
    Orchestrates task execution across multiple specialized agents
    """

    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

        # Initialize agents
        self.planner = PlannerAgent()
        self.devops_agent = DevOpsAgent()
        self.it_agent = ITAgent()
        self.validation_agent = ValidationAgent()
        self.debug_agent = DebugAgent()

        # Build the graph
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph workflow
        """
        # Create the graph
        workflow = StateGraph(AgentState)

        # Add agent nodes
        workflow.add_node("planner", self.planner.execute)
        workflow.add_node("devops", self.devops_agent.execute)
        workflow.add_node("it", self.it_agent.execute)
        workflow.add_node("validation", self.validation_agent.execute)
        workflow.add_node("debug", self.debug_agent.execute)

        # Set entry point
        workflow.set_entry_point("planner")

        # Define edges (workflow routing)
        workflow.add_conditional_edges(
            "planner",
            self._route_after_planning,
            {
                "devops": "devops",
                "it": "it",
                "error": "debug",
            }
        )

        workflow.add_conditional_edges(
            "devops",
            self._route_after_execution,
            {
                "validation": "validation",
                "error": "debug",
            }
        )

        workflow.add_conditional_edges(
            "it",
            self._route_after_execution,
            {
                "validation": "validation",
                "error": "debug",
            }
        )

        workflow.add_conditional_edges(
            "validation",
            self._route_after_validation,
            {
                "complete": END,
                "retry": "planner",
                "error": "debug",
            }
        )

        workflow.add_conditional_edges(
            "debug",
            self._route_after_debug,
            {
                "rollback": "validation",
                "retry": "planner",
                "end": END,
            }
        )

        # Compile the graph
        # TODO: Add PostgreSQL checkpointer when langgraph.checkpoint.postgres is available
        # checkpointer = PostgresSaver.from_conn_string(settings.DATABASE_URL_SYNC)
        # compiled_graph = workflow.compile(checkpointer=checkpointer)
        compiled_graph = workflow.compile()

        return compiled_graph

    def _route_after_planning(self, state: AgentState) -> str:
        """
        Route to appropriate execution agent after planning
        """
        if state["errors"]:
            return "error"

        task_type = state["task_type"]
        if task_type == "devops":
            return "devops"
        elif task_type == "it":
            return "it"
        else:
            # For hybrid tasks, start with devops (can be enhanced later)
            return "devops"

    def _route_after_execution(self, state: AgentState) -> str:
        """
        Route to validation or error handling after execution
        """
        if state["errors"]:
            return "error"
        return "validation"

    def _route_after_validation(self, state: AgentState) -> str:
        """
        Route after validation completes
        """
        if state["errors"]:
            return "error"

        if state["status"] == "completed":
            return "complete"

        # If validation found issues but no errors, retry
        return "retry"

    def _route_after_debug(self, state: AgentState) -> str:
        """
        Route after debug agent processes errors
        """
        if state["rollback_needed"]:
            return "rollback"

        # Check if we should retry
        retry_count = state.get("metadata", {}).get("retry_count", 0)
        if retry_count < 3:
            state["metadata"]["retry_count"] = retry_count + 1
            return "retry"

        # Give up after 3 retries
        return "end"

    async def execute_task(
        self,
        task_id: str,
        task_description: str,
        task_type: str,
        user_id: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute a task through the orchestration workflow

        Args:
            task_id: Unique task identifier
            task_description: Natural language task description
            task_type: Type of task (devops, it, hybrid)
            user_id: User who created the task
            context: Additional context for task execution

        Returns:
            Final state after execution
        """
        # Initialize state
        initial_state: AgentState = {
            "task_id": task_id,
            "task_description": task_description,
            "task_type": task_type,
            "user_id": user_id,
            "messages": [],
            "execution_plan": None,
            "current_step": 0,
            "total_steps": 0,
            "agent_assignments": {},
            "results": {},
            "errors": [],
            "status": "pending",
            "matched_pattern_id": None,
            "similarity_score": None,
            "snapshots": [],
            "rollback_needed": False,
            "context": context or {},
            "metadata": {"retry_count": 0},
        }

        # Execute the graph
        config = {"configurable": {"thread_id": task_id}}
        final_state = await self.graph.ainvoke(initial_state, config)

        return final_state

    async def get_task_state(self, task_id: str) -> Optional[AgentState]:
        """
        Retrieve the current state of a task

        Args:
            task_id: Task identifier

        Returns:
            Current task state or None if not found
        """
        config = {"configurable": {"thread_id": task_id}}
        try:
            state = await self.graph.aget_state(config)
            return state
        except Exception:
            return None

    async def cancel_task(self, task_id: str) -> bool:
        """
        Cancel a running task

        Args:
            task_id: Task identifier

        Returns:
            True if cancelled successfully
        """
        try:
            state = await self.get_task_state(task_id)
            if state:
                state["status"] = "cancelled"
                return True
        except Exception:
            pass
        return False
