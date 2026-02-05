# Sample Terraform Configuration for Testing

This directory contains a sample Terraform configuration for testing the cost estimation features.

## Usage

```bash
# Initialize Terraform
terraform init

# Create a plan
terraform plan -out=tfplan.binary

# Use MCP tools to estimate costs
terraform_plan(working_dir="./examples/sample-infrastructure")
estimate_plan_cost(plan_file="tfplan.binary", breakdown_by="service")
```

## Expected Costs

Based on us-east-1 pricing:

- **EC2 (t3.medium)**: ~$30.37/month
- **RDS (db.t3.medium)**: ~$49.64/month
- **NAT Gateway**: ~$32.85/month
- **ALB**: ~$16.43/month
- **EBS (20GB gp3)**: ~$1.60/month

**Total**: ~$130.89/month
