"""Formatting utilities for currency, tables, and percentages."""

from typing import List, Dict, Any
from decimal import Decimal


def format_currency(amount: float, currency: str = "USD") -> str:
    """
    Format amount as currency.
    
    Args:
        amount: Amount to format
        currency: Currency code (default: USD)
        
    Returns:
        Formatted currency string (e.g., "$1,245.67")
    """
    if currency == "USD":
        symbol = "$"
    elif currency == "EUR":
        symbol = "€"
    elif currency == "GBP":
        symbol = "£"
    else:
        symbol = currency + " "
    
    # Handle negative amounts
    if amount < 0:
        return f"-{symbol}{abs(amount):,.2f}"
    
    return f"{symbol}{amount:,.2f}"


def format_percent_change(old_value: float, new_value: float) -> str:
    """
    Format percent change between two values.
    
    Args:
        old_value: Original value
        new_value: New value
        
    Returns:
        Formatted percent change (e.g., "+26.3%" or "-10.2%")
    """
    if old_value == 0:
        if new_value == 0:
            return "0.0%"
        return "+∞%"
    
    change = ((new_value - old_value) / old_value) * 100
    
    if change > 0:
        return f"+{change:.1f}%"
    elif change < 0:
        return f"{change:.1f}%"
    else:
        return "0.0%"


def format_table(data: List[Dict[str, Any]], headers: List[str]) -> str:
    """
    Format data as an ASCII table.
    
    Args:
        data: List of dictionaries containing row data
        headers: List of column headers
        
    Returns:
        ASCII table string
    """
    if not data:
        return "No data"
    
    # Calculate column widths
    col_widths = {header: len(header) for header in headers}
    
    for row in data:
        for header in headers:
            value = str(row.get(header, ""))
            col_widths[header] = max(col_widths[header], len(value))
    
    # Build table
    lines = []
    
    # Header
    header_line = " | ".join(
        header.ljust(col_widths[header]) for header in headers
    )
    lines.append(header_line)
    
    # Separator
    separator = "-+-".join("-" * col_widths[header] for header in headers)
    lines.append(separator)
    
    # Rows
    for row in data:
        row_line = " | ".join(
            str(row.get(header, "")).ljust(col_widths[header])
            for header in headers
        )
        lines.append(row_line)
    
    return "\n".join(lines)


def format_cost_breakdown(
    total: float,
    breakdown: List[Dict[str, Any]],
    currency: str = "USD"
) -> str:
    """
    Format cost breakdown as a readable string.
    
    Args:
        total: Total cost
        breakdown: List of cost items with 'name' and 'cost' keys
        currency: Currency code
        
    Returns:
        Formatted breakdown string
    """
    lines = [f"Total: {format_currency(total, currency)}", ""]
    
    for item in breakdown:
        name = item.get("name", "Unknown")
        cost = item.get("cost", 0)
        percent = (cost / total * 100) if total > 0 else 0
        
        lines.append(
            f"  {name}: {format_currency(cost, currency)} ({percent:.1f}%)"
        )
    
    return "\n".join(lines)


def format_trend(trend: str) -> str:
    """
    Format trend with emoji indicator.
    
    Args:
        trend: Trend direction ('increasing', 'decreasing', 'stable')
        
    Returns:
        Formatted trend string
    """
    trend_map = {
        "increasing": "📈 Increasing",
        "decreasing": "📉 Decreasing",
        "stable": "➡️  Stable",
    }
    
    return trend_map.get(trend.lower(), trend)


def detect_trend(values: List[float], threshold: float = 0.05) -> str:
    """
    Detect trend from a list of values.
    
    Args:
        values: List of numeric values (chronological order)
        threshold: Percent threshold for trend detection (default: 5%)
        
    Returns:
        Trend direction ('increasing', 'decreasing', 'stable')
    """
    if len(values) < 2:
        return "stable"
    
    # Calculate average of first half vs second half
    mid = len(values) // 2
    first_half_avg = sum(values[:mid]) / mid
    second_half_avg = sum(values[mid:]) / (len(values) - mid)
    
    if first_half_avg == 0:
        return "stable"
    
    change = (second_half_avg - first_half_avg) / first_half_avg
    
    if change > threshold:
        return "increasing"
    elif change < -threshold:
        return "decreasing"
    else:
        return "stable"
