"""Current spend tools for MCP server."""

from typing import Dict, Any
from datetime import datetime
from ..cost_explorer import CostExplorerClient, get_current_month_range, get_date_range
from ...shared.formatters import detect_trend


async def get_current_month_spend() -> Dict[str, Any]:
    """
    Get current month spend with service breakdown.
    
    Returns:
        Current month cost data
    """
    try:
        client = CostExplorerClient()
        
        # Get current month date range
        start_date, end_date = get_current_month_range()
        
        # Get cost data grouped by service
        response = client.get_cost_and_usage(
            start_date=start_date,
            end_date=end_date,
            granularity="MONTHLY",
            metrics=["UnblendedCost"],
            group_by=[{"Type": "DIMENSION", "Key": "SERVICE"}]
        )
        
        # Parse response
        total = 0.0
        by_service = []
        
        for result in response.get("ResultsByTime", []):
            for group in result.get("Groups", []):
                service = group.get("Keys", ["Unknown"])[0]
                amount = float(group.get("Metrics", {}).get("UnblendedCost", {}).get("Amount", 0))
                
                if amount > 0:
                    by_service.append({
                        "service": service,
                        "cost": round(amount, 2)
                    })
                    total += amount
        
        # Sort by cost descending
        by_service.sort(key=lambda x: x["cost"], reverse=True)
        
        # Get current month name
        month = datetime.utcnow().strftime("%Y-%m")
        
        return {
            "success": True,
            "month": month,
            "total": round(total, 2),
            "by_service": by_service,
            "currency": "USD",
            "last_updated": datetime.utcnow().isoformat() + "Z"
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


async def get_daily_spend(days: int = 7) -> Dict[str, Any]:
    """
    Get daily spend for the last N days.
    
    Args:
        days: Number of days (default: 7, max: 90)
        
    Returns:
        Daily cost time series
    """
    try:
        # Validate days
        if days < 1 or days > 90:
            return {
                "success": False,
                "error": "Days must be between 1 and 90"
            }
        
        client = CostExplorerClient()
        
        # Get date range
        start_date, end_date = get_date_range(days)
        
        # Get daily cost data
        response = client.get_cost_and_usage(
            start_date=start_date,
            end_date=end_date,
            granularity="DAILY",
            metrics=["UnblendedCost"]
        )
        
        # Parse response
        daily_costs = []
        total = 0.0
        
        for result in response.get("ResultsByTime", []):
            date = result.get("TimePeriod", {}).get("Start")
            amount = float(result.get("Total", {}).get("UnblendedCost", {}).get("Amount", 0))
            
            daily_costs.append({
                "date": date,
                "cost": round(amount, 2)
            })
            total += amount
        
        # Calculate average
        average_daily = total / len(daily_costs) if daily_costs else 0.0
        
        # Detect trend
        cost_values = [item["cost"] for item in daily_costs]
        trend = detect_trend(cost_values)
        
        return {
            "success": True,
            "period": f"{start_date} to {end_date}",
            "daily_costs": daily_costs,
            "average_daily": round(average_daily, 2),
            "trend": trend,
            "currency": "USD"
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
