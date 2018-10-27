"""
Configuration settings for SAP Ariba Punchout Catalog Integration
"""
import os
from typing import Optional
from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    # Application Configuration
    app_name: str = "SAP Ariba Punchout Catalog"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = True
    log_level: str = "INFO"
    
    # SAP Ariba Configuration
    ariba_base_url: str = "https://ariba.example.com"
    ariba_username: str = "your_ariba_username"
    ariba_password: str = "your_ariba_password"
    ariba_shared_secret: str = "your_shared_secret"
    
    # SSL/TLS Configuration
    ssl_cert_path: Optional[str] = "./certs/server.crt"
    ssl_key_path: Optional[str] = "./certs/server.key"
    ca_cert_path: Optional[str] = "./certs/ca.crt"
    
    # Security
    secret_key: str = "your-secret-key-here-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Database
    database_url: str = "sqlite:///./punchout_catalog.db"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
