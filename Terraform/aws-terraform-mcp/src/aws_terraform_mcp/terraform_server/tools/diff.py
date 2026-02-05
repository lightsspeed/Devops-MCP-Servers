"""Plan comparison tools for MCP server."""

from typing import Dict, Any
from ..terraform_client import TerraformClient, TerraformError
from ..cost_estimator import CostEstimator, CostEstimationError


async def compare_plans(
    old_plan_file: str,
    new_plan_file: str,
    working_dir: str = None
) -> Dict[str, Any]:
    """
    Compare two Terraform plans and calculate cost delta.
    
    Args:
        old_plan_file: Path to old plan file
        new_plan_file: Path to new plan file
        working_dir: Optional Terraform working directory
        
    Returns:
        Cost comparison with delta
    """
    try:
        client = TerraformClient(working_dir=working_dir)
        estimator = CostEstimator()
        
        # Get both plans
        old_plan_json = client.show(plan_file=old_plan_file, json_output=True)
        new_plan_json = client.show(plan_file=new_plan_file, json_output=True)
        
        # Estimate costs for both
        old_estimate = estimator.estimate_plan_cost(old_plan_json, breakdown_by="resource")
        new_estimate = estimator.estimate_plan_cost(new_plan_json, breakdown_by="resource")
        
        # Calculate deltas
        old_monthly = old_estimate["total"]["monthly"]
        new_monthly = new_estimate["total"]["monthly"]
        delta_monthly = new_monthly - old_monthly
        
        percent_change = 0.0
        if old_monthly > 0:
            percent_change = (delta_monthly / old_monthly) * 100
        
        # Find biggest changes
        biggest_increases = []
        biggest_decreases = []
        
        # Create resource cost maps
        old_costs = {
            item["resource"]: item["monthly"]
            for item in old_estimate.get("breakdown", [])
        }
        
        new_costs = {
            item["resource"]: item["monthly"]
            for item in new_estimate.get("breakdown", [])
        }
        
        # Find all resources
        all_resources = set(old_costs.keys()) | set(new_costs.keys())
        
        changes = []
        for resource in all_resources:
            old_cost = old_costs.get(resource, 0.0)
            new_cost = new_costs.get(resource, 0.0)
            delta = new_cost - old_cost
            
            if delta != 0:
                changes.append({
                    "resource": resource,
                    "old_monthly": old_cost,
                    "new_monthly": new_cost,
                    "delta": delta
                })
        
        # Sort by delta
        changes.sort(key=lambda x: abs(x["delta"]), reverse=True)
        
        # Split into increases and decreases
        biggest_increases = [c for c in changes if c["delta"] > 0][:5]
        biggest_decreases = [c for c in changes if c["delta"] < 0][:5]
        
        return {
            "success": True,
            "old_monthly_cost": old_monthly,
            "new_monthly_cost": new_monthly,
            "delta_monthly": delta_monthly,
            "percent_change": percent_change,
            "biggest_increases": biggest_increases,
            "biggest_decreases": biggest_decreases,
            "currency": "USD"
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
