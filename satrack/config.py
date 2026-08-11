"""Application configuration loaded from TOML and environment variables."""
from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ObserverConfig(BaseSettings):
    """Observer location settings."""
    model_config = SettingsConfigDict(extra="ignore")
    
    latitude: float = Field(default=28.4921, ge=-90, le=90)
    longitude: float = Field(default=77.1967, ge=-180, le=180)
    elevation_m: float = Field(default=25.0)
    name: str = "Maidan garhi"


class TLEConfig(BaseSettings):
    """TLE fetching settings."""
    model_config = SettingsConfigDict(extra="ignore")
    
    default_groups: list[str] = Field(default=["stations"])
    cache_dir: Path = Field(default=Path.home() / ".cache" / "satrack" / "tle")
    max_age_hours: int = Field(default=6, ge=1)


class Settings(BaseSettings):
    """Top-level settings."""
    model_config = SettingsConfigDict(
        env_prefix="SATRACK_",
        env_nested_delimiter="__",
        toml_file=Path.home() / ".config" / "satrack" / "config.toml",
        extra="ignore",
    )

    observer: ObserverConfig = Field(default_factory=ObserverConfig)
    tle: TLEConfig = Field(default_factory=TLEConfig)
