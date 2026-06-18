from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    anthropic_api_key: str = Field(default="")
    model_name: str = Field(default="global.anthropic.claude-sonnet-4-6")
    max_tokens: int = Field(default=4096)
    microservice_host: str = Field(default="127.0.0.1")
    microservice_port: int = Field(default=8000)


settings = Settings()
