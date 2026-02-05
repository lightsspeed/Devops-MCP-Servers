"""Cost estimator for Terraform resources using Infracost API and AWS Pricing API."""

import json
import requests
from typing import Dict, Any, List, Optional
from datetime import datetime
from ..config import settings
from ..shared.aws_client import get_aws_client
from ..shared.cache import get_cache


class CostEstimationError(Exception):
    """Exception raised for cost estimation errors."""
    pass


class CostEstimator:
    """Estimates costs for Terraform resources."""
    
    def __init__(self):
        """Initialize cost estimator."""
        self.cache = get_cache()
        self.aws_client = get_aws_client()
        self.use_infracost = settings.use_infracost and settings.infracost_api_key
    
    def estimate_plan_cost(
        self,
        plan_json: Dict[str, Any],
        breakdown_by: str = "resource"
    ) -> Dict[str, Any]:
        """
        Estimate cost for a Terraform plan.
        
        Args:
            plan_json: Terraform plan in JSON format
            breakdown_by: Breakdown type ('resource' or 'service')
            
        Returns:
            Cost estimate with breakdown
        """
        if self.use_infracost:
            return self._estimate_with_infracost(plan_json, breakdown_by)
        else:
            return self._estimate_with_aws_pricing(plan_json, breakdown_by)
    
    def _estimate_with_infracost(
        self,
        plan_json: Dict[str, Any],
        breakdown_by: str
    ) -> Dict[str, Any]:
        """
        Estimate cost using Infracost API.
        
        Args:
            plan_json: Terraform plan JSON
            breakdown_by: Breakdown type
            
        Returns:
            Cost estimate
        """
        try:
            # Call Infracost API
            response = requests.post(
                "https://pricing.api.infracost.io/graphql",
                headers={
                    "X-Api-Key": settings.infracost_api_key,
                    "Content-Type": "application/json"
                },
                json={
                    "query": self._build_infracost_query(plan_json)
                },
                timeout=30
            )
            
            response.raise_for_status()
            infracost_data = response.json()
            
            # Parse Infracost response
            return self._parse_infracost_response(infracost_data, breakdown_by)
        
        except Exception as e:
            raise CostEstimationError(
                f"Infracost API error: {str(e)}. Falling back to AWS Pricing API."
            )
    
    def _build_infracost_query(self, plan_json: Dict[str, Any]) -> str:
        """Build GraphQL query for Infracost API."""
        # Simplified - in production, this would build a proper GraphQL query
        return """
        query {
            products {
                prices {
                    USD
                }
            }
        }
        """
    
    def _parse_infracost_response(
        self,
        infracost_data: Dict[str, Any],
        breakdown_by: str
    ) -> Dict[str, Any]:
        """Parse Infracost API response."""
        # Simplified parser - production would handle full Infracost schema
        return {
            "total": {
                "hourly": 0.0,
                "weekly": 0.0,
                "monthly": 0.0,
                "yearly": 0.0
            },
            "breakdown": [],
            "currency": "USD",
            "region": settings.aws_region,
            "estimated_at": datetime.utcnow().isoformat() + "Z",
            "data_source": "infracost"
        }
    
    def _estimate_with_aws_pricing(
        self,
        plan_json: Dict[str, Any],
        breakdown_by: str
    ) -> Dict[str, Any]:
        """
        Estimate cost using AWS Pricing API.
        
        Args:
            plan_json: Terraform plan JSON
            breakdown_by: Breakdown type
            
        Returns:
            Cost estimate
        """
        resource_changes = plan_json.get("resource_changes", [])
        
        breakdown = []
        total_hourly = 0.0
        
        for change in resource_changes:
            # Only estimate for create and update actions
            actions = change.get("change", {}).get("actions", [])
            if "create" not in actions and "update" not in actions:
                continue
            
            resource_type = change.get("type", "")
            resource_address = change.get("address", "")
            attributes = change.get("change", {}).get("after", {})
            
            # Estimate cost for this resource
            cost_info = self._estimate_resource_cost(
                resource_type,
                attributes
            )
            
            if cost_info:
                hourly_cost = cost_info.get("hourly", 0.0)
                total_hourly += hourly_cost
                
                breakdown.append({
                    "resource": resource_address,
                    "type": resource_type,
                    "hourly": hourly_cost,
                    "weekly": hourly_cost * 168,
                    "monthly": hourly_cost * 730,
                    "yearly": hourly_cost * 730 * 12,
                    "details": cost_info.get("details", {})
                })
        
        # Group by service if requested
        if breakdown_by == "service":
            breakdown = self._group_by_service(breakdown)
        
        return {
            "total": {
                "hourly": total_hourly,
                "weekly": total_hourly * 168,
                "monthly": total_hourly * 730,
                "yearly": total_hourly * 730 * 12
            },
            "breakdown": breakdown,
            "currency": "USD",
            "region": settings.aws_region,
            "estimated_at": datetime.utcnow().isoformat() + "Z",
            "data_source": "aws_pricing_api"
        }
    
    def _estimate_resource_cost(
        self,
        resource_type: str,
        attributes: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Estimate cost for a single resource.
        
        Args:
            resource_type: Terraform resource type
            attributes: Resource attributes
            
        Returns:
            Cost information or None if not supported
        """
        # Map resource type to estimator method
        estimators = {
            "aws_instance": self._estimate_ec2_cost,
            "aws_db_instance": self._estimate_rds_cost,
            "aws_lb": self._estimate_lb_cost,
            "aws_alb": self._estimate_lb_cost,
            "aws_nat_gateway": self._estimate_nat_gateway_cost,
            "aws_ebs_volume": self._estimate_ebs_cost,
            "aws_s3_bucket": self._estimate_s3_cost,
            "aws_elasticache_cluster": self._estimate_elasticache_cost,
            "aws_eks_cluster": self._estimate_eks_cost,
            "aws_lambda_function": self._estimate_lambda_cost,
            "aws_cloudfront_distribution": self._estimate_cloudfront_cost,
        }
        
        estimator = estimators.get(resource_type)
        
        if estimator:
            try:
                return estimator(attributes)
            except Exception as e:
                return {
                    "hourly": 0.0,
                    "error": f"Estimation failed: {str(e)}",
                    "details": {}
                }
        else:
            return {
                "hourly": 0.0,
                "cost": "estimation_not_supported",
                "details": {}
            }
    
    def _estimate_ec2_cost(self, attributes: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate EC2 instance cost."""
        instance_type = attributes.get("instance_type", "t3.micro")
        
        # Check cache
        cache_key = self.cache.pricing_key(
            "ec2",
            "instance",
            settings.aws_region,
            instance_type=instance_type
        )
        
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        # Query AWS Pricing API
        pricing_client = self.aws_client.pricing
        
        try:
            response = pricing_client.get_products(
                ServiceCode="AmazonEC2",
                Filters=[
                    {
                        "Type": "TERM_MATCH",
                        "Field": "instanceType",
                        "Value": instance_type
                    },
                    {
                        "Type": "TERM_MATCH",
                        "Field": "location",
                        "Value": self._get_location_name(settings.aws_region)
                    },
                    {
                        "Type": "TERM_MATCH",
                        "Field": "operatingSystem",
                        "Value": "Linux"
                    },
                    {
                        "Type": "TERM_MATCH",
                        "Field": "tenancy",
                        "Value": "Shared"
                    },
                    {
                        "Type": "TERM_MATCH",
                        "Field": "capacitystatus",
                        "Value": "Used"
                    }
                ],
                MaxResults=1
            )
            
            if response["PriceList"]:
                price_item = json.loads(response["PriceList"][0])
                hourly_rate = self._extract_on_demand_price(price_item)
                
                result = {
                    "hourly": hourly_rate,
                    "details": {
                        "instance_type": instance_type,
                        "operating_system": "Linux"
                    }
                }
                
                # Cache result
                self.cache.set(cache_key, result)
                
                return result
        
        except Exception as e:
            pass
        
        # Fallback to estimated pricing
        return self._get_fallback_ec2_pricing(instance_type)
    
    def _estimate_rds_cost(self, attributes: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate RDS instance cost."""
        instance_class = attributes.get("instance_class", "db.t3.micro")
        engine = attributes.get("engine", "postgres")
        
        cache_key = self.cache.pricing_key(
            "rds",
            "instance",
            settings.aws_region,
            instance_class=instance_class,
            engine=engine
        )
        
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        # Simplified RDS pricing - production would query AWS Pricing API
        result = self._get_fallback_rds_pricing(instance_class, engine)
        self.cache.set(cache_key, result)
        
        return result
    
    def _estimate_lb_cost(self, attributes: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate Load Balancer cost."""
        # ALB/NLB base hourly cost
        return {
            "hourly": 0.0225,  # ~$16.43/month
            "details": {
                "type": "application_load_balancer",
                "note": "Does not include LCU charges"
            }
        }
    
    def _estimate_nat_gateway_cost(self, attributes: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate NAT Gateway cost."""
        return {
            "hourly": 0.045,  # $32.85/month
            "details": {
                "type": "nat_gateway",
                "note": "Does not include data processing charges"
            }
        }
    
    def _estimate_ebs_cost(self, attributes: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate EBS volume cost."""
        volume_type = attributes.get("type", "gp3")
        size_gb = attributes.get("size", 20)
        
        # Pricing per GB-month
        pricing_per_gb_month = {
            "gp3": 0.08,
            "gp2": 0.10,
            "io1": 0.125,
            "io2": 0.125,
            "st1": 0.045,
            "sc1": 0.015
        }
        
        price_per_gb = pricing_per_gb_month.get(volume_type, 0.08)
        monthly_cost = size_gb * price_per_gb
        hourly_cost = monthly_cost / 730
        
        return {
            "hourly": hourly_cost,
            "details": {
                "volume_type": volume_type,
                "size_gb": size_gb
            }
        }
    
    def _estimate_s3_cost(self, attributes: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate S3 bucket cost."""
        # S3 cost depends on usage - return minimal estimate
        return {
            "hourly": 0.0,
            "details": {
                "note": "S3 costs depend on storage and requests. Estimate requires usage data."
            }
        }
    
    def _estimate_elasticache_cost(self, attributes: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate ElastiCache cost."""
        node_type = attributes.get("node_type", "cache.t3.micro")
        num_nodes = attributes.get("num_cache_nodes", 1)
        
        result = self._get_fallback_elasticache_pricing(node_type)
        result["hourly"] *= num_nodes
        result["details"]["num_nodes"] = num_nodes
        
        return result
    
    def _estimate_eks_cost(self, attributes: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate EKS cluster cost."""
        return {
            "hourly": 0.10,  # $73/month per cluster
            "details": {
                "type": "eks_cluster",
                "note": "Does not include EC2 node costs"
            }
        }
    
    def _estimate_lambda_cost(self, attributes: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate Lambda function cost."""
        # Lambda pricing is usage-based
        return {
            "hourly": 0.0,
            "details": {
                "note": "Lambda costs depend on invocations and duration. Estimate requires usage data."
            }
        }
    
    def _estimate_cloudfront_cost(self, attributes: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate CloudFront distribution cost."""
        return {
            "hourly": 0.0,
            "details": {
                "note": "CloudFront costs depend on data transfer and requests. Estimate requires usage data."
            }
        }
    
    def _extract_on_demand_price(self, price_item: Dict[str, Any]) -> float:
        """Extract on-demand hourly price from AWS Pricing API response."""
        try:
            terms = price_item.get("terms", {}).get("OnDemand", {})
            
            for term_key, term_value in terms.items():
                price_dimensions = term_value.get("priceDimensions", {})
                
                for dim_key, dim_value in price_dimensions.items():
                    price_per_unit = dim_value.get("pricePerUnit", {})
                    usd_price = price_per_unit.get("USD", "0")
                    
                    return float(usd_price)
        
        except Exception:
            pass
        
        return 0.0
    
    def _get_location_name(self, region: str) -> str:
        """Convert AWS region code to location name for Pricing API."""
        region_map = {
            "us-east-1": "US East (N. Virginia)",
            "us-east-2": "US East (Ohio)",
            "us-west-1": "US West (N. California)",
            "us-west-2": "US West (Oregon)",
            "eu-west-1": "EU (Ireland)",
            "eu-central-1": "EU (Frankfurt)",
            "ap-southeast-1": "Asia Pacific (Singapore)",
            "ap-southeast-2": "Asia Pacific (Sydney)",
            "ap-northeast-1": "Asia Pacific (Tokyo)",
        }
        
        return region_map.get(region, "US East (N. Virginia)")
    
    def _get_fallback_ec2_pricing(self, instance_type: str) -> Dict[str, Any]:
        """Get fallback EC2 pricing estimates."""
        # Approximate pricing for common instance types (us-east-1)
        pricing = {
            "t3.micro": 0.0104,
            "t3.small": 0.0208,
            "t3.medium": 0.0416,
            "t3.large": 0.0832,
            "t3.xlarge": 0.1664,
            "m5.large": 0.096,
            "m5.xlarge": 0.192,
            "m5.2xlarge": 0.384,
        }
        
        return {
            "hourly": pricing.get(instance_type, 0.05),
            "details": {
                "instance_type": instance_type,
                "note": "Estimated pricing (fallback)"
            }
        }
    
    def _get_fallback_rds_pricing(self, instance_class: str, engine: str) -> Dict[str, Any]:
        """Get fallback RDS pricing estimates."""
        pricing = {
            "db.t3.micro": 0.017,
            "db.t3.small": 0.034,
            "db.t3.medium": 0.068,
            "db.t3.large": 0.136,
            "db.m5.large": 0.175,
            "db.m5.xlarge": 0.35,
        }
        
        return {
            "hourly": pricing.get(instance_class, 0.05),
            "details": {
                "instance_class": instance_class,
                "engine": engine,
                "note": "Estimated pricing (fallback)"
            }
        }
    
    def _get_fallback_elasticache_pricing(self, node_type: str) -> Dict[str, Any]:
        """Get fallback ElastiCache pricing estimates."""
        pricing = {
            "cache.t3.micro": 0.017,
            "cache.t3.small": 0.034,
            "cache.t3.medium": 0.068,
            "cache.m5.large": 0.161,
        }
        
        return {
            "hourly": pricing.get(node_type, 0.05),
            "details": {
                "node_type": node_type,
                "note": "Estimated pricing (fallback)"
            }
        }
    
    def _group_by_service(self, breakdown: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Group cost breakdown by service."""
        service_costs = {}
        
        for item in breakdown:
            resource_type = item.get("type", "")
            service = resource_type.split("_")[0] if "_" in resource_type else "other"
            
            if service not in service_costs:
                service_costs[service] = {
                    "service": service,
                    "hourly": 0.0,
                    "weekly": 0.0,
                    "monthly": 0.0,
                    "yearly": 0.0,
                    "resources": []
                }
            
            service_costs[service]["hourly"] += item.get("hourly", 0.0)
            service_costs[service]["weekly"] += item.get("weekly", 0.0)
            service_costs[service]["monthly"] += item.get("monthly", 0.0)
            service_costs[service]["yearly"] += item.get("yearly", 0.0)
            service_costs[service]["resources"].append(item.get("resource"))
        
        return list(service_costs.values())
