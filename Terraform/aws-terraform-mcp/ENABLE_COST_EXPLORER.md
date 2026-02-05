# Enable AWS Cost Explorer - Quick Guide

## ✅ IAM Permissions: Already Have Them!

Since you're using `lightspeed_admin` with admin privileges, you already have all necessary permissions.

## 🎯 One-Time Setup: Enable Cost Explorer

Cost Explorer is **disabled by default** on new AWS accounts and must be enabled manually.

### Quick Enable (2 minutes)

1. **Open AWS Console**: https://console.aws.amazon.com/billing/home#/costexplorer

2. **Click "Enable Cost Explorer"** button

3. **Done!** Cost Explorer is now enabled

### What to Expect

- **Immediate**: Cost Explorer is enabled instantly
- **First data**: Available within 24 hours
- **Historical data**: Last 12 months available after 24 hours

### Cost

- **Enablement**: FREE
- **API calls**: ~$0.01 per request
- **MCP Server**: Uses caching to minimize costs (~$1-5/month)

## 🧪 Test It Works

After enabling, test in Claude Desktop:

```
"What is my current AWS spend this month?"
```

Or via CLI:

```powershell
aws ce get-cost-and-usage --time-period Start=2026-02-01,End=2026-02-04 --granularity DAILY --metrics UnblendedCost
```

## 🎉 That's It!

Once enabled, your MCP servers will immediately start working. No restart needed!

---

**Direct Link**: https://console.aws.amazon.com/billing/home#/costexplorer
