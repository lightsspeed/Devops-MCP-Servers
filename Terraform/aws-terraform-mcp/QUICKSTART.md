# Quick Start Guide

## Installation

```bash
cd aws-terraform-mcp
uv pip install -e .
```

## Configuration

```bash
cp .env.example .env
# Edit .env with your AWS credentials and Terraform path
```

## Run Servers

```bash
# Terraform server only
uv run aws-terraform-mcp --server=terraform

# AWS Cost server only
uv run aws-terraform-mcp --server=aws-cost
```

## Test with Sample Config

```bash
cd examples/sample-infrastructure
terraform init
terraform plan -out=tfplan.binary

# Then use MCP tools to estimate costs
```

## MCP Client Setup (Claude Desktop)

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "terraform-cost": {
      "command": "uv",
      "args": ["run", "aws-terraform-mcp", "--server=terraform"],
      "env": {
        "TERRAFORM_WORKING_DIR": "f:/NWCOURSE/PROJECTS/High-Priority/MCP Servers/Terraform/aws-terraform-mcp/examples/sample-infrastructure"
      }
    },
    "aws-cost": {
      "command": "uv",
      "args": ["run", "aws-terraform-mcp", "--server=aws-cost"]
    }
  }
}
```

## Available Tools

### Terraform Server (6 tools)
- `terraform_plan` - Execute plan
- `terraform_show` - Show plan JSON
- `terraform_validate` - Validate config
- `estimate_plan_cost` - Estimate costs
- `estimate_resource_cost` - Estimate single resource
- `compare_plans` - Compare two plans

### AWS Cost Server (7 tools)
- `get_current_month_spend` - Current month total
- `get_daily_spend` - Daily spend trends
- `get_cost_trends` - Period comparison
- `get_spend_by_service` - Service breakdown
- `get_spend_by_tag` - Tag-based breakdown
- `forecast_month_end_cost` - Month-end forecast
- `get_savings_recommendations` - Savings opportunities

## Documentation

- [README.md](file:///f:/NWCOURSE/PROJECTS/High-Priority/MCP%20Servers/Terraform/aws-terraform-mcp/README.md) - Full documentation
- [Walkthrough](file:///C:/Users/Admin/.gemini/antigravity/brain/768b13e8-68e1-4a68-a821-7f6db112eac6/walkthrough.md) - Implementation details
