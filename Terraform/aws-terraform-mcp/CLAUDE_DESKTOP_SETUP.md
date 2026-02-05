# Claude Desktop Setup Instructions

## ✅ Installation Complete!

Your AWS Terraform MCP servers are ready to use with Claude Desktop.

## 📋 Configuration Steps

### 1. Locate Claude Desktop Config File

The config file is located at:
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Linux**: `~/.config/Claude/claude_desktop_config.json`

### 2. Add MCP Server Configuration

Copy the contents from [claude_desktop_config.json](file:///f:/NWCOURSE/PROJECTS/High-Priority/MCP%20Servers/Terraform/aws-terraform-mcp/claude_desktop_config.json) to your Claude Desktop config file.

**Or manually add this configuration:**

```json
{
  "mcpServers": {
    "terraform-cost": {
      "command": "python",
      "args": [
        "-m",
        "aws_terraform_mcp.terraform_server.main"
      ],
      "cwd": "f:/NWCOURSE/PROJECTS/High-Priority/MCP Servers/Terraform/aws-terraform-mcp",
      "env": {
        "PYTHONPATH": "f:/NWCOURSE/PROJECTS/High-Priority/MCP Servers/Terraform/aws-terraform-mcp/src",
        "TERRAFORM_WORKING_DIR": "f:/NWCOURSE/PROJECTS/High-Priority/MCP Servers/Terraform/aws-terraform-mcp/examples/sample-infrastructure"
      }
    },
    "aws-cost": {
      "command": "python",
      "args": [
        "-m",
        "aws_terraform_mcp.aws_cost_server.main"
      ],
      "cwd": "f:/NWCOURSE/PROJECTS/High-Priority/MCP Servers/Terraform/aws-terraform-mcp",
      "env": {
        "PYTHONPATH": "f:/NWCOURSE/PROJECTS/High-Priority/MCP Servers/Terraform/aws-terraform-mcp/src"
      }
    }
  }
}
```

### 3. Restart Claude Desktop

After adding the configuration, **completely quit and restart Claude Desktop** for the changes to take effect.

### 4. Verify MCP Servers Are Connected

In Claude Desktop, you should see:
- 🔧 **terraform-cost** server with 6 tools
- 💰 **aws-cost** server with 7 tools

Look for the MCP icon or tools menu to confirm the servers are connected.

---

## 🎯 Example Questions to Ask Claude

### Terraform Cost Estimation

```
"Can you run a terraform plan and estimate the monthly cost?"

"What would be the cost difference if I change the EC2 instance from t3.medium to t3.large?"

"Show me a breakdown of costs by AWS service for my Terraform plan"
```

### AWS Cost Tracking

```
"What is my current AWS spend this month?"

"Show me my daily AWS costs for the last 7 days"

"Which AWS services are costing me the most?"

"What are my cost trends over the last 30 days?"

"Can you forecast my end-of-month AWS costs?"

"Do you have any savings recommendations for my AWS account?"
```

---

## 🔧 Available Tools

### Terraform Server (6 tools)
1. `terraform_plan` - Execute Terraform plan
2. `terraform_show` - Show plan in JSON format
3. `terraform_validate` - Validate Terraform configuration
4. `estimate_plan_cost` - Estimate infrastructure costs
5. `estimate_resource_cost` - Estimate single resource cost
6. `compare_plans` - Compare two plans for cost delta

### AWS Cost Server (7 tools)
1. `get_current_month_spend` - Current month total + breakdown
2. `get_daily_spend` - Daily spend with trends
3. `get_cost_trends` - Period comparison (7d/30d/90d)
4. `get_spend_by_service` - Service breakdown
5. `get_spend_by_tag` - Tag-based breakdown
6. `forecast_month_end_cost` - Month-end forecast
7. `get_savings_recommendations` - Savings opportunities

---

## 🧪 Testing the Setup

### Test Terraform Server

1. Navigate to the sample infrastructure:
   ```powershell
   cd "f:\NWCOURSE\PROJECTS\High-Priority\MCP Servers\Terraform\aws-terraform-mcp\examples\sample-infrastructure"
   terraform init
   terraform plan -out=tfplan.binary
   ```

2. Ask Claude:
   ```
   "Can you estimate the cost of my Terraform plan?"
   ```

### Test AWS Cost Server

Ask Claude:
```
"What is my current AWS spend this month?"
```

---

## 🐛 Troubleshooting

### Servers Not Showing in Claude Desktop

1. Check the config file path is correct
2. Ensure JSON syntax is valid (no trailing commas)
3. Restart Claude Desktop completely
4. Check Claude Desktop logs for errors

### "AWS credentials not found" Error

1. Verify AWS CLI is configured: `aws sts get-caller-identity`
2. Check `.env` file has correct AWS_PROFILE or credentials
3. Ensure AWS_REGION is set (currently: us-east-1)

### "Terraform binary not found" Error

1. Verify Terraform is installed: `terraform version`
2. Check TERRAFORM_BINARY path in `.env`
3. Ensure Terraform is in your system PATH

### Python Module Not Found

1. Ensure all dependencies are installed:
   ```powershell
   pip install mcp boto3 pydantic pydantic-settings python-dotenv diskcache requests
   ```

2. Verify PYTHONPATH in Claude Desktop config points to the `src` directory

---

## 📚 Documentation

- [README.md](file:///f:/NWCOURSE/PROJECTS/High-Priority/MCP%20Servers/Terraform/aws-terraform-mcp/README.md) - Full documentation
- [QUICKSTART.md](file:///f:/NWCOURSE/PROJECTS/High-Priority/MCP%20Servers/Terraform/aws-terraform-mcp/QUICKSTART.md) - Quick reference
- [Walkthrough](file:///C:/Users/Admin/.gemini/antigravity/brain/768b13e8-68e1-4a68-a821-7f6db112eac6/walkthrough.md) - Implementation details

---

## ✅ You're All Set!

Your MCP servers are configured and ready to use. Simply:
1. Copy the config to Claude Desktop
2. Restart Claude Desktop
3. Start asking questions about AWS costs and Terraform infrastructure!

Enjoy your new AWS cost management superpowers! 🚀
