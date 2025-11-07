"""
Planner Agent - Parses natural language requests and creates execution plans
"""
from typing import Dict, Any, List, Optional
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage
import json

from app.agents.base import BaseAgent, AgentState
from app.core.config import settings
from app.services.pattern_service import PatternService


class PlannerAgent(BaseAgent):
    """
    Planner agent that:
    1. Parses natural language requests
    2. Searches for similar patterns
    3. Creates execution plans
    4. Assigns tasks to appropriate agents
    """

    def __init__(self):
        super().__init__(
            name="planner",
            description="Plans and decomposes tasks into executable steps"
        )

        # Initialize Claude
        self.llm = ChatAnthropic(
            model=settings.CLAUDE_MODEL,
            api_key=settings.ANTHROPIC_API_KEY,
            temperature=settings.CLAUDE_TEMPERATURE_PLANNING,
            max_tokens=settings.CLAUDE_MAX_TOKENS,
        )

        # Pattern service for learning
        self.pattern_service = PatternService()

    async def execute(self, state: AgentState) -> AgentState:
        """
        Execute planning phase
        """
        self.log_action("starting", {"task_id": state["task_id"]})

        try:
            # Update status
            state["status"] = "planning"

            # Step 1: Search for similar patterns
            pattern_match = await self._find_similar_pattern(
                state["task_description"]
            )

            if pattern_match:
                state["matched_pattern_id"] = pattern_match["pattern_id"]
                state["similarity_score"] = pattern_match["score"]
                self.log_action("pattern_matched", {
                    "pattern_id": pattern_match["pattern_id"],
                    "score": pattern_match["score"]
                })

            # Step 2: Create execution plan
            execution_plan = await self._create_execution_plan(
                state["task_description"],
                state["task_type"],
                pattern_match
            )

            state["execution_plan"] = execution_plan
            state["total_steps"] = len(execution_plan)

            # Step 3: Assign agents to steps
            agent_assignments = self._assign_agents(execution_plan, state["task_type"])
            state["agent_assignments"] = agent_assignments

            # Step 4: Update status
            state["status"] = "executing"

            self.log_action("planning_completed", {
                "steps": state["total_steps"],
                "assignments": agent_assignments
            })

        except Exception as e:
            error_msg = f"Planning failed: {str(e)}"
            self.log_action("error", {"error": error_msg})
            return self.add_error(state, error_msg)

        return state

    async def _find_similar_pattern(
        self,
        task_description: str
    ) -> Optional[Dict[str, Any]]:
        """
        Search for similar historical patterns
        """
        try:
            patterns = await self.pattern_service.find_similar_patterns(
                task_description,
                threshold=settings.PATTERN_SIMILARITY_THRESHOLD,
                limit=1
            )

            if patterns:
                return patterns[0]

        except Exception as e:
            self.log_action("pattern_search_failed", {"error": str(e)})

        return None

    async def _create_execution_plan(
        self,
        task_description: str,
        task_type: str,
        pattern_match: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Create a detailed execution plan using Claude
        """
        # Build prompt
        system_prompt = self._get_system_prompt(task_type)
        user_prompt = self._build_user_prompt(task_description, pattern_match)

        # Call Claude
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]

        response = await self.llm.ainvoke(messages)

        # Parse response
        try:
            plan = json.loads(response.content)
            return plan.get("steps", [])
        except json.JSONDecodeError:
            # Fallback: create basic plan
            return self._create_fallback_plan(task_description, task_type)

    def _get_system_prompt(self, task_type: str) -> str:
        """
        Get system prompt for planning
        """
        return f"""You are a planning agent for a DevOps and IT automation system.

Your role is to analyze natural language task descriptions and create detailed, executable plans.

Task Type: {task_type}

For each task, you must:
1. Break it down into specific, atomic steps
2. Identify dependencies between steps
3. Specify which tools are needed (Terraform, Kubernetes, Docker, Active Directory, etc.)
4. Include validation steps
5. Consider rollback requirements

Return your plan as a JSON object with this structure:
{{
    "steps": [
        {{
            "id": "step_1",
            "name": "Step name",
            "description": "Detailed description",
            "tool": "tool_name",
            "command": "command to execute",
            "dependencies": ["step_id"],
            "requires_snapshot": true/false,
            "validation": "how to validate this step",
            "rollback": "how to rollback if needed"
        }}
    ]
}}

Be specific and actionable. Think through the complete workflow including error handling."""

    def _build_user_prompt(
        self,
        task_description: str,
        pattern_match: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Build user prompt with task description and pattern context
        """
        prompt = f"Task to plan: {task_description}\n\n"

        if pattern_match:
            prompt += f"""I found a similar pattern (similarity: {pattern_match['score']:.2f}):
Pattern: {pattern_match.get('name', 'Unknown')}
Template: {json.dumps(pattern_match.get('template', {}), indent=2)}

You can use this as inspiration, but adapt it to the specific task requirements.
"""

        prompt += "\nProvide the execution plan in JSON format."
        return prompt

    def _create_fallback_plan(
        self,
        task_description: str,
        task_type: str
    ) -> List[Dict[str, Any]]:
        """
        Create a basic fallback plan if Claude fails
        """
        # Infer tool from task description
        description_lower = task_description.lower()
        if "docker" in description_lower or "container" in description_lower:
            tool = "docker"
            command = "docker ps"  # Safe default command
        elif "kubernetes" in description_lower or "k8s" in description_lower:
            tool = "kubernetes"
            command = "kubectl get pods"
        elif "terraform" in description_lower:
            tool = "terraform"
            command = "terraform plan"
        else:
            tool = "docker"  # Default to docker
            command = "docker ps"

        return [
            {
                "id": "step_1",
                "name": "Execute task",
                "description": task_description,
                "tool": tool,
                "command": command,
                "dependencies": [],
                "requires_snapshot": False,  # Disable snapshot for fallback
                "validation": f"Check {tool} output",
                "rollback": f"Rollback {tool} changes if needed"
            }
        ]

    def _assign_agents(
        self,
        execution_plan: List[Dict[str, Any]],
        task_type: str
    ) -> Dict[str, str]:
        """
        Assign each step to the appropriate agent
        """
        assignments = {}

        for step in execution_plan:
            tool = step.get("tool", "").lower()

            # DevOps tools
            if tool in ["terraform", "kubernetes", "kubectl", "docker", "helm", "ansible", "git", "jenkins"]:
                assignments[step["id"]] = "devops"
            # IT tools
            elif tool in ["ad", "activedirectory", "m365", "ldap", "servicenow", "email"]:
                assignments[step["id"]] = "it"
            # Default based on task type
            else:
                assignments[step["id"]] = "devops" if task_type == "devops" else "it"

        return assignments
