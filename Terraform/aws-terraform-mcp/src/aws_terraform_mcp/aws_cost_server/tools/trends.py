"""Cost trends tools for MCP server."""

from typing import Dict, Any
from datetime import datetime, timedelta
from ..cost_explorer import CostExplorerClient


async def get_cost_trends(period: str = "30d") -> Dict[str, Any]:
    """
    Get cost trends comparing current period to previous period.
    
    Args:
        period: Period to analyze ('7d', '30d', or '90d')
        
    Returns:
        Cost trend comparison
    """
    try:
        # Parse period
        period_map = {
            "7d": 7,
            "30d": 30,
            "90d": 90
        }
        
        days = period_map.get(period)
        if days is None:
            return {
                "success": False,
                "error": f"Invalid period: {period}. Must be '7d', '30d', or '90d'"
            }
        
        client = CostExplorerClient()
        
        # Calculate date ranges
        end_date = datetime.utcnow().date()
        current_start = end_date - timedelta(days=days)
        previous_start = current_start - timedelta(days=days)
        previous_end = current_start - timedelta(days=1)
        
        # Format dates
        current_start_str = current_start.strftime("%Y-%m-%d")
        current_end_str = end_date.strftime("%Y-%m-%d")
        previous_start_str = previous_start.strftime("%Y-%m-%d")
        previous_end_str = previous_end.strftime("%Y-%m-%d")
        
        # Get current period costs
        current_response = client.get_cost_and_usage(
            start_date=current_start_str,
            end_date=current_end_str,
            granularity="MONTHLY",
            metrics=["UnblendedCost"]
        )
        
        # Get previous period costs
        previous_response = client.get_cost_and_usage(
            start_date=previous_start_str,
            end_date=previous_end_str,
            granularity="MONTHLY",
            metrics=["UnblendedCost"]
        )
        
        # Calculate totals
        current_total = sum(
            float(result.get("Total", {}).get("UnblendedCost", {}).get("Amount", 0))
            for result in current_response.get("ResultsByTime", [])
        )
        
        previous_total = sum(
            float(result.get("Total", {}).get("UnblendedCost", {}).get("Amount", 0))
            for result in previous_response.get("ResultsByTime", [])
        )
        
        # Calculate change
        absolute_change = current_total - previous_total
        percent_change = 0.0
        
        if previous_total > 0:
            percent_change = (absolute_change / previous_total) * 100
        
        # Determine trend
        if percent_change > 5:
            trend = "increasing"
        elif percent_change < -5:
            trend = "decreasing"
        else:
            trend = "stable"
        
        return {
            "success": True,
            "current_period": {
                "start": current_start_str,
                "end": current_end_str,
                "total": round(current_total, 2)
            },
            "previous_period": {
                "start": previous_start_str,
                "end": previous_end_str,
                "total": round(previous_total, 2)
            },
            "change": {
                "absolute": round(absolute_change, 2),
                "percent": round(percent_change, 1),
                "trend": trend
            },
            "currency": "USD"
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
