"""Configuration management using Pydantic settings."""

from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # AWS Credentials
    aws_profile: str = Field(default="default", description="AWS profile name")
    aws_region: str = Field(default="us-east-1", description="AWS region")
    aws_access_key_id: Optional[str] = Field(default=None, description="AWS access key ID")
    aws_secret_access_key: Optional[str] = Field(default=None, description="AWS secret access key")
    
    # Terraform
    terraform_working_dir: str = Field(default=".", description="Terraform working directory")
    terraform_binary: str = Field(default="terraform", description="Path to terraform binary")
    
    # Infracost
    infracost_api_key: Optional[str] = Field(default=None, description="Infracost API key")
    use_infracost: bool = Field(default=False, description="Use Infracost API for cost estimation")
    
    # Cost Explorer
    cost_explorer_granularity: str = Field(default="DAILY", description="Cost Explorer granularity (DAILY/MONTHLY)")
    cost_forecast_confidence: int = Field(default=80, description="Cost forecast confidence level (50/80)")
    
    # Cache
    pricing_cache_ttl_hours: int = Field(default=24, description="Pricing cache TTL in hours")
    cost_cache_ttl_hours: int = Field(default=1, description="Cost data cache TTL in hours")
    
    def get_aws_credentials(self) -> dict:
        """Get AWS credentials as a dictionary."""
        creds = {}
        if self.aws_access_key_id:
            creds["aws_access_key_id"] = self.aws_access_key_id
        if self.aws_secret_access_key:
            creds["aws_secret_access_key"] = self.aws_secret_access_key
        return creds


# Global settings instance
settings = Settings()
