from typing import Literal

from pydantic import HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
    webhook_url: HttpUrl
    webhook_timeout_seconds: int
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"]


settings = Settings()
