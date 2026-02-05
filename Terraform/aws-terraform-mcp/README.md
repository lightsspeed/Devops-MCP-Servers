# AWS Terraform MCP Server

Two integrated **Model Context Protocol (MCP) servers** for comprehensive AWS infrastructure cost management:

1. **Terraform MCP Server** — Estimate costs for planned Terraform infrastructure changes
2. **AWS Cost MCP Server** — Track live AWS spending and identify optimization opportunities

## Features

### Terraform Server
- 📊 **Cost Estimation** — Estimate hourly, weekly, monthly, and yearly costs for Terraform plans
- 🔍 **Plan Analysis** — Parse and analyze Terraform plans with resource change summaries
- 📈 **Cost Comparison** — Compare two plans to identify cost deltas
- 💰 **11 AWS Resource Types** — EC2, RDS, S3, EBS, ALB/NLB, NAT Gateway, ElastiCache, EKS, Lambda, CloudFront, and more
- 🚀 **Dual Mode** — Infracost API (primary) or AWS Pricing API (fallback)

### AWS Cost Server
- 💵 **Current Spend** — Track current month and daily spending
- 📉 **Trend Analysis** — Compare costs across 7d/30d/90d periods
- 🏷️ **Cost Breakdown** — Analyze by service or tag
- 🔮 **Forecasting** — Predict end-of-month costs
- 💡 **Recommendations** — Identify Savings Plans and Reserved Instance opportunities

## Prerequisites

- **Python 3.11+**
- **uv** (Python package manager) — Install: `pip install uv`
- **Terraform CLI** — [Download](https://www.terraform.io/downloads)
- **AWS CLI** configured with credentials
- **Infracost API key** (optional, free tier: 10k resources/month) — [Get key](https://www.infracost.io)

## Installation

```bash
# Clone or navigate to the project directory
cd aws-terraform-mcp

# Install dependencies
uv pip install -e .
```

## AWS Setup

### 1. Configure AWS Credentials

**Option A: Using AWS Profile**
```bash
# Configure AWS CLI
aws configure --profile your-profile-name

# Set in .env
AWS_PROFILE=your-profile-name
AWS_REGION=us-east-1
```

**Option B: Using Environment Variables**
```bash
# Set in .env
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=us-east-1
```

### 2. Required IAM Permissions

Create an IAM policy with these permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ce:GetCostAndUsage",
        "ce:GetCostForecast",
        "ce:GetSavingsPlansCoverage",
        "ce:GetReservationCoverage",
        "pricing:GetProducts"
      ],
      "Resource": "*"
    }
  ]
}
```

**Note:** Cost Explorer API calls cost ~$0.01 per request. The server includes aggressive caching (1-hour TTL) and rate limiting to minimize costs.

## Configuration

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

### Key Configuration Options

```bash
# AWS Credentials
AWS_PROFILE=default
AWS_REGION=us-east-1

# Terraform
TERRAFORM_WORKING_DIR=/path/to/your/terraform/project
TERRAFORM_BINARY=terraform

# Infracost (optional)
INFRACOST_API_KEY=your_api_key_here
USE_INFRACOST=true

# Cache
PRICING_CACHE_TTL_HOURS=24
COST_CACHE_TTL_HOURS=1
```

## Running the Servers

### Run Both Servers
```bash
uv run aws-terraform-mcp
```

### Run Terraform Server Only
```bash
uv run aws-terraform-mcp --server=terraform
```

### Run AWS Cost Server Only
```bash
uv run aws-terraform-mcp --server=aws-cost
```

## MCP Client Integration

### Claude Desktop

Add to your Claude Desktop config (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

```json
{
  "mcpServers": {
    "terraform-cost": {
      "command": "uv",
      "args": [
        "run",
        "aws-terraform-mcp",
        "--server=terraform"
      ],
      "env": {
        "TERRAFORM_WORKING_DIR": "/path/to/your/terraform/project"
      }
    },
    "aws-cost": {
      "command": "uv",
      "args": [
        "run",
        "aws-terraform-mcp",
        "--server=aws-cost"
      ]
    }
  }
}
```

## Tool Reference

### Terraform Server Tools

#### `terraform_plan`
Execute terraform plan and return summary.

**Parameters:**
- `working_dir` (optional): Terraform working directory
- `var_file` (optional): Variable file path

**Returns:**
```json
{
  "success": true,
  "summary": {
    "add": 5,
    "change": 2,
    "destroy": 1
  },
  "resources": [...],
  "plan_file": "/path/to/tfplan.binary"
}
```

#### `estimate_plan_cost`
Estimate costs for a Terraform plan.

**Parameters:**
- `plan_file` (optional): Path to plan file
- `breakdown_by` (optional): "resource" or "service"
- `working_dir` (optional): Terraform working directory

**Returns:**
```json
{
  "success": true,
  "total": {
    "hourly": 1.25,
    "weekly": 210.00,
    "monthly": 912.50,
    "yearly": 10950.00
  },
  "breakdown": [...],
  "currency": "USD",
  "data_source": "aws_pricing_api"
}
```

#### `compare_plans`
Compare two Terraform plans.

**Parameters:**
- `old_plan_file`: Path to old plan
- `new_plan_file`: Path to new plan
- `working_dir` (optional): Terraform working directory

**Returns:**
```json
{
  "success": true,
  "old_monthly_cost": 500.00,
  "new_monthly_cost": 912.50,
  "delta_monthly": 412.50,
  "percent_change": 82.5,
  "biggest_increases": [...],
  "biggest_decreases": [...]
}
```

### AWS Cost Server Tools

#### `get_current_month_spend`
Get current month AWS spend.

**Returns:**
```json
{
  "success": true,
  "month": "2026-02",
  "total": 1245.67,
  "by_service": [
    {"service": "Amazon EC2", "cost": 450.23},
    {"service": "Amazon RDS", "cost": 320.50}
  ]
}
```

#### `get_daily_spend`
Get daily spend for last N days.

**Parameters:**
- `days` (optional): Number of days (1-90, default: 7)

**Returns:**
```json
{
  "success": true,
  "period": "2026-01-28 to 2026-02-04",
  "daily_costs": [...],
  "average_daily": 42.50,
  "trend": "stable"
}
```

#### `get_cost_trends`
Compare current period to previous period.

**Parameters:**
- `period` (optional): "7d", "30d", or "90d" (default: "30d")

**Returns:**
```json
{
  "success": true,
  "current_period": {...},
  "previous_period": {...},
  "change": {
    "absolute": 250.00,
    "percent": 26.3,
    "trend": "increasing"
  }
}
```

#### `get_spend_by_service`
Get spend breakdown by AWS service.

**Parameters:**
- `start_date` (optional): Start date (YYYY-MM-DD)
- `end_date` (optional): End date (YYYY-MM-DD)
- `top_n` (optional): Number of top services (default: 10)

#### `get_spend_by_tag`
Get spend breakdown by tag.

**Parameters:**
- `tag_key`: Tag key (e.g., "Environment", "Team")
- `start_date` (optional): Start date (YYYY-MM-DD)
- `end_date` (optional): End date (YYYY-MM-DD)

#### `forecast_month_end_cost`
Forecast end-of-month cost.

**Returns:**
```json
{
  "success": true,
  "current_spend_to_date": 1245.67,
  "forecasted_month_end": 1850.00,
  "confidence": "80%",
  "days_remaining": 26
}
```

#### `get_savings_recommendations`
Get savings recommendations.

**Returns:**
```json
{
  "success": true,
  "recommendations": [...],
  "total_potential_savings": 650.00
}
```

## Cost Estimation Modes

### Infracost API (Recommended)

**Pros:**
- Comprehensive coverage (200+ AWS resource types)
- Accurate pricing data
- Includes usage-based costs

**Cons:**
- Requires API key
- Free tier: 10,000 resources/month

**Setup:**
```bash
# Get API key from https://www.infracost.io
INFRACOST_API_KEY=your_key_here
USE_INFRACOST=true
```

### AWS Pricing API (Fallback)

**Pros:**
- No external dependencies
- Free to use
- Direct from AWS

**Cons:**
- Limited to 11 resource types
- More complex pricing logic
- Slower (requires API calls)

**Setup:**
```bash
USE_INFRACOST=false
```

## Supported Terraform Resources

| Resource Type | Infracost | AWS Pricing API |
|--------------|-----------|-----------------|
| `aws_instance` | ✅ | ✅ |
| `aws_db_instance` | ✅ | ✅ |
| `aws_lb` / `aws_alb` | ✅ | ✅ |
| `aws_nat_gateway` | ✅ | ✅ |
| `aws_ebs_volume` | ✅ | ✅ |
| `aws_s3_bucket` | ✅ | ⚠️ (storage only) |
| `aws_elasticache_cluster` | ✅ | ✅ |
| `aws_eks_cluster` | ✅ | ✅ |
| `aws_lambda_function` | ✅ | ⚠️ (requires usage) |
| `aws_cloudfront_distribution` | ✅ | ⚠️ (requires usage) |
| 190+ other resources | ✅ | ❌ |

## Pricing Cache

- **Pricing data:** Cached for 24 hours (configurable)
- **Cost data:** Cached for 1 hour (configurable)
- **Location:** `~/.aws-terraform-mcp/cache/`

**Clear cache:**
```bash
rm -rf ~/.aws-terraform-mcp/cache/
```

## Limitations

1. **Cost estimates are directional** — Real costs depend on usage, data transfer, and requests
2. **S3/Lambda/CloudFront** — Require usage estimates for accurate pricing
3. **Data transfer costs** — Not included in estimates
4. **Spot instances** — Priced as on-demand
5. **Reserved Instances** — Not factored into estimates

## Example Usage

### Estimate Terraform Plan Cost

```bash
# In your Terraform directory
terraform init
terraform plan -out=tfplan.binary

# Use MCP tool
terraform_plan(working_dir="/path/to/terraform")
estimate_plan_cost(plan_file="tfplan.binary", breakdown_by="service")
```

### Track AWS Costs

```bash
# Get current month spend
get_current_month_spend()

# Analyze trends
get_cost_trends(period="30d")

# Get recommendations
get_savings_recommendations()
```

## Troubleshooting

### "Terraform binary not found"
```bash
# Verify Terraform is installed
terraform version

# Set custom path in .env
TERRAFORM_BINARY=/usr/local/bin/terraform
```

### "AWS credentials not found"
```bash
# Verify AWS CLI is configured
aws sts get-caller-identity

# Check .env configuration
AWS_PROFILE=default
```

### "Cost Explorer API error"
- Ensure Cost Explorer is enabled in AWS Console
- Verify IAM permissions
- Check rate limiting (max 10 calls/minute)

## Development

### Project Structure
```
aws-terraform-mcp/
├── src/aws_terraform_mcp/
│   ├── terraform_server/     # Terraform cost estimation
│   ├── aws_cost_server/      # AWS cost tracking
│   ├── shared/               # Shared utilities
│   └── cli/                  # CLI entry point
├── pyproject.toml
└── README.md
```

### Running Tests
```bash
# Install dev dependencies
uv pip install -e ".[dev]"

# Run tests (when implemented)
pytest
```

## License

MIT

## Contributing

Contributions welcome! Please open an issue or PR.

## Support

For issues or questions:
- Open a GitHub issue
- Check AWS Cost Explorer documentation
- Review Terraform plan JSON format
