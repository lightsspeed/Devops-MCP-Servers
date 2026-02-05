output "vpc_id" {
  description = "VPC ID"
  value       = aws_vpc.main.id
}

output "web_instance_id" {
  description = "Web server instance ID"
  value       = aws_instance.web.id
}

output "web_instance_public_ip" {
  description = "Web server public IP"
  value       = aws_instance.web.public_ip
}

output "alb_dns_name" {
  description = "ALB DNS name"
  value       = aws_lb.main.dns_name
}

output "rds_endpoint" {
  description = "RDS endpoint"
  value       = aws_db_instance.main.endpoint
}

output "s3_bucket_name" {
  description = "S3 bucket name"
  value       = aws_s3_bucket.main.id
}
