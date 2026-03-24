"""Text-to-speech providers: Fish Speech and edge-tts."""

from __future__ import annotations

import asyncio
import json
import subprocess
from abc import ABC, abstractmethod
from pathlib import Path

from vidpipe.config import Config


class TTSProvider(ABC):
    """Base class for TTS providers."""

    @abstractmethod
    async def synthesize(self, text: str, output_path: Path) -> float:
        """Generate speech audio from text.

        Returns the duration of the generated audio in seconds.
        """
        ...


class FishSpeechProvider(TTSProvider):
    """Fish Speech TTS via the Fish Audio cloud API."""

    def __init__(self, config: Config) -> None:
        self.api_key = config.tts.fish_speech.api_key
        self.model = config.tts.fish_speech.model
        self.voice = config.tts.fish_speech.voice

    async def synthesize(self, text: str, output_path: Path) -> float:
        from fish_audio_sdk import Session, TTSRequest

        session = Session(self.api_key)
        request = TTSRequest(text=text)

        # fish-audio-sdk returns audio bytes
        output_path.parent.mkdir(parents=True, exist_ok=True)

        audio_bytes = b""
        for chunk in session.tts(request):
            audio_bytes += chunk

        output_path.write_bytes(audio_bytes)
        return _get_audio_duration(output_path)


class EdgeTTSProvider(TTSProvider):
    """Free TTS using Microsoft Edge's online TTS service."""

    def __init__(self, config: Config) -> None:
        self.voice = config.tts.edge_tts.voice
        self.rate = config.tts.edge_tts.rate

    async def synthesize(self, text: str, output_path: Path) -> float:
        import edge_tts

        output_path.parent.mkdir(parents=True, exist_ok=True)

        communicate = edge_tts.Communicate(
            text=text,
            voice=self.voice,
            rate=self.rate,
        )
        await communicate.save(str(output_path))
        return _get_audio_duration(output_path)


def get_tts_provider(config: Config) -> TTSProvider:
    """Factory: return the configured TTS provider."""
    provider_name = config.tts.provider
    if provider_name == "fish-speech":
        return FishSpeechProvider(config)
    elif provider_name == "edge-tts":
        return EdgeTTSProvider(config)
    else:
        raise ValueError(f"Unknown TTS provider: {provider_name}")


def _get_audio_duration(path: Path) -> float:
    """Get audio duration in seconds using ffprobe."""
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                str(path),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        info = json.loads(result.stdout)
        return float(info["format"]["duration"])
    except (subprocess.CalledProcessError, KeyError, ValueError):
        # Fallback: estimate from file size (rough, ~16kB/s for mp3)
        size = path.stat().st_size
        return size / 16000.0
