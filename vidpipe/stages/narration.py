"""Narration stage: generate TTS audio for each storyboard frame.

Reads 03_storyboard.json, generates audio files per frame using the
configured TTS provider, then updates frame timings based on actual
audio durations.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from rich.console import Console
from rich.progress import Progress

from vidpipe.config import Config
from vidpipe.models import Storyboard, load_artifact, save_artifact
from vidpipe.providers.tts import get_tts_provider

console = Console()


async def _run_async(project_dir: Path, config: Config) -> Storyboard:
    """Async implementation of narration generation."""
    storyboard_path = project_dir / "03_storyboard.json"
    if not storyboard_path.exists():
        raise FileNotFoundError(f"Storyboard not found: {storyboard_path}")

    storyboard = load_artifact(storyboard_path, Storyboard)
    narration_dir = project_dir / "narration"
    narration_dir.mkdir(parents=True, exist_ok=True)

    tts = get_tts_provider(config)
    console.print(f"[bold]Generating narration:[/bold] {storyboard.title}")
    console.print(f"  Provider: {config.tts.provider}")
    console.print(f"  Frames: {len(storyboard.frames)}")

    # Generate audio for each frame
    actual_durations: list[float] = []

    with Progress() as progress:
        task = progress.add_task("Generating audio...", total=len(storyboard.frames))

        for frame in storyboard.frames:
            output_path = narration_dir / f"{frame.segment_id}.mp3"

            if output_path.exists():
                console.print(f"  [dim]Skipping {frame.segment_id} (exists)[/dim]")
                # Still need to get duration
                from vidpipe.providers.tts import _get_audio_duration
                duration = _get_audio_duration(output_path)
            else:
                duration = await tts.synthesize(
                    text=frame.narration_text,
                    output_path=output_path,
                )
                console.print(
                    f"  [green]{frame.segment_id}[/green]: {duration:.1f}s "
                    f"({output_path.name})"
                )

            actual_durations.append(duration)
            progress.update(task, advance=1)

    # Update storyboard timings with actual audio durations
    current_time = 0.0
    for frame, duration in zip(storyboard.frames, actual_durations):
        frame.start_time = round(current_time, 2)
        frame.duration = round(duration, 2)
        frame.end_time = round(current_time + duration, 2)
        current_time = frame.end_time + 0.5  # transition padding

    storyboard.total_duration = round(
        storyboard.frames[-1].end_time if storyboard.frames else 0.0, 2
    )

    # Save updated storyboard with actual timings
    save_artifact(storyboard_path, storyboard)
    console.print(f"[green]Narration complete.[/green] Updated timings in storyboard.")
    console.print(f"[bold]Actual total duration:[/bold] {storyboard.total_duration:.1f}s")

    return storyboard


def run(project_dir: Path, config: Config) -> Storyboard:
    """Generate TTS narration for all storyboard frames.

    Args:
        project_dir: Path to the project directory.
        config: Pipeline configuration.

    Returns:
        Updated Storyboard with actual audio timings.
    """
    return asyncio.run(_run_async(project_dir, config))
