"""Visuals stage: generate visual assets for each storyboard frame.

Reads 03_storyboard.json and dispatches to the appropriate provider
based on each frame's visual_type. Outputs go to the visuals/ directory.
"""

from __future__ import annotations

import asyncio
import shutil
from pathlib import Path

from rich.console import Console
from rich.progress import Progress

from vidpipe.config import Config
from vidpipe.models import Storyboard, StoryboardFrame, VisualType, load_artifact

console = Console()


async def _generate_frame_visual(
    frame: StoryboardFrame,
    visuals_dir: Path,
    config: Config,
) -> Path:
    """Generate the visual asset for a single storyboard frame."""
    vtype = frame.visual_type

    if vtype == VisualType.BROWSER_RECORDING:
        from vidpipe.providers.browser import record_browser

        output = visuals_dir / f"{frame.segment_id}.mp4"
        if output.exists():
            return output
        return await record_browser(
            url=frame.screen_url or "about:blank",
            actions=frame.screen_actions,
            output_path=output,
            config=config,
            duration=frame.duration,
        )

    elif vtype == VisualType.TERMINAL_RECORDING:
        from vidpipe.providers.terminal import record_terminal

        output = visuals_dir / f"{frame.segment_id}.mp4"
        if output.exists():
            return output
        return record_terminal(
            commands=frame.terminal_commands,
            output_path=output,
            config=config,
        )

    elif vtype == VisualType.VSCODE_RECORDING:
        from vidpipe.providers.vscode import record_vscode

        output = visuals_dir / f"{frame.segment_id}.mp4"
        if output.exists():
            return output
        return record_vscode(
            actions=frame.vscode_actions,
            output_path=output,
            config=config,
            duration=frame.duration,
        )

    elif vtype == VisualType.CODE_SNIPPET:
        from vidpipe.providers.images import render_code_snippet

        output = visuals_dir / f"{frame.segment_id}.png"
        if output.exists():
            return output
        return render_code_snippet(
            code=frame.code or "# No code provided",
            language=frame.code_language,
            output_path=output,
            config=config,
        )

    elif vtype == VisualType.TEXT_OVERLAY:
        from vidpipe.providers.images import render_text_overlay

        output = visuals_dir / f"{frame.segment_id}.png"
        if output.exists():
            return output
        return render_text_overlay(
            text=frame.overlay_text or frame.narration_text,
            output_path=output,
            config=config,
        )

    elif vtype == VisualType.GENERATED_IMAGE:
        from vidpipe.providers.images import generate_placeholder_image

        output = visuals_dir / f"{frame.segment_id}.png"
        if output.exists():
            return output
        return generate_placeholder_image(
            prompt=frame.image_prompt or frame.visual_prompt,
            output_path=output,
            config=config,
        )

    elif vtype == VisualType.STATIC_IMAGE:
        output = visuals_dir / f"{frame.segment_id}.png"
        if output.exists():
            return output
        if frame.media_path and Path(frame.media_path).exists():
            shutil.copy2(frame.media_path, output)
            return output
        else:
            # Fallback to placeholder
            from vidpipe.providers.images import generate_placeholder_image
            return generate_placeholder_image(
                prompt=f"Static image: {frame.visual_prompt}",
                output_path=output,
                config=config,
            )

    elif vtype == VisualType.PRERECORDED_VIDEO:
        output = visuals_dir / f"{frame.segment_id}.mp4"
        if output.exists():
            return output
        if frame.media_path and Path(frame.media_path).exists():
            shutil.copy2(frame.media_path, output)
            return output
        else:
            raise FileNotFoundError(
                f"Prerecorded video not found: {frame.media_path} "
                f"(segment {frame.segment_id})"
            )

    raise ValueError(f"Unknown visual type: {vtype}")


async def _run_async(project_dir: Path, config: Config) -> list[Path]:
    """Async implementation of visual asset generation."""
    storyboard_path = project_dir / "03_storyboard.json"
    if not storyboard_path.exists():
        raise FileNotFoundError(f"Storyboard not found: {storyboard_path}")

    storyboard = load_artifact(storyboard_path, Storyboard)
    visuals_dir = project_dir / "visuals"
    visuals_dir.mkdir(parents=True, exist_ok=True)

    console.print(f"[bold]Generating visuals:[/bold] {storyboard.title}")
    console.print(f"  Frames: {len(storyboard.frames)}")

    results: list[Path] = []

    with Progress() as progress:
        task = progress.add_task("Generating visuals...", total=len(storyboard.frames))

        for frame in storyboard.frames:
            try:
                path = await _generate_frame_visual(frame, visuals_dir, config)
                results.append(path)
                console.print(
                    f"  [green]{frame.segment_id}[/green]: {path.name} "
                    f"[{frame.visual_type.value}]"
                )
            except Exception as e:
                console.print(
                    f"  [red]{frame.segment_id}[/red]: FAILED - {e}"
                )
                # Generate a placeholder so assembly doesn't fail
                from vidpipe.providers.images import render_text_overlay
                fallback = visuals_dir / f"{frame.segment_id}.png"
                render_text_overlay(
                    text=f"[{frame.visual_type.value}]\n{frame.visual_prompt[:100]}",
                    output_path=fallback,
                    config=config,
                    font_size=36,
                    bg_color=(80, 20, 20),
                )
                results.append(fallback)

            progress.update(task, advance=1)

    console.print(f"[green]Visuals complete.[/green] {len(results)} assets generated.")
    return results


def run(project_dir: Path, config: Config) -> list[Path]:
    """Generate visual assets for all storyboard frames.

    Args:
        project_dir: Path to the project directory.
        config: Pipeline configuration.

    Returns:
        List of paths to generated visual assets.
    """
    return asyncio.run(_run_async(project_dir, config))
