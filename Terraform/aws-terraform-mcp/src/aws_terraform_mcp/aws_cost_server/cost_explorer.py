"""Cost Explorer client wrapper with rate limiting and caching."""

import time
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from ..config import settings
from ..shared.aws_client import get_aws_client
from ..shared.cache import get_cache


class RateLimiter:
    """Simple rate limiter for API calls."""
    
    def __init__(self, max_calls: int = 10, period_seconds: int = 60):
        """
        Initialize rate limiter.
        
        Args:
            max_calls: Maximum calls per period
            period_seconds: Period duration in seconds
        """
        self.max_calls = max_calls
        self.period_seconds = period_seconds
        self.calls = []
    
    def acquire(self):
        """Acquire permission to make a call (blocks if rate limit exceeded)."""
        now = time.time()
        
        # Remove old calls outside the window
        self.calls = [call_time for call_time in self.calls 
                      if now - call_time < self.period_seconds]
        
        # If at limit, wait
        if len(self.calls) >= self.max_calls:
            sleep_time = self.period_seconds - (now - self.calls[0])
            if sleep_time > 0:
                time.sleep(sleep_time)
            self.calls.pop(0)
        
        # Record this call
        self.calls.append(time.time())


class CostExplorerClient:
    """Wrapper for AWS Cost Explorer with rate limiting and caching."""
    
    def __init__(self):
        """Initialize Cost Explorer client."""
        self.client = get_aws_client().cost_explorer
        self.cache = get_cache()
        self.rate_limiter = RateLimiter(max_calls=10, period_seconds=60)
    
    def get_cost_and_usage(
        self,
        start_date: str,
        end_date: str,
        granularity: str = "DAILY",
        metrics: List[str] = None,
        group_by: Optional[List[Dict[str, str]]] = None,
        filter_expr: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Get cost and usage data.
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            granularity: DAILY or MONTHLY
            metrics: Metrics to retrieve (default: ['UnblendedCost'])
            group_by: Optional grouping dimensions
            filter_expr: Optional filter expression
            
        Returns:
            Cost and usage data
        """
        if metrics is None:
            metrics = ["UnblendedCost"]
        
        # Check cache
        cache_key = self.cache.cost_key(
            "cost_and_usage",
            start_date,
            end_date,
            granularity,
            str(group_by),
            str(filter_expr)
        )
        
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        # Rate limit
        self.rate_limiter.acquire()
        
        # Build request
        request = {
            "TimePeriod": {
                "Start": start_date,
                "End": end_date
            },
            "Granularity": granularity,
            "Metrics": metrics
        }
        
        if group_by:
            request["GroupBy"] = group_by
        
        if filter_expr:
            request["Filter"] = filter_expr
        
        # Make API call
        response = self.client.get_cost_and_usage(**request)
        
        # Cache result (1 hour TTL for cost data)
        self.cache.set(cache_key, response, ttl_hours=settings.cost_cache_ttl_hours)
        
        return response
    
    def get_cost_forecast(
        self,
        start_date: str,
        end_date: str,
        metric: str = "UNBLENDED_COST",
        granularity: str = "MONTHLY",
        prediction_interval_level: int = 80
    ) -> Dict[str, Any]:
        """
        Get cost forecast.
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            metric: Metric to forecast
            granularity: DAILY or MONTHLY
            prediction_interval_level: Confidence level (50 or 80)
            
        Returns:
            Forecast data
        """
        # Check cache
        cache_key = self.cache.cost_key(
            "forecast",
            start_date,
            end_date,
            metric,
            granularity,
            str(prediction_interval_level)
        )
        
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        # Rate limit
        self.rate_limiter.acquire()
        
        # Make API call
        response = self.client.get_cost_forecast(
            TimePeriod={
                "Start": start_date,
                "End": end_date
            },
            Metric=metric,
            Granularity=granularity,
            PredictionIntervalLevel=prediction_interval_level
        )
        
        # Cache result
        self.cache.set(cache_key, response, ttl_hours=settings.cost_cache_ttl_hours)
        
        return response
    
    def get_savings_plans_coverage(
        self,
        start_date: str,
        end_date: str,
        granularity: str = "MONTHLY"
    ) -> Dict[str, Any]:
        """
        Get Savings Plans coverage.
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            granularity: DAILY or MONTHLY
            
        Returns:
            Savings Plans coverage data
        """
        # Rate limit
        self.rate_limiter.acquire()
        
        # Make API call
        response = self.client.get_savings_plans_coverage(
            TimePeriod={
                "Start": start_date,
                "End": end_date
            },
            Granularity=granularity
        )
        
        return response
    
    def get_reservation_coverage(
        self,
        start_date: str,
        end_date: str,
        granularity: str = "MONTHLY"
    ) -> Dict[str, Any]:
        """
        Get Reserved Instance coverage.
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            granularity: DAILY or MONTHLY
            
        Returns:
            RI coverage data
        """
        # Rate limit
        self.rate_limiter.acquire()
        
        # Make API call
        response = self.client.get_reservation_coverage(
            TimePeriod={
                "Start": start_date,
                "End": end_date
            },
            Granularity=granularity
        )
        
        return response


def get_date_range(days: int) -> tuple[str, str]:
    """
    Get date range for the last N days.
    
    Args:
        days: Number of days
        
    Returns:
        Tuple of (start_date, end_date) in YYYY-MM-DD format
    """
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=days)
    
    return (start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))


def get_current_month_range() -> tuple[str, str]:
    """
    Get date range for the current month.
    
    Returns:
        Tuple of (start_date, end_date) in YYYY-MM-DD format
    """
    today = datetime.utcnow().date()
    start_date = today.replace(day=1)
    end_date = today
    
    return (start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))


def get_month_end_date() -> str:
    """
    Get the last day of the current month.
    
    Returns:
        Date string in YYYY-MM-DD format
    """
    today = datetime.utcnow().date()
    
    # Get next month's first day, then subtract one day
    if today.month == 12:
        next_month = today.replace(year=today.year + 1, month=1, day=1)
    else:
        next_month = today.replace(month=today.month + 1, day=1)
    
    month_end = next_month - timedelta(days=1)
    
    return month_end.strftime("%Y-%m-%d")
