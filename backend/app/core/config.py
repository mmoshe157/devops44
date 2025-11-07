"""
Configuration settings for Agentic-Ops
"""
from typing import Optional
from pydantic import Field, validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Application
    APP_ENV: str = "development"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    API_V1_PREFIX: str = "/api/v1"

    # Security
    SECRET_KEY: str = Field(..., min_length=32)
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 1440

    # Anthropic API
    ANTHROPIC_API_KEY: str = Field(..., description="Anthropic API key for Claude")
    CLAUDE_MODEL: str = "claude-sonnet-4-20250514"
    CLAUDE_TEMPERATURE_EXECUTION: float = 0.0
    CLAUDE_TEMPERATURE_PLANNING: float = 0.3
    CLAUDE_MAX_TOKENS: int = 16384
    CLAUDE_RATE_LIMIT_RPM: int = 50
    CLAUDE_RATE_LIMIT_TPM: int = 40000

    # OpenAI (optional)
    OPENAI_API_KEY: Optional[str] = None
    PATTERN_EMBEDDING_MODEL: str = "text-embedding-3-small"

    # Database
    DATABASE_URL: str = Field(
        ...,
        description="Async PostgreSQL connection URL"
    )
    DATABASE_URL_SYNC: str = Field(
        ...,
        description="Sync PostgreSQL connection URL for Alembic"
    )
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10

    # Qdrant
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_API_KEY: Optional[str] = None
    QDRANT_COLLECTION_NAME: str = "task_patterns"

    # RabbitMQ
    RABBITMQ_URL: str = "amqp://guest:guest@localhost:5672/"
    RABBITMQ_MANAGEMENT_PORT: int = 15672

    # MinIO/S3
    S3_ENDPOINT_URL: str = "http://localhost:9000"
    S3_ACCESS_KEY: str = "minioadmin"
    S3_SECRET_KEY: str = "minioadmin"
    S3_BUCKET_NAME: str = "agentic-ops-snapshots"
    S3_REGION: str = "us-east-1"

    # Vault
    VAULT_ADDR: str = "http://localhost:8200"
    VAULT_TOKEN: str = Field(..., description="Vault authentication token")

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Health Monitoring
    HEALTH_CHECK_INTERVAL: int = 300  # seconds
    COMPONENT_CHECK_INTERVAL: int = 600  # seconds
    ALERT_EMAIL: Optional[str] = None
    ALERT_SLACK_WEBHOOK: Optional[str] = None

    # Pattern Learning
    PATTERN_SIMILARITY_THRESHOLD: float = 0.85

    # Rollback
    SNAPSHOT_RETENTION_DAYS: int = 90
    AUTO_ROLLBACK_ON_FAILURE: bool = True

    # Tool Paths - DevOps
    TERRAFORM_PATH: str = "/usr/local/bin/terraform"
    KUBECTL_PATH: str = "/usr/local/bin/kubectl"
    DOCKER_HOST: str = "unix:///var/run/docker.sock"
    HELM_PATH: str = "/usr/local/bin/helm"
    ANSIBLE_PATH: str = "/usr/local/bin/ansible-playbook"
    GIT_DEFAULT_BRANCH: str = "main"

    # Tool Integrations - IT
    AD_SERVER: Optional[str] = None
    AD_USERNAME: Optional[str] = None
    AD_PASSWORD: Optional[str] = None
    AD_DOMAIN: Optional[str] = None

    M365_TENANT_ID: Optional[str] = None
    M365_CLIENT_ID: Optional[str] = None
    M365_CLIENT_SECRET: Optional[str] = None

    LDAP_SERVER: Optional[str] = None
    LDAP_BIND_DN: Optional[str] = None
    LDAP_BIND_PASSWORD: Optional[str] = None

    SERVICENOW_INSTANCE: Optional[str] = None
    SERVICENOW_USERNAME: Optional[str] = None
    SERVICENOW_PASSWORD: Optional[str] = None

    # Cloud Providers (optional)
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_DEFAULT_REGION: str = "us-east-1"

    AZURE_SUBSCRIPTION_ID: Optional[str] = None
    AZURE_TENANT_ID: Optional[str] = None
    AZURE_CLIENT_ID: Optional[str] = None
    AZURE_CLIENT_SECRET: Optional[str] = None

    GCP_PROJECT_ID: Optional[str] = None
    GCP_SERVICE_ACCOUNT_KEY_PATH: Optional[str] = None

    @validator("DATABASE_URL")
    def validate_database_url(cls, v: str) -> str:
        """Ensure async database URL"""
        if not v.startswith("postgresql+asyncpg://"):
            raise ValueError("DATABASE_URL must use asyncpg driver")
        return v

    @validator("DATABASE_URL_SYNC")
    def validate_database_url_sync(cls, v: str) -> str:
        """Ensure sync database URL"""
        if not v.startswith("postgresql://"):
            raise ValueError("DATABASE_URL_SYNC must use standard postgresql driver")
        return v

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # Ignore extra fields from .env file


# Singleton settings instance
settings = Settings()
