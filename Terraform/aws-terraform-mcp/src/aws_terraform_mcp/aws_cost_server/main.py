"""AWS Cost MCP Server - Main entry point."""

import asyncio
from mcp.server import Server
from mcp.types import Tool, TextContent
from mcp.server.stdio import stdio_server

from .tools.current_spend import get_current_month_spend, get_daily_spend
from .tools.trends import get_cost_trends
from .tools.breakdown import get_spend_by_service, get_spend_by_tag
from .tools.forecast import forecast_month_end_cost
from .tools.recommendations import get_savings_recommendations


# Create server instance
app = Server("aws-cost-mcp-server")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="get_current_month_spend",
            description="Get current month AWS spend with service breakdown",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_daily_spend",
            description="Get daily AWS spend for the last N days with trend analysis",
            inputSchema={
                "type": "object",
                "properties": {
                    "days": {
                        "type": "integer",
                        "description": "Number of days (1-90, default: 7)",
                        "default": 7,
                        "minimum": 1,
                        "maximum": 90
                    }
                }
            }
        ),
        Tool(
            name="get_cost_trends",
            description="Compare current period costs to previous period and identify trends",
            inputSchema={
                "type": "object",
                "properties": {
                    "period": {
                        "type": "string",
                        "description": "Period to analyze",
                        "enum": ["7d", "30d", "90d"],
                        "default": "30d"
                    }
                }
            }
        ),
        Tool(
            name="get_spend_by_service",
            description="Get AWS spend breakdown by service for a date range",
            inputSchema={
                "type": "object",
                "properties": {
                    "start_date": {
                        "type": "string",
                        "description": "Start date (YYYY-MM-DD), defaults to 30 days ago"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "End date (YYYY-MM-DD), defaults to today"
                    },
                    "top_n": {
                        "type": "integer",
                        "description": "Number of top services to return",
                        "default": 10
                    }
                }
            }
        ),
        Tool(
            name="get_spend_by_tag",
            description="Get AWS spend breakdown by tag key (e.g., Environment, Team)",
            inputSchema={
                "type": "object",
                "properties": {
                    "tag_key": {
                        "type": "string",
                        "description": "Tag key to group by (e.g., 'Environment', 'Team')"
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Start date (YYYY-MM-DD), defaults to 30 days ago"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "End date (YYYY-MM-DD), defaults to today"
                    }
                },
                "required": ["tag_key"]
            }
        ),
        Tool(
            name="forecast_month_end_cost",
            description="Forecast AWS costs for the end of the current month",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_savings_recommendations",
            description="Get savings recommendations (Savings Plans, Reserved Instances)",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    try:
        if name == "get_current_month_spend":
            result = await get_current_month_spend()
        elif name == "get_daily_spend":
            result = await get_daily_spend(**arguments)
        elif name == "get_cost_trends":
            result = await get_cost_trends(**arguments)
        elif name == "get_spend_by_service":
            result = await get_spend_by_service(**arguments)
        elif name == "get_spend_by_tag":
            result = await get_spend_by_tag(**arguments)
        elif name == "forecast_month_end_cost":
            result = await forecast_month_end_cost()
        elif name == "get_savings_recommendations":
            result = await get_savings_recommendations()
        else:
            result = {"success": False, "error": f"Unknown tool: {name}"}
        
        import json
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    
    except Exception as e:
        import json
        error_result = {"success": False, "error": str(e)}
        return [TextContent(type="text", text=json.dumps(error_result, indent=2))]


async def main():
    """Run the AWS Cost MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
