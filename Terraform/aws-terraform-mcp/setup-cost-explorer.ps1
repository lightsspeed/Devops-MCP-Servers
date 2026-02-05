#!/usr/bin/env pwsh
# Enable Cost Explorer and Setup IAM Permissions

Write-Host "🔧 AWS Cost Explorer Setup Script" -ForegroundColor Cyan
Write-Host "=================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Get current user/role
Write-Host "Step 1: Identifying current IAM identity..." -ForegroundColor Yellow
$identity = aws sts get-caller-identity --output json | ConvertFrom-Json
$accountId = $identity.Account
$arn = $identity.Arn

Write-Host "  Account ID: $accountId" -ForegroundColor Green
Write-Host "  ARN: $arn" -ForegroundColor Green
Write-Host ""

# Step 2: Create IAM Policy
Write-Host "Step 2: Creating IAM policy for Cost Explorer access..." -ForegroundColor Yellow
$policyResult = aws iam create-policy `
    --policy-name CostExplorerMCPAccess `
    --policy-document file://cost-explorer-policy.json `
    --output json 2>&1

if ($LASTEXITCODE -eq 0) {
    $policy = $policyResult | ConvertFrom-Json
    $policyArn = $policy.Policy.Arn
    Write-Host "  ✅ Policy created: $policyArn" -ForegroundColor Green
} elseif ($policyResult -like "*EntityAlreadyExists*") {
    $policyArn = "arn:aws:iam::${accountId}:policy/CostExplorerMCPAccess"
    Write-Host "  ℹ️  Policy already exists: $policyArn" -ForegroundColor Yellow
} else {
    Write-Host "  ❌ Failed to create policy: $policyResult" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Step 3: Attach policy to current user
Write-Host "Step 3: Attaching policy to current IAM identity..." -ForegroundColor Yellow

# Check if it's a user or role
if ($arn -like "*:user/*") {
    $userName = ($arn -split "/")[-1]
    Write-Host "  Detected IAM User: $userName" -ForegroundColor Cyan
    
    aws iam attach-user-policy `
        --user-name $userName `
        --policy-arn $policyArn 2>&1
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✅ Policy attached to user: $userName" -ForegroundColor Green
    } else {
        Write-Host "  ⚠️  Could not attach policy automatically" -ForegroundColor Yellow
        Write-Host "  Please attach manually in AWS Console" -ForegroundColor Yellow
    }
} elseif ($arn -like "*:role/*") {
    $roleName = ($arn -split "/")[-1]
    Write-Host "  Detected IAM Role: $roleName" -ForegroundColor Cyan
    
    aws iam attach-role-policy `
        --role-name $roleName `
        --policy-arn $policyArn 2>&1
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✅ Policy attached to role: $roleName" -ForegroundColor Green
    } else {
        Write-Host "  ⚠️  Could not attach policy automatically" -ForegroundColor Yellow
        Write-Host "  Please attach manually in AWS Console" -ForegroundColor Yellow
    }
} else {
    Write-Host "  ⚠️  Unknown identity type" -ForegroundColor Yellow
}
Write-Host ""

# Step 4: Enable Cost Explorer (Manual step)
Write-Host "Step 4: Enable Cost Explorer (Manual Action Required)" -ForegroundColor Yellow
Write-Host "  ⚠️  Cost Explorer must be enabled via AWS Console" -ForegroundColor Yellow
Write-Host ""
Write-Host "  To enable Cost Explorer:" -ForegroundColor Cyan
Write-Host "  1. Go to: https://console.aws.amazon.com/billing/" -ForegroundColor White
Write-Host "  2. Click 'Cost Explorer' in the left sidebar" -ForegroundColor White
Write-Host "  3. Click 'Enable Cost Explorer'" -ForegroundColor White
Write-Host "  4. Wait 24 hours for data to populate" -ForegroundColor White
Write-Host ""

# Step 5: Test access
Write-Host "Step 5: Testing Cost Explorer access..." -ForegroundColor Yellow
$testResult = aws ce get-cost-and-usage `
    --time-period Start=2026-02-01,End=2026-02-04 `
    --granularity DAILY `
    --metrics UnblendedCost `
    --output json 2>&1

if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✅ Cost Explorer is enabled and accessible!" -ForegroundColor Green
    Write-Host ""
    Write-Host "🎉 Setup Complete! Your MCP servers can now access AWS costs." -ForegroundColor Green
} elseif ($testResult -like "*not enabled for cost explorer*") {
    Write-Host "  ⚠️  Cost Explorer is not yet enabled" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "📋 Next Steps:" -ForegroundColor Cyan
    Write-Host "  1. Enable Cost Explorer in AWS Console (see link above)" -ForegroundColor White
    Write-Host "  2. Wait 24 hours for initial data" -ForegroundColor White
    Write-Host "  3. Try asking Claude: 'What is my current AWS spend?'" -ForegroundColor White
} else {
    Write-Host "  ❌ Error: $testResult" -ForegroundColor Red
}
Write-Host ""
