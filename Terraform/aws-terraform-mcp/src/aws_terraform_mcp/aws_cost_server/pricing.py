"""AWS Pricing API wrapper."""

import json
from typing import Dict, Any, Optional
from ..shared.aws_client import get_aws_client
from ..shared.cache import get_cache
from ..config import settings


class PricingClient:
    """Wrapper for AWS Pricing API."""
    
    def __init__(self):
        """Initialize Pricing client."""
        self.client = get_aws_client().pricing
        self.cache = get_cache()
    
    def get_product_pricing(
        self,
        service_code: str,
        filters: list[Dict[str, str]],
        max_results: int = 1
    ) -> Optional[Dict[str, Any]]:
        """
        Get product pricing from AWS Pricing API.
        
        Args:
            service_code: AWS service code (e.g., 'AmazonEC2')
            filters: List of filter dictionaries
            max_results: Maximum results to return
            
        Returns:
            Pricing data or None if not found
        """
        # Build cache key
        filter_str = json.dumps(filters, sort_keys=True)
        cache_key = self.cache.pricing_key(
            service_code,
            "product",
            settings.aws_region,
            filters=filter_str
        )
        
        # Check cache
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        try:
            # Query Pricing API
            response = self.client.get_products(
                ServiceCode=service_code,
                Filters=filters,
                MaxResults=max_results
            )
            
            if response.get("PriceList"):
                price_item = json.loads(response["PriceList"][0])
                
                # Cache result
                self.cache.set(cache_key, price_item)
                
                return price_item
        
        except Exception:
            pass
        
        return None
    
    def get_ec2_pricing(
        self,
        instance_type: str,
        region: str,
        operating_system: str = "Linux"
    ) -> Optional[float]:
        """
        Get EC2 instance hourly pricing.
        
        Args:
            instance_type: EC2 instance type
            region: AWS region
            operating_system: Operating system
            
        Returns:
            Hourly price or None
        """
        filters = [
            {"Type": "TERM_MATCH", "Field": "instanceType", "Value": instance_type},
            {"Type": "TERM_MATCH", "Field": "location", "Value": self._get_location_name(region)},
            {"Type": "TERM_MATCH", "Field": "operatingSystem", "Value": operating_system},
            {"Type": "TERM_MATCH", "Field": "tenancy", "Value": "Shared"},
            {"Type": "TERM_MATCH", "Field": "capacitystatus", "Value": "Used"}
        ]
        
        price_item = self.get_product_pricing("AmazonEC2", filters)
        
        if price_item:
            return self._extract_on_demand_price(price_item)
        
        return None
    
    def get_rds_pricing(
        self,
        instance_class: str,
        region: str,
        engine: str = "PostgreSQL"
    ) -> Optional[float]:
        """
        Get RDS instance hourly pricing.
        
        Args:
            instance_class: RDS instance class
            region: AWS region
            engine: Database engine
            
        Returns:
            Hourly price or None
        """
        filters = [
            {"Type": "TERM_MATCH", "Field": "instanceType", "Value": instance_class},
            {"Type": "TERM_MATCH", "Field": "location", "Value": self._get_location_name(region)},
            {"Type": "TERM_MATCH", "Field": "databaseEngine", "Value": engine}
        ]
        
        price_item = self.get_product_pricing("AmazonRDS", filters)
        
        if price_item:
            return self._extract_on_demand_price(price_item)
        
        return None
    
    def _extract_on_demand_price(self, price_item: Dict[str, Any]) -> Optional[float]:
        """
        Extract on-demand hourly price from pricing item.
        
        Args:
            price_item: Pricing item from API
            
        Returns:
            Hourly price or None
        """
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
        
        return None
    
    def _get_location_name(self, region: str) -> str:
        """Convert AWS region code to location name."""
        region_map = {
            "us-east-1": "US East (N. Virginia)",
            "us-east-2": "US East (Ohio)",
            "us-west-1": "US West (N. California)",
            "us-west-2": "US West (Oregon)",
            "eu-west-1": "EU (Ireland)",
            "eu-west-2": "EU (London)",
            "eu-central-1": "EU (Frankfurt)",
            "ap-southeast-1": "Asia Pacific (Singapore)",
            "ap-southeast-2": "Asia Pacific (Sydney)",
            "ap-northeast-1": "Asia Pacific (Tokyo)",
            "ap-south-1": "Asia Pacific (Mumbai)",
            "sa-east-1": "South America (Sao Paulo)",
            "ca-central-1": "Canada (Central)",
        }
        
        return region_map.get(region, "US East (N. Virginia)")
