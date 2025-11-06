"""
Base agent class and state definitions for LangGraph
"""
from typing import TypedDict, Annotated, Sequence, Optional, Any, Dict, List
from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages
import operator


class AgentState(TypedDict):
    """
    State that flows through the LangGraph workflow
    """
    # Core task information
    task_id: str
    task_description: str
    task_type: str  # devops, it, hybrid
    user_id: str

    # Messages exchanged between agents
    messages: Annotated[Sequence[BaseMessage], add_messages]

    # Execution plan and status
    execution_plan: Optional[List[Dict[str, Any]]]
    current_step: int
    total_steps: int

    # Agent assignments
    agent_assignments: Dict[str, str]  # step_id -> agent_name

    # Results and errors
    results: Dict[str, Any]
    errors: List[str]
    status: str  # pending, planning, executing, validating, completed, failed

    # Pattern matching
    matched_pattern_id: Optional[str]
    similarity_score: Optional[float]

    # Rollback information
    snapshots: List[Dict[str, Any]]
    rollback_needed: bool

    # Context and metadata
    context: Dict[str, Any]
    metadata: Dict[str, Any]


class BaseAgent:
    """
    Base class for all agents in the system
    """

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description

    async def execute(self, state: AgentState) -> AgentState:
        """
        Execute the agent's logic
        Must be implemented by subclasses
        """
        raise NotImplementedError(f"Agent {self.name} must implement execute method")

    async def should_continue(self, state: AgentState) -> bool:
        """
        Determine if this agent should continue processing
        """
        return state["status"] not in ["completed", "failed", "cancelled"]

    def log_action(self, action: str, details: Optional[Dict[str, Any]] = None) -> None:
        """
        Log agent actions (will be integrated with structured logging)
        """
        log_data = {
            "agent": self.name,
            "action": action,
            "details": details or {}
        }
        # TODO: Integrate with structlog
        print(f"[{self.name}] {action}: {details}")

    def add_error(self, state: AgentState, error: str) -> AgentState:
        """
        Add an error to the state
        """
        state["errors"].append(error)
        state["status"] = "failed"
        return state

    def add_result(self, state: AgentState, key: str, value: Any) -> AgentState:
        """
        Add a result to the state
        """
        state["results"][key] = value
        return state
