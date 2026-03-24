"""Storyboard stage: convert a Script into a timed Storyboard.

This stage reads 02_script.json, computes timing based on narration word
count, assigns transitions, and writes 03_storyboard.json.
"""

from __future__ import annotations

from pathlib import Path

from rich.console import Console

from vidpipe.models import (
    Script,
    Storyboard,
    StoryboardFrame,
    Transition,
    VisualType,
    load_artifact,
    save_artifact,
)

console = Console()

# Speaking rate: words per second (150 wpm = 2.5 wps)
WORDS_PER_SECOND = 2.5
# Minimum duration for any segment
MIN_DURATION = 3.0
# Extra time for segments that need reading (code, text)
READ_TIME_BONUS = 2.0
# Padding between segments for transitions
TRANSITION_PAD = 0.5


def run(project_dir: Path) -> Storyboard:
    """Generate a timed storyboard from a script.

    Args:
        project_dir: Path to the project directory containing 02_script.json.

    Returns:
        The generated Storyboard.
    """
    script_path = project_dir / "02_script.json"
    if not script_path.exists():
        raise FileNotFoundError(f"Script not found: {script_path}")

    script = load_artifact(script_path, Script)
    console.print(f"[bold]Generating storyboard from:[/bold] {script.title}")
    console.print(f"  Segments: {len(script.segments)}")

    frames: list[StoryboardFrame] = []
    current_time = 0.0

    for i, segment in enumerate(script.segments):
        # Estimate duration from narration word count
        word_count = len(segment.narration.split())
        narration_duration = max(word_count / WORDS_PER_SECOND, MIN_DURATION)

        # Add bonus time for content that needs reading
        if segment.visual_type in (VisualType.CODE_SNIPPET, VisualType.TEXT_OVERLAY):
            narration_duration += READ_TIME_BONUS

        duration = round(narration_duration, 1)
        start_time = round(current_time, 1)
        end_time = round(current_time + duration, 1)

        # Choose transition based on position
        if i == 0:
            transition = Transition.CUT
        elif i == len(script.segments) - 1:
            transition = Transition.FADE_TO_BLACK
        else:
            transition = Transition.CROSSFADE

        # Build visual prompt from segment data
        visual_prompt = _build_visual_prompt(segment)

        frame = StoryboardFrame(
            segment_id=segment.id,
            start_time=start_time,
            end_time=end_time,
            duration=duration,
            narration_text=segment.narration,
            visual_type=segment.visual_type,
            visual_prompt=visual_prompt,
            transition=transition,
            screen_url=segment.screen_url,
            screen_actions=segment.screen_actions,
            terminal_commands=segment.terminal_commands,
            vscode_actions=segment.vscode_actions,
            code=segment.code,
            code_language=segment.code_language,
            overlay_text=segment.overlay_text,
            media_path=segment.media_path,
            image_prompt=segment.image_prompt,
        )
        frames.append(frame)

        console.print(
            f"  [{segment.id}] {start_time:.1f}s - {end_time:.1f}s "
            f"({duration:.1f}s) [{segment.visual_type.value}]"
        )

        current_time = end_time + TRANSITION_PAD

    total_duration = round(frames[-1].end_time if frames else 0.0, 1)

    storyboard = Storyboard(
        title=script.title,
        total_duration=total_duration,
        frames=frames,
    )

    # Save artifact
    output_path = project_dir / "03_storyboard.json"
    save_artifact(output_path, storyboard)
    console.print(f"[green]Storyboard saved:[/green] {output_path}")
    console.print(f"[bold]Total duration:[/bold] {total_duration:.1f}s")

    return storyboard


def _build_visual_prompt(segment) -> str:
    """Build a refined visual prompt from segment data."""
    parts = [segment.visual_description]

    if segment.visual_type == VisualType.CODE_SNIPPET and segment.code:
        parts.append(f"Code ({segment.code_language}):\n{segment.code}")
    elif segment.visual_type == VisualType.TEXT_OVERLAY and segment.overlay_text:
        parts.append(f"Text: {segment.overlay_text}")
    elif segment.visual_type == VisualType.GENERATED_IMAGE and segment.image_prompt:
        parts.append(f"Image prompt: {segment.image_prompt}")
    elif segment.visual_type == VisualType.BROWSER_RECORDING and segment.screen_url:
        parts.append(f"URL: {segment.screen_url}")
        if segment.screen_actions:
            parts.append(f"Actions: {', '.join(segment.screen_actions)}")
    elif segment.visual_type == VisualType.TERMINAL_RECORDING and segment.terminal_commands:
        parts.append(f"Commands: {', '.join(segment.terminal_commands)}")
    elif segment.visual_type == VisualType.VSCODE_RECORDING and segment.vscode_actions:
        parts.append(f"VS Code actions: {', '.join(segment.vscode_actions)}")

    return "\n".join(parts)
