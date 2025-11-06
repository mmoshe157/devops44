"""
Terraform tool integration
"""
from typing import Dict, Any
from python_terraform import Terraform, IsFlagged
import asyncio

from app.core.config import settings


class TerraformTool:
    """
    Terraform operations tool
    """

    def __init__(self):
        self.terraform_path = settings.TERRAFORM_PATH

    async def init(self, working_dir: str = ".") -> Dict[str, Any]:
        """
        Initialize Terraform

        Args:
            working_dir: Working directory

        Returns:
            Init result
        """
        try:
            tf = Terraform(working_dir=working_dir, terraform_bin_path=self.terraform_path)

            loop = asyncio.get_event_loop()
            return_code, stdout, stderr = await loop.run_in_executor(
                None,
                lambda: tf.init()
            )

            if return_code == 0:
                return {"status": "success", "output": stdout}
            else:
                return {"error": f"Terraform init failed: {stderr}"}

        except Exception as e:
            return {"error": f"Terraform init failed: {str(e)}"}

    async def plan(self, working_dir: str = ".") -> Dict[str, Any]:
        """
        Run Terraform plan

        Args:
            working_dir: Working directory

        Returns:
            Plan result
        """
        try:
            tf = Terraform(working_dir=working_dir, terraform_bin_path=self.terraform_path)

            loop = asyncio.get_event_loop()
            return_code, stdout, stderr = await loop.run_in_executor(
                None,
                lambda: tf.plan()
            )

            if return_code == 0:
                return {"status": "success", "plan": stdout}
            else:
                return {"error": f"Terraform plan failed: {stderr}"}

        except Exception as e:
            return {"error": f"Terraform plan failed: {str(e)}"}

    async def apply(
        self,
        working_dir: str = ".",
        auto_approve: bool = False
    ) -> Dict[str, Any]:
        """
        Apply Terraform changes

        Args:
            working_dir: Working directory
            auto_approve: Auto-approve changes

        Returns:
            Apply result
        """
        try:
            tf = Terraform(working_dir=working_dir, terraform_bin_path=self.terraform_path)

            loop = asyncio.get_event_loop()
            if auto_approve:
                return_code, stdout, stderr = await loop.run_in_executor(
                    None,
                    lambda: tf.apply(skip_plan=True, capture_output=True)
                )
            else:
                return_code, stdout, stderr = await loop.run_in_executor(
                    None,
                    lambda: tf.apply(capture_output=True)
                )

            if return_code == 0:
                return {"status": "success", "output": stdout}
            else:
                return {"error": f"Terraform apply failed: {stderr}"}

        except Exception as e:
            return {"error": f"Terraform apply failed: {str(e)}"}

    async def destroy(
        self,
        working_dir: str = ".",
        auto_approve: bool = False
    ) -> Dict[str, Any]:
        """
        Destroy Terraform resources

        Args:
            working_dir: Working directory
            auto_approve: Auto-approve destruction

        Returns:
            Destroy result
        """
        try:
            tf = Terraform(working_dir=working_dir, terraform_bin_path=self.terraform_path)

            loop = asyncio.get_event_loop()
            if auto_approve:
                return_code, stdout, stderr = await loop.run_in_executor(
                    None,
                    lambda: tf.destroy(force=IsFlagged, capture_output=True)
                )
            else:
                return_code, stdout, stderr = await loop.run_in_executor(
                    None,
                    lambda: tf.destroy(capture_output=True)
                )

            if return_code == 0:
                return {"status": "success", "output": stdout}
            else:
                return {"error": f"Terraform destroy failed: {stderr}"}

        except Exception as e:
            return {"error": f"Terraform destroy failed: {str(e)}"}

    async def health_check(self) -> Dict[str, Any]:
        """
        Check Terraform availability

        Returns:
            Health status
        """
        try:
            tf = Terraform(terraform_bin_path=self.terraform_path)

            loop = asyncio.get_event_loop()
            return_code, stdout, stderr = await loop.run_in_executor(
                None,
                lambda: tf.cmd("version")
            )

            if return_code == 0:
                return {"status": "healthy", "version": stdout.strip()}
            else:
                return {"status": "unhealthy", "error": stderr}

        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}
