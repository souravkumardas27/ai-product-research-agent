"""
Configuration management for AI Product Research & Prototype Builder.
Centralized settings for API keys, model configurations, and environment variables.
"""

import os
import logging
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # API Keys
    google_api_key: str = Field(
        default="",
        description="Google AI API key for Gemini models"
    )
    
    # Model Configuration
    flash_model: str = Field(
        default="gemini-2.0-flash",
        description="Gemini Flash model for fast agents"
    )
    pro_model: str = Field(
        default="gemini-2.5-flash",
        description="Gemini 2.5 Flash model for aggregator agent"
    )
    
    # Agent Configuration
    max_retries: int = Field(default=3, description="Maximum retry attempts for agent calls")
    timeout_seconds: int = Field(default=120, description="Timeout for agent operations")
    
    # Research Loop Configuration
    quality_threshold: float = Field(
        default=0.75,
        description="Quality threshold for research loop agent"
    )
    max_loop_iterations: int = Field(
        default=3,
        description="Maximum iterations for research refinement"
    )
    
    # Memory Configuration
    max_memory_items: int = Field(
        default=100,
        description="Maximum items to store in memory bank"
    )
    context_window_size: int = Field(
        default=32000,
        description="Context window size for compaction"
    )
    
    # API Server Configuration
    api_host: str = Field(default="0.0.0.0", description="API server host")
    api_port: int = Field(default=8080, description="API server port")
    cors_origins: list[str] = Field(
        default=["*"],
        description="CORS allowed origins"
    )
    
    # Logging Configuration
    log_level: str = Field(default="INFO", description="Logging level")
    log_format: str = Field(
        default="json",
        description="Log format: json or text"
    )
    
    # Tool Configuration
    search_results_limit: int = Field(
        default=10,
        description="Maximum search results to return"
    )
    scraper_timeout: int = Field(
        default=30,
        description="Timeout for web scraping operations"
    )
    
    # Deployment Configuration
    environment: str = Field(
        default="development",
        description="Environment: development, staging, production"
    )
    debug: bool = Field(default=False, description="Debug mode")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()


def setup_logging() -> None:
    """Configure application logging."""
    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)
    
    if settings.log_format == "json":
        import structlog
        
        structlog.configure(
            processors=[
                structlog.stdlib.filter_by_level,
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                structlog.stdlib.PositionalArgumentsFormatter(),
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.StackInfoRenderer(),
                structlog.processors.format_exc_info,
                structlog.processors.UnicodeDecoder(),
                structlog.processors.JSONRenderer()
            ],
            context_class=dict,
            logger_factory=structlog.stdlib.LoggerFactory(),
            cache_logger_on_first_use=True,
        )
    else:
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the specified name."""
    if settings.log_format == "json":
        import structlog
        return structlog.get_logger(name)
    else:
        return logging.getLogger(name)


# Initialize logging on module import
setup_logging()


# Validation
def validate_config() -> bool:
    """Validate critical configuration settings."""
    if not settings.google_api_key:
        raise ValueError(
            "GOOGLE_API_KEY is required. Set it in .env file or environment variables."
        )
    
    if settings.quality_threshold < 0 or settings.quality_threshold > 1:
        raise ValueError("quality_threshold must be between 0 and 1")
    
    if settings.max_loop_iterations < 1:
        raise ValueError("max_loop_iterations must be at least 1")
    
    return True


# Export commonly used items
__all__ = [
    "settings",
    "Settings",
    "setup_logging",
    "get_logger",
    "validate_config"
]
