"""Savings recommendations tools for MCP server."""

from typing import Dict, Any, List
from datetime import datetime, timedelta
from ..cost_explorer import CostExplorerClient


async def get_savings_recommendations() -> Dict[str, Any]:
    """
    Get savings recommendations (Savings Plans, Reserved Instances).
    
    Returns:
        Savings recommendations
    """
    try:
        client = CostExplorerClient()
        
        # Get date range for last 30 days
        end_date = datetime.utcnow().date()
        start_date = end_date - timedelta(days=30)
        
        start_date_str = start_date.strftime("%Y-%m-%d")
        end_date_str = end_date.strftime("%Y-%m-%d")
        
        recommendations = []
        total_potential_savings = 0.0
        
        # Get Savings Plans coverage
        try:
            sp_response = client.get_savings_plans_coverage(
                start_date=start_date_str,
                end_date=end_date_str,
                granularity="MONTHLY"
            )
            
            # Analyze coverage
            for result in sp_response.get("SavingsPlansCoverages", []):
                coverage = result.get("Coverage", {})
                coverage_pct = float(coverage.get("CoveragePercentage", 0))
                
                # If coverage is low, recommend Savings Plan
                if coverage_pct < 80:
                    on_demand_cost = float(coverage.get("OnDemandCost", 0))
                    potential_savings = on_demand_cost * 0.30  # Estimate 30% savings
                    
                    if potential_savings > 10:  # Only recommend if savings > $10
                        recommendations.append({
                            "type": "savings_plan",
                            "service": "Compute",
                            "estimated_monthly_savings": round(potential_savings, 2),
                            "recommendation": f"Current Savings Plan coverage is {coverage_pct:.1f}%. Consider purchasing additional Savings Plans to save ~30% on compute costs."
                        })
                        total_potential_savings += potential_savings
        
        except Exception:
            pass  # Savings Plans might not be available in all accounts
        
        # Get Reserved Instance coverage
        try:
            ri_response = client.get_reservation_coverage(
                start_date=start_date_str,
                end_date=end_date_str,
                granularity="MONTHLY"
            )
            
            # Analyze coverage
            for result in ri_response.get("CoveragesByTime", []):
                for group in result.get("Groups", []):
                    coverage = group.get("Coverage", {})
                    coverage_pct = float(coverage.get("CoverageHours", {}).get("CoverageHoursPercentage", 0))
                    
                    # If coverage is low, recommend RI
                    if coverage_pct < 80:
                        on_demand_cost = float(coverage.get("CoverageHours", {}).get("OnDemandHours", 0))
                        potential_savings = on_demand_cost * 0.40  # Estimate 40% savings for RIs
                        
                        if potential_savings > 10:
                            recommendations.append({
                                "type": "reserved_instance",
                                "service": "EC2/RDS",
                                "estimated_monthly_savings": round(potential_savings, 2),
                                "recommendation": f"Current RI coverage is {coverage_pct:.1f}%. Consider purchasing Reserved Instances for predictable workloads to save ~40%."
                            })
                            total_potential_savings += potential_savings
        
        except Exception:
            pass  # RI coverage might not be available
        
        # If no recommendations found, provide general guidance
        if not recommendations:
            recommendations.append({
                "type": "general",
                "service": "All",
                "estimated_monthly_savings": 0.0,
                "recommendation": "No specific savings opportunities detected. Your current coverage appears optimal, or you may need to enable Cost Explorer features."
            })
        
        return {
            "success": True,
            "recommendations": recommendations,
            "total_potential_savings": round(total_potential_savings, 2),
            "currency": "USD",
            "analysis_period": f"{start_date_str} to {end_date_str}"
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
