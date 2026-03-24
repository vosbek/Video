"""Pipeline orchestrator: runs production stages in sequence with resume support."""

from __future__ import annotations

from pathlib import Path

from rich.console import Console

from vidpipe.config import Config

console = Console()

# Ordered list of automated production stages
STAGES = ["storyboard", "narration", "visuals", "assembly"]


def run_pipeline(
    project_dir: Path,
    config: Config,
    start_from: str = "storyboard",
) -> Path:
    """Run the automated production pipeline.

    Args:
        project_dir: Path to the project directory.
        config: Pipeline configuration.
        start_from: Stage to start from (for resuming).

    Returns:
        Path to the final video file.
    """
    project_dir = Path(project_dir).resolve()

    if not project_dir.exists():
        raise FileNotFoundError(f"Project directory not found: {project_dir}")

    # Validate start_from
    if start_from not in STAGES:
        raise ValueError(
            f"Unknown stage: {start_from}. Valid stages: {', '.join(STAGES)}"
        )

    # Check prerequisites
    if start_from == "storyboard" and not (project_dir / "02_script.json").exists():
        raise FileNotFoundError(
            f"Script not found: {project_dir / '02_script.json'}\n"
            "Create a script first using: /script <project-path>"
        )
    elif start_from in ("narration", "visuals", "assembly"):
        if not (project_dir / "03_storyboard.json").exists():
            raise FileNotFoundError(
                f"Storyboard not found: {project_dir / '03_storyboard.json'}\n"
                "Create a storyboard first using: vidpipe storyboard <project-path>"
            )

    console.print(f"\n[bold blue]{'=' * 60}[/bold blue]")
    console.print(f"[bold]Video Pipeline[/bold] — {project_dir.name}")
    console.print(f"[bold blue]{'=' * 60}[/bold blue]\n")

    # Determine which stages to run
    start_index = STAGES.index(start_from)
    stages_to_run = STAGES[start_index:]

    console.print(f"Stages: {' → '.join(stages_to_run)}\n")

    for stage_name in stages_to_run:
        console.print(f"\n[bold cyan]--- Stage: {stage_name} ---[/bold cyan]")

        if stage_name == "storyboard":
            from vidpipe.stages.storyboard import run as run_storyboard
            run_storyboard(project_dir)

        elif stage_name == "narration":
            from vidpipe.stages.narration import run as run_narration
            run_narration(project_dir, config)

        elif stage_name == "visuals":
            from vidpipe.stages.visuals import run as run_visuals
            run_visuals(project_dir, config)

        elif stage_name == "assembly":
            from vidpipe.stages.assembly import run as run_assembly
            run_assembly(project_dir, config)

        console.print(f"[green]Stage {stage_name} complete.[/green]")

    output = project_dir / "final.mp4"
    console.print(f"\n[bold green]Pipeline complete![/bold green]")
    console.print(f"Output: {output}")

    return output
