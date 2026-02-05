"""Terraform MCP Server - Main entry point."""

import asyncio
from mcp.server import Server
from mcp.types import Tool, TextContent
from mcp.server.stdio import stdio_server

from .tools.plan import terraform_plan, terraform_show, terraform_validate
from .tools.cost import estimate_plan_cost, estimate_resource_cost
from .tools.diff import compare_plans


# Create server instance
app = Server("terraform-mcp-server")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="terraform_plan",
            description="Execute terraform plan and return summary of resource changes",
            inputSchema={
                "type": "object",
                "properties": {
                    "working_dir": {
                        "type": "string",
                        "description": "Optional Terraform working directory"
                    },
                    "var_file": {
                        "type": "string",
                        "description": "Optional variable file path"
                    }
                }
            }
        ),
        Tool(
            name="terraform_show",
            description="Show Terraform plan in JSON format",
            inputSchema={
                "type": "object",
                "properties": {
                    "plan_file": {
                        "type": "string",
                        "description": "Path to plan file (default: tfplan.binary)",
                        "default": "tfplan.binary"
                    },
                    "working_dir": {
                        "type": "string",
                        "description": "Optional Terraform working directory"
                    }
                }
            }
        ),
        Tool(
            name="terraform_validate",
            description="Validate Terraform configuration",
            inputSchema={
                "type": "object",
                "properties": {
                    "working_dir": {
                        "type": "string",
                        "description": "Optional Terraform working directory"
                    }
                }
            }
        ),
        Tool(
            name="estimate_plan_cost",
            description="Estimate cost for a Terraform plan (hourly, weekly, monthly, yearly)",
            inputSchema={
                "type": "object",
                "properties": {
                    "plan_file": {
                        "type": "string",
                        "description": "Optional path to plan file (uses last generated if not specified)"
                    },
                    "breakdown_by": {
                        "type": "string",
                        "description": "Breakdown type: 'resource' or 'service'",
                        "enum": ["resource", "service"],
                        "default": "resource"
                    },
                    "working_dir": {
                        "type": "string",
                        "description": "Optional Terraform working directory"
                    }
                }
            }
        ),
        Tool(
            name="estimate_resource_cost",
            description="Estimate cost for a single Terraform resource",
            inputSchema={
                "type": "object",
                "properties": {
                    "resource_type": {
                        "type": "string",
                        "description": "Terraform resource type (e.g., 'aws_instance')"
                    },
                    "attributes": {
                        "type": "object",
                        "description": "Resource attributes (e.g., {\"instance_type\": \"t3.medium\"})"
                    }
                },
                "required": ["resource_type", "attributes"]
            }
        ),
        Tool(
            name="compare_plans",
            description="Compare two Terraform plans and calculate cost delta",
            inputSchema={
                "type": "object",
                "properties": {
                    "old_plan_file": {
                        "type": "string",
                        "description": "Path to old plan file"
                    },
                    "new_plan_file": {
                        "type": "string",
                        "description": "Path to new plan file"
                    },
                    "working_dir": {
                        "type": "string",
                        "description": "Optional Terraform working directory"
                    }
                },
                "required": ["old_plan_file", "new_plan_file"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    try:
        if name == "terraform_plan":
            result = await terraform_plan(**arguments)
        elif name == "terraform_show":
            result = await terraform_show(**arguments)
        elif name == "terraform_validate":
            result = await terraform_validate(**arguments)
        elif name == "estimate_plan_cost":
            result = await estimate_plan_cost(**arguments)
        elif name == "estimate_resource_cost":
            result = await estimate_resource_cost(**arguments)
        elif name == "compare_plans":
            result = await compare_plans(**arguments)
        else:
            result = {"success": False, "error": f"Unknown tool: {name}"}
        
        import json
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    
    except Exception as e:
        import json
        error_result = {"success": False, "error": str(e)}
        return [TextContent(type="text", text=json.dumps(error_result, indent=2))]


async def main():
    """Run the Terraform MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
