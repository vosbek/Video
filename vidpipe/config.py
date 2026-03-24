"""Configuration loading and validation."""

from __future__ import annotations

import os
from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class FishSpeechConfig(BaseModel):
    api_key: str = Field(default="")
    model: str = "default"
    voice: str = "default"


class EdgeTTSConfig(BaseModel):
    voice: str = "en-US-GuyNeural"
    rate: str = "+0%"


class TTSConfig(BaseModel):
    provider: str = "edge-tts"
    fish_speech: FishSpeechConfig = Field(default_factory=FishSpeechConfig)
    edge_tts: EdgeTTSConfig = Field(default_factory=EdgeTTSConfig)


class VideoConfig(BaseModel):
    resolution: tuple[int, int] = (1920, 1080)
    fps: int = 30
    target_duration: int = 180


class BrowserRecordingConfig(BaseModel):
    viewport: tuple[int, int] = (1920, 1080)


class TerminalRecordingConfig(BaseModel):
    width: int = 120
    height: int = 35
    font_size: int = 22
    theme: str = "Dracula"


class Config(BaseModel):
    tts: TTSConfig = Field(default_factory=TTSConfig)
    video: VideoConfig = Field(default_factory=VideoConfig)
    browser_recording: BrowserRecordingConfig = Field(default_factory=BrowserRecordingConfig)
    terminal_recording: TerminalRecordingConfig = Field(default_factory=TerminalRecordingConfig)


def _resolve_env_vars(data: dict) -> dict:
    """Recursively resolve ${ENV_VAR} references in string values."""
    resolved = {}
    for key, value in data.items():
        if isinstance(value, dict):
            resolved[key] = _resolve_env_vars(value)
        elif isinstance(value, str) and value.startswith("${") and value.endswith("}"):
            env_var = value[2:-1]
            resolved[key] = os.environ.get(env_var, "")
        else:
            resolved[key] = value
    return resolved


def load_config(config_path: Path | None = None) -> Config:
    """Load configuration from YAML file, falling back to defaults."""
    if config_path is None:
        config_path = Path("config.yaml")

    if config_path.exists():
        raw = yaml.safe_load(config_path.read_text()) or {}
        raw = _resolve_env_vars(raw)
        return Config.model_validate(raw)

    return Config()
