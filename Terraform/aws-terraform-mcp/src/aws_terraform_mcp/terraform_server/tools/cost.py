"""Cost estimation tools for MCP server."""

from typing import Optional, Dict, Any
from ..terraform_client import TerraformClient, TerraformError
from ..cost_estimator import CostEstimator, CostEstimationError


async def estimate_plan_cost(
    plan_file: Optional[str] = None,
    breakdown_by: str = "resource",
    working_dir: Optional[str] = None
) -> Dict[str, Any]:
    """
    Estimate cost for a Terraform plan.
    
    Args:
        plan_file: Optional path to plan file (uses last generated if not specified)
        breakdown_by: Breakdown type ('resource' or 'service')
        working_dir: Optional Terraform working directory
        
    Returns:
        Cost estimate with breakdown
    """
    try:
        client = TerraformClient(working_dir=working_dir)
        
        # Use default plan file if not specified
        if plan_file is None:
            plan_file = "tfplan.binary"
        
        # Get plan JSON
        plan_json = client.show(plan_file=plan_file, json_output=True)
        
        # Estimate costs
        estimator = CostEstimator()
        cost_estimate = estimator.estimate_plan_cost(plan_json, breakdown_by)
        
        return {
            "success": True,
            **cost_estimate
        }
    
    except TerraformError as e:
        return {
            "success": False,
            "error": f"Terraform error: {str(e)}"
        }
    except CostEstimationError as e:
        return {
            "success": False,
            "error": f"Cost estimation error: {str(e)}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}"
        }


async def estimate_resource_cost(
    resource_type: str,
    attributes: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Estimate cost for a single resource.
    
    Args:
        resource_type: Terraform resource type (e.g., 'aws_instance')
        attributes: Resource attributes
        
    Returns:
        Cost estimate for the resource
    """
    try:
        estimator = CostEstimator()
        
        cost_info = estimator._estimate_resource_cost(resource_type, attributes)
        
        if cost_info is None:
            return {
                "success": False,
                "error": f"Resource type not supported: {resource_type}"
            }
        
        hourly = cost_info.get("hourly", 0.0)
        
        return {
            "success": True,
            "resource_type": resource_type,
            "hourly": hourly,
            "weekly": hourly * 168,
            "monthly": hourly * 730,
            "yearly": hourly * 730 * 12,
            "details": cost_info.get("details", {}),
            "currency": "USD"
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}"
        }
