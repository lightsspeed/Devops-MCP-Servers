"""Terraform plan tools for MCP server."""

from typing import Optional, Dict, Any
from ..terraform_client import TerraformClient, TerraformError
from ..plan_parser import TerraformPlanParser


async def terraform_plan(
    working_dir: Optional[str] = None,
    var_file: Optional[str] = None
) -> Dict[str, Any]:
    """
    Execute terraform plan and return summary.
    
    Args:
        working_dir: Optional Terraform working directory
        var_file: Optional variable file path
        
    Returns:
        Plan summary with resource changes
    """
    try:
        client = TerraformClient(working_dir=working_dir)
        
        # Run terraform plan
        plan_data = client.plan(var_file=var_file, json_output=True)
        
        return {
            "success": True,
            "summary": plan_data.get("summary", {}),
            "resources": plan_data.get("resources", []),
            "plan_file": plan_data.get("plan_file")
        }
    
    except TerraformError as e:
        return {
            "success": False,
            "error": str(e)
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}"
        }


async def terraform_show(
    plan_file: str = "tfplan.binary",
    working_dir: Optional[str] = None
) -> Dict[str, Any]:
    """
    Show Terraform plan in JSON format.
    
    Args:
        plan_file: Path to plan file (relative to working_dir)
        working_dir: Optional Terraform working directory
        
    Returns:
        Full Terraform plan JSON
    """
    try:
        client = TerraformClient(working_dir=working_dir)
        
        # Run terraform show
        plan_json = client.show(plan_file=plan_file, json_output=True)
        
        # Parse the plan
        parser = TerraformPlanParser()
        parsed = parser.parse_plan(plan_json)
        
        return {
            "success": True,
            "plan": plan_json,
            "parsed": parsed
        }
    
    except TerraformError as e:
        return {
            "success": False,
            "error": str(e)
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}"
        }


async def terraform_validate(
    working_dir: Optional[str] = None
) -> Dict[str, Any]:
    """
    Validate Terraform configuration.
    
    Args:
        working_dir: Optional Terraform working directory
        
    Returns:
        Validation result
    """
    try:
        client = TerraformClient(working_dir=working_dir)
        
        # Run terraform validate
        validation = client.validate()
        
        return {
            "success": True,
            "valid": validation.get("valid", False),
            "diagnostics": validation.get("diagnostics", [])
        }
    
    except TerraformError as e:
        return {
            "success": False,
            "error": str(e)
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}"
        }
