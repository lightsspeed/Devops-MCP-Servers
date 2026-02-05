"""AWS client factory using boto3."""

import boto3
from typing import Optional
from functools import lru_cache
from ..config import settings


class AWSClientFactory:
    """Factory for creating boto3 clients with consistent configuration."""
    
    def __init__(self):
        """Initialize the AWS client factory."""
        self._session: Optional[boto3.Session] = None
    
    @property
    def session(self) -> boto3.Session:
        """Get or create a boto3 session."""
        if self._session is None:
            session_kwargs = {"region_name": settings.aws_region}
            
            # Use profile if specified and no explicit credentials
            if settings.aws_profile and not settings.aws_access_key_id:
                session_kwargs["profile_name"] = settings.aws_profile
            
            # Use explicit credentials if provided
            creds = settings.get_aws_credentials()
            if creds:
                session_kwargs.update(creds)
            
            self._session = boto3.Session(**session_kwargs)
        
        return self._session
    
    def get_client(self, service_name: str, region: Optional[str] = None):
        """
        Get a boto3 client for the specified service.
        
        Args:
            service_name: AWS service name (e.g., 'ce', 'pricing', 'ec2')
            region: Optional region override
            
        Returns:
            boto3 client instance
        """
        client_kwargs = {}
        if region:
            client_kwargs["region_name"] = region
        
        return self.session.client(service_name, **client_kwargs)
    
    @property
    def cost_explorer(self):
        """Get Cost Explorer client."""
        return self.get_client("ce")
    
    @property
    def pricing(self):
        """Get Pricing API client (must use us-east-1)."""
        return self.get_client("pricing", region="us-east-1")
    
    @property
    def compute_optimizer(self):
        """Get Compute Optimizer client."""
        return self.get_client("compute-optimizer")
    
    @property
    def ec2(self):
        """Get EC2 client."""
        return self.get_client("ec2")
    
    @property
    def rds(self):
        """Get RDS client."""
        return self.get_client("rds")


# Global AWS client factory instance
@lru_cache(maxsize=1)
def get_aws_client() -> AWSClientFactory:
    """Get the global AWS client factory instance."""
    return AWSClientFactory()
