"""Terraform CLI wrapper for executing terraform commands."""

import os
import json
import subprocess
from typing import Dict, Any, Optional, List
from pathlib import Path
from ..config import settings


class TerraformError(Exception):
    """Exception raised for Terraform command errors."""
    pass


class TerraformClient:
    """Client for interacting with Terraform CLI."""
    
    def __init__(
        self,
        working_dir: Optional[str] = None,
        terraform_binary: Optional[str] = None
    ):
        """
        Initialize Terraform client.
        
        Args:
            working_dir: Terraform working directory
            terraform_binary: Path to terraform binary
        """
        self.working_dir = working_dir or settings.terraform_working_dir
        self.terraform_binary = terraform_binary or settings.terraform_binary
        
        # Ensure working directory exists
        if not os.path.exists(self.working_dir):
            raise TerraformError(
                f"Terraform working directory does not exist: {self.working_dir}"
            )
    
    def _run_command(
        self,
        args: List[str],
        capture_output: bool = True,
        check: bool = True
    ) -> subprocess.CompletedProcess:
        """
        Run a terraform command.
        
        Args:
            args: Command arguments
            capture_output: Whether to capture stdout/stderr
            check: Whether to raise exception on non-zero exit
            
        Returns:
            CompletedProcess instance
            
        Raises:
            TerraformError: If command fails and check=True
        """
        cmd = [self.terraform_binary] + args
        
        try:
            result = subprocess.run(
                cmd,
                cwd=self.working_dir,
                capture_output=capture_output,
                text=True,
                check=check
            )
            return result
        except subprocess.CalledProcessError as e:
            raise TerraformError(
                f"Terraform command failed: {' '.join(cmd)}\n"
                f"Exit code: {e.returncode}\n"
                f"Error: {e.stderr}"
            )
        except FileNotFoundError:
            raise TerraformError(
                f"Terraform binary not found: {self.terraform_binary}"
            )
    
    def version(self) -> str:
        """
        Get Terraform version.
        
        Returns:
            Version string
        """
        result = self._run_command(["version", "-json"])
        version_data = json.loads(result.stdout)
        return version_data.get("terraform_version", "unknown")
    
    def init(self) -> None:
        """Initialize Terraform working directory."""
        self._run_command(["init", "-input=false"])
    
    def plan(
        self,
        out_file: str = "tfplan.binary",
        var_file: Optional[str] = None,
        json_output: bool = True
    ) -> Dict[str, Any]:
        """
        Run terraform plan.
        
        Args:
            out_file: Output file for binary plan
            var_file: Optional variable file
            json_output: Whether to return JSON output
            
        Returns:
            Plan summary and details
        """
        args = ["plan", "-input=false", f"-out={out_file}"]
        
        if var_file:
            args.append(f"-var-file={var_file}")
        
        if json_output:
            args.append("-json")
        
        # Run plan command
        result = self._run_command(args, check=False)
        
        # Parse JSON output if requested
        if json_output:
            plan_data = self._parse_plan_json_output(result.stdout)
        else:
            plan_data = {"raw_output": result.stdout}
        
        # Store the plan file path
        plan_data["plan_file"] = os.path.join(self.working_dir, out_file)
        
        return plan_data
    
    def _parse_plan_json_output(self, json_output: str) -> Dict[str, Any]:
        """
        Parse terraform plan JSON output.
        
        Args:
            json_output: JSON output from terraform plan
            
        Returns:
            Parsed plan data
        """
        lines = json_output.strip().split("\n")
        
        summary = {"add": 0, "change": 0, "destroy": 0}
        resources = []
        
        for line in lines:
            try:
                data = json.loads(line)
                
                # Extract resource changes
                if data.get("type") == "resource_drift":
                    resource_change = data.get("change", {})
                    resources.append({
                        "address": data.get("resource", {}).get("addr"),
                        "action": resource_change.get("action"),
                        "type": data.get("resource", {}).get("resource_type")
                    })
                
                # Extract plan summary
                elif data.get("type") == "change_summary":
                    changes = data.get("changes", {})
                    summary["add"] = changes.get("add", 0)
                    summary["change"] = changes.get("change", 0)
                    summary["destroy"] = changes.get("remove", 0)
            
            except json.JSONDecodeError:
                continue
        
        return {
            "summary": summary,
            "resources": resources
        }
    
    def show(
        self,
        plan_file: str = "tfplan.binary",
        json_output: bool = True
    ) -> Dict[str, Any]:
        """
        Show terraform plan in JSON format.
        
        Args:
            plan_file: Path to plan file
            json_output: Whether to output as JSON
            
        Returns:
            Plan details
        """
        args = ["show"]
        
        if json_output:
            args.append("-json")
        
        args.append(plan_file)
        
        result = self._run_command(args)
        
        if json_output:
            return json.loads(result.stdout)
        else:
            return {"raw_output": result.stdout}
    
    def validate(self) -> Dict[str, Any]:
        """
        Validate terraform configuration.
        
        Returns:
            Validation result
        """
        result = self._run_command(["validate", "-json"])
        return json.loads(result.stdout)
