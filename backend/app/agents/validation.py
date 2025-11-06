"""
Validation Agent - Verifies task completion and results
"""
from typing import Dict, Any
from app.agents.base import BaseAgent, AgentState


class ValidationAgent(BaseAgent):
    """
    Validation agent that verifies task execution results
    """

    def __init__(self):
        super().__init__(
            name="validation",
            description="Validates task execution and verifies results"
        )

    async def execute(self, state: AgentState) -> AgentState:
        """
        Execute validation checks
        """
        self.log_action("starting", {"task_id": state["task_id"]})

        try:
            state["status"] = "validating"

            execution_plan = state.get("execution_plan", [])
            results = state.get("results", {})

            # Validate each step
            validation_failures = []

            for step in execution_plan:
                step_id = step["id"]

                # Check if step was executed
                if step_id not in results:
                    validation_failures.append(f"Step {step_id} was not executed")
                    continue

                # Run step-specific validation
                validation_rule = step.get("validation")
                if validation_rule:
                    is_valid = await self._validate_step(
                        step,
                        results[step_id],
                        validation_rule
                    )

                    if not is_valid:
                        validation_failures.append(
                            f"Step {step_id} validation failed: {validation_rule}"
                        )

            # Update state based on validation results
            if validation_failures:
                state["errors"].extend(validation_failures)
                state["status"] = "failed"
                state["rollback_needed"] = True
                self.log_action("validation_failed", {
                    "failures": validation_failures
                })
            else:
                state["status"] = "completed"
                self.log_action("validation_passed", {
                    "steps_validated": len(execution_plan)
                })

        except Exception as e:
            error_msg = f"Validation failed: {str(e)}"
            self.log_action("error", {"error": error_msg})
            return self.add_error(state, error_msg)

        return state

    async def _validate_step(
        self,
        step: Dict[str, Any],
        result: Dict[str, Any],
        validation_rule: str
    ) -> bool:
        """
        Validate a single step based on its validation rule
        """
        # Check for errors in result
        if "error" in result:
            return False

        # Check for success indicators
        if "status" in result:
            return result["status"] in ["success", "completed", "created"]

        # For now, simple validation - can be enhanced
        return not result.get("error")
