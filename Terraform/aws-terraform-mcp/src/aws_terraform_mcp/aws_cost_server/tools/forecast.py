"""Cost forecast tools for MCP server."""

from typing import Dict, Any
from datetime import datetime
from ..cost_explorer import CostExplorerClient, get_current_month_range, get_month_end_date


async def forecast_month_end_cost() -> Dict[str, Any]:
    """
    Forecast end-of-month cost.
    
    Returns:
        Month-end cost forecast
    """
    try:
        client = CostExplorerClient()
        
        # Get current month spend to date
        start_date, today = get_current_month_range()
        
        current_response = client.get_cost_and_usage(
            start_date=start_date,
            end_date=today,
            granularity="MONTHLY",
            metrics=["UnblendedCost"]
        )
        
        current_spend = sum(
            float(result.get("Total", {}).get("UnblendedCost", {}).get("Amount", 0))
            for result in current_response.get("ResultsByTime", [])
        )
        
        # Get forecast for rest of month
        tomorrow = (datetime.strptime(today, "%Y-%m-%d").date() + 
                   __import__('datetime').timedelta(days=1)).strftime("%Y-%m-%d")
        month_end = get_month_end_date()
        
        # Only forecast if there are days remaining
        if tomorrow <= month_end:
            forecast_response = client.get_cost_forecast(
                start_date=tomorrow,
                end_date=month_end,
                metric="UNBLENDED_COST",
                granularity="MONTHLY",
                prediction_interval_level=80
            )
            
            forecast_amount = sum(
                float(result.get("MeanValue", 0))
                for result in forecast_response.get("ForecastResultsByTime", [])
            )
        else:
            forecast_amount = 0.0
        
        # Calculate total forecasted month-end cost
        forecasted_month_end = current_spend + forecast_amount
        
        # Calculate days remaining
        today_date = datetime.strptime(today, "%Y-%m-%d").date()
        month_end_date = datetime.strptime(month_end, "%Y-%m-%d").date()
        days_remaining = (month_end_date - today_date).days
        
        # Calculate projected daily rate
        days_elapsed = (today_date - datetime.strptime(start_date, "%Y-%m-%d").date()).days + 1
        projected_daily_rate = current_spend / days_elapsed if days_elapsed > 0 else 0.0
        
        return {
            "success": True,
            "current_spend_to_date": round(current_spend, 2),
            "forecasted_month_end": round(forecasted_month_end, 2),
            "confidence": "80%",
            "days_remaining": days_remaining,
            "projected_daily_rate": round(projected_daily_rate, 2),
            "currency": "USD"
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
