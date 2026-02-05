# Troubleshooting MCP Server Connection

## Issue
Claude Desktop is not showing the Terraform and AWS Cost MCP servers, only showing the Kubernetes server.

## ✅ Solution Applied

Updated the Claude Desktop configuration to use the **full Python path**:

```json
{
  "mcpServers": {
    "terraform-cost": {
      "command": "C:\\Python313\\python.exe",  // Changed from "python"
      ...
    },
    "aws-cost": {
      "command": "C:\\Python313\\python.exe",  // Changed from "python"
      ...
    }
  }
}
```

## Steps to Verify

### 1. Check Configuration File
Location: `C:\Users\Admin\AppData\Roaming\Claude\claude_desktop_config.json`

Verify it contains all three servers:
- `kubernetes`
- `terraform-cost`
- `aws-cost`

### 2. Restart Claude Desktop
**IMPORTANT**: You must completely quit and restart Claude Desktop:
1. Right-click Claude in system tray → Quit
2. Or use Task Manager to end the Claude process
3. Relaunch Claude Desktop

### 3. Check for MCP Servers
After restart, look for the tools menu. You should see:
- **Kubernetes tools** (existing)
- **Terraform tools** (6 new tools):
  - terraform_plan
  - terraform_show
  - terraform_validate
  - estimate_plan_cost
  - estimate_resource_cost
  - compare_plans
- **AWS Cost tools** (7 new tools):
  - get_current_month_spend
  - get_daily_spend
  - get_cost_trends
  - get_spend_by_service
  - get_spend_by_tag
  - forecast_month_end_cost
  - get_savings_recommendations

### 4. Check Claude Desktop Logs
If servers still don't appear, check logs:

```powershell
# View latest log file
Get-Content "$env:APPDATA\Claude\logs\mcp*.log" -Tail 50
```

Look for errors related to:
- Python not found
- Module import errors
- Connection failures

## Common Issues & Fixes

### Issue: "Python not found"
**Fix**: Use full Python path in config:
```json
"command": "C:\\Python313\\python.exe"
```

### Issue: "Module 'aws_terraform_mcp' not found"
**Fix**: Ensure PYTHONPATH is set correctly:
```json
"env": {
  "PYTHONPATH": "f:/NWCOURSE/PROJECTS/High-Priority/MCP Servers/Terraform/aws-terraform-mcp/src"
}
```

### Issue: "AWS credentials not configured"
**Fix**: Verify AWS CLI is configured:
```powershell
aws sts get-caller-identity
```

If not configured, set up `.env` file or AWS credentials.

### Issue: Servers start but no tools appear
**Possible causes**:
1. Claude Desktop not fully restarted
2. JSON syntax error in config file
3. Server crashed on startup

**Fix**:
1. Completely quit Claude Desktop (check Task Manager)
2. Validate JSON syntax
3. Check logs for crash details

## Manual Server Test

Test if servers work independently:

### Test Terraform Server
```powershell
cd "f:\NWCOURSE\PROJECTS\High-Priority\MCP Servers\Terraform\aws-terraform-mcp"
$env:PYTHONPATH = "f:/NWCOURSE/PROJECTS/High-Priority/MCP Servers/Terraform/aws-terraform-mcp/src"
C:\Python313\python.exe -m aws_terraform_mcp.terraform_server.main
```

Should start without errors (press Ctrl+C to stop).

### Test AWS Cost Server
```powershell
cd "f:\NWCOURSE\PROJECTS\High-Priority\MCP Servers\Terraform\aws-terraform-mcp"
$env:PYTHONPATH = "f:/NWCOURSE/PROJECTS/High-Priority/MCP Servers/Terraform/aws-terraform-mcp/src"
C:\Python313\python.exe -m aws_terraform_mcp.aws_cost_server.main
```

Should start without errors (press Ctrl+C to stop).

## Expected Behavior After Fix

Once working, you can ask Claude:
- "What is my current AWS spend this month?" → Uses `get_current_month_spend`
- "Estimate the cost of my Terraform plan" → Uses `estimate_plan_cost`
- "Show me cost trends" → Uses `get_cost_trends`

## Still Not Working?

1. **Check Python version**: `python --version` (should be 3.11+)
2. **Reinstall dependencies**:
   ```powershell
   pip install mcp boto3 pydantic pydantic-settings python-dotenv diskcache requests
   ```
3. **Check Claude Desktop version**: Ensure you have the latest version
4. **Review logs**: `$env:APPDATA\Claude\logs\`

## Contact Information

If issues persist, check:
- [MCP Documentation](https://modelcontextprotocol.io)
- [Project README](file:///f:/NWCOURSE/PROJECTS/High-Priority/MCP%20Servers/Terraform/aws-terraform-mcp/README.md)
