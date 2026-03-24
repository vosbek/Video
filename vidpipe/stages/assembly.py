"""Assembly stage: combine narration audio + visual assets into final MP4.

Uses MoviePy to compose video clips from storyboard frames, overlay
narration audio, apply transitions, and export the final video.
"""

from __future__ import annotations

from pathlib import Path

from rich.console import Console

from vidpipe.config import Config
from vidpipe.models import Storyboard, Transition, load_artifact

console = Console()


def run(project_dir: Path, config: Config) -> Path:
    """Assemble the final video from narration + visuals.

    Args:
        project_dir: Path to the project directory.
        config: Pipeline configuration.

    Returns:
        Path to the final MP4 file.
    """
    from moviepy import (
        AudioFileClip,
        CompositeVideoClip,
        ImageClip,
        VideoFileClip,
        concatenate_videoclips,
    )

    storyboard_path = project_dir / "03_storyboard.json"
    if not storyboard_path.exists():
        raise FileNotFoundError(f"Storyboard not found: {storyboard_path}")

    storyboard = load_artifact(storyboard_path, Storyboard)
    narration_dir = project_dir / "narration"
    visuals_dir = project_dir / "visuals"
    output_path = project_dir / "final.mp4"

    width, height = config.video.resolution
    fps = config.video.fps

    console.print(f"[bold]Assembling video:[/bold] {storyboard.title}")
    console.print(f"  Resolution: {width}x{height} @ {fps}fps")
    console.print(f"  Frames: {len(storyboard.frames)}")

    clips = []

    for frame in storyboard.frames:
        # Find the visual asset
        visual_path = _find_visual(visuals_dir, frame.segment_id)
        if visual_path is None:
            console.print(f"  [yellow]Warning:[/yellow] No visual for {frame.segment_id}")
            continue

        # Create video clip from visual
        if visual_path.suffix in (".mp4", ".webm", ".mov"):
            clip = VideoFileClip(str(visual_path))
            # Trim or loop to match narration duration
            if clip.duration < frame.duration:
                clip = clip.loop(duration=frame.duration)
            elif clip.duration > frame.duration:
                clip = clip.subclipped(0, frame.duration)
        else:
            # Image — create a still clip
            clip = ImageClip(str(visual_path), duration=frame.duration)

        # Resize to target resolution
        clip = clip.resized((width, height))

        # Add narration audio
        audio_path = narration_dir / f"{frame.segment_id}.mp3"
        if audio_path.exists():
            audio = AudioFileClip(str(audio_path))
            clip = clip.with_audio(audio)

        # Apply transition effects
        if frame.transition == Transition.CROSSFADE and len(clips) > 0:
            clip = clip.with_effects([_crossfade_in(0.5)])
        elif frame.transition == Transition.FADE_TO_BLACK:
            clip = clip.with_effects([_fade_out(1.0)])

        clips.append(clip)
        console.print(
            f"  [{frame.segment_id}] {frame.duration:.1f}s - {visual_path.name}"
        )

    if not clips:
        raise RuntimeError("No clips to assemble — check your visuals directory")

    # Concatenate all clips
    final = concatenate_videoclips(clips, method="compose")

    # Export
    console.print(f"[bold]Exporting:[/bold] {output_path}")
    final.write_videofile(
        str(output_path),
        fps=fps,
        codec="libx264",
        audio_codec="aac",
        logger="bar",
    )

    # Clean up
    final.close()
    for clip in clips:
        clip.close()

    console.print(f"[green]Video assembled:[/green] {output_path}")
    console.print(f"[bold]Duration:[/bold] {storyboard.total_duration:.1f}s")

    return output_path


def _find_visual(visuals_dir: Path, segment_id: str) -> Path | None:
    """Find a visual asset by segment ID (any supported extension)."""
    for ext in (".mp4", ".webm", ".mov", ".png", ".jpg", ".jpeg"):
        path = visuals_dir / f"{segment_id}{ext}"
        if path.exists():
            return path
    return None


def _crossfade_in(duration: float):
    """Create a crossfade-in effect."""
    from moviepy.video.fx import CrossFadeIn
    return CrossFadeIn(duration)


def _fade_out(duration: float):
    """Create a fade-out effect."""
    from moviepy.video.fx import FadeOut
    return FadeOut(duration)
