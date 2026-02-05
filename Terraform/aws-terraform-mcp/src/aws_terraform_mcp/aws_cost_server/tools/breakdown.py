"""Cost breakdown tools for MCP server."""

from typing import Dict, Any
from ..cost_explorer import CostExplorerClient, get_date_range


async def get_spend_by_service(
    start_date: str = None,
    end_date: str = None,
    top_n: int = 10
) -> Dict[str, Any]:
    """
    Get spend breakdown by AWS service.
    
    Args:
        start_date: Optional start date (YYYY-MM-DD), defaults to 30 days ago
        end_date: Optional end date (YYYY-MM-DD), defaults to today
        top_n: Number of top services to return (default: 10)
        
    Returns:
        Service cost breakdown
    """
    try:
        client = CostExplorerClient()
        
        # Use default date range if not specified
        if start_date is None or end_date is None:
            start_date, end_date = get_date_range(30)
        
        # Get cost data grouped by service
        response = client.get_cost_and_usage(
            start_date=start_date,
            end_date=end_date,
            granularity="MONTHLY",
            metrics=["UnblendedCost"],
            group_by=[{"Type": "DIMENSION", "Key": "SERVICE"}]
        )
        
        # Parse response
        services = []
        total = 0.0
        
        for result in response.get("ResultsByTime", []):
            for group in result.get("Groups", []):
                service = group.get("Keys", ["Unknown"])[0]
                amount = float(group.get("Metrics", {}).get("UnblendedCost", {}).get("Amount", 0))
                
                if amount > 0:
                    services.append({
                        "service": service,
                        "cost": round(amount, 2)
                    })
                    total += amount
        
        # Sort by cost descending
        services.sort(key=lambda x: x["cost"], reverse=True)
        
        # Take top N
        top_services = services[:top_n]
        
        # Add percentages
        for service in top_services:
            service["percent"] = round((service["cost"] / total * 100), 1) if total > 0 else 0.0
        
        return {
            "success": True,
            "period": f"{start_date} to {end_date}",
            "total": round(total, 2),
            "services": top_services,
            "currency": "USD"
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


async def get_spend_by_tag(
    tag_key: str,
    start_date: str = None,
    end_date: str = None
) -> Dict[str, Any]:
    """
    Get spend breakdown by tag.
    
    Args:
        tag_key: Tag key to group by (e.g., 'Environment', 'Team')
        start_date: Optional start date (YYYY-MM-DD), defaults to 30 days ago
        end_date: Optional end date (YYYY-MM-DD), defaults to today
        
    Returns:
        Tag-based cost breakdown
    """
    try:
        client = CostExplorerClient()
        
        # Use default date range if not specified
        if start_date is None or end_date is None:
            start_date, end_date = get_date_range(30)
        
        # Get cost data grouped by tag
        response = client.get_cost_and_usage(
            start_date=start_date,
            end_date=end_date,
            granularity="MONTHLY",
            metrics=["UnblendedCost"],
            group_by=[{"Type": "TAG", "Key": tag_key}]
        )
        
        # Parse response
        breakdown = []
        total = 0.0
        
        for result in response.get("ResultsByTime", []):
            for group in result.get("Groups", []):
                tag_value = group.get("Keys", ["untagged"])[0]
                
                # Handle the tag key prefix
                if "$" in tag_value:
                    tag_value = tag_value.split("$")[1] if "$" in tag_value else tag_value
                
                amount = float(group.get("Metrics", {}).get("UnblendedCost", {}).get("Amount", 0))
                
                if amount > 0:
                    breakdown.append({
                        "tag_value": tag_value if tag_value else "untagged",
                        "cost": round(amount, 2)
                    })
                    total += amount
        
        # Sort by cost descending
        breakdown.sort(key=lambda x: x["cost"], reverse=True)
        
        return {
            "success": True,
            "tag_key": tag_key,
            "period": f"{start_date} to {end_date}",
            "total": round(total, 2),
            "breakdown": breakdown,
            "currency": "USD"
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
