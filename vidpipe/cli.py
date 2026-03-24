"""CLI entry point for the vidpipe production pipeline."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table
from slugify import slugify

from vidpipe.config import load_config
from vidpipe.pipeline import STAGES

app = typer.Typer(
    name="vidpipe",
    help="Automated video production pipeline for technical content.",
    no_args_is_help=True,
)
console = Console()


@app.command()
def new(
    topic: str = typer.Argument(help="Topic name for the new video project"),
    projects_dir: Path = typer.Option(
        "projects", help="Parent directory for projects"
    ),
) -> None:
    """Create a new video project from templates."""
    import json
    from datetime import date

    slug = slugify(topic)
    project_dir = Path(projects_dir) / f"{slug}-{date.today()}"
    project_dir.mkdir(parents=True, exist_ok=True)

    # Write script template
    script_template = {
        "title": topic,
        "description": "",
        "target_duration_seconds": 180,
        "segments": [
            {
                "id": "seg_001",
                "narration": "Welcome! In this video, we'll explore...",
                "visual_description": "Title card with topic name",
                "visual_type": "text_overlay",
                "overlay_text": topic,
            },
            {
                "id": "seg_002",
                "narration": "Let me show you how this works...",
                "visual_description": "Demo of the tool in action",
                "visual_type": "terminal_recording",
                "terminal_commands": ["echo 'Hello World'"],
            },
            {
                "id": "seg_003",
                "narration": "And that's how you can use this in your workflow.",
                "visual_description": "Summary slide with key takeaways",
                "visual_type": "text_overlay",
                "overlay_text": "Key Takeaways",
            },
        ],
    }

    script_path = project_dir / "02_script.json"
    script_path.write_text(json.dumps(script_template, indent=2))

    console.print(f"[green]Project created:[/green] {project_dir}")
    console.print(f"  Script template: {script_path}")
    console.print()
    console.print("[bold]Next steps:[/bold]")
    console.print(f"  1. Edit {script_path} with your content")
    console.print(f"     Or use: /script {project_dir}")
    console.print(f"  2. Run: vidpipe storyboard {project_dir}")
    console.print(f"  3. Run: vidpipe run {project_dir}")


@app.command()
def run(
    project_dir: Path = typer.Argument(help="Path to the project directory"),
    start_from: str = typer.Option(
        "storyboard",
        "--start-from",
        "-s",
        help=f"Stage to start from: {', '.join(STAGES)}",
    ),
    config_path: Path = typer.Option(
        "config.yaml", "--config", "-c", help="Path to config file"
    ),
) -> None:
    """Run the full production pipeline on a project."""
    config = load_config(config_path)

    from vidpipe.pipeline import run_pipeline

    run_pipeline(project_dir, config, start_from=start_from)


@app.command()
def storyboard(
    project_dir: Path = typer.Argument(help="Path to the project directory"),
) -> None:
    """Generate a timed storyboard from a script."""
    from vidpipe.stages.storyboard import run as run_storyboard

    run_storyboard(project_dir)


@app.command()
def narrate(
    project_dir: Path = typer.Argument(help="Path to the project directory"),
    config_path: Path = typer.Option(
        "config.yaml", "--config", "-c", help="Path to config file"
    ),
) -> None:
    """Generate TTS narration audio from a storyboard."""
    config = load_config(config_path)

    from vidpipe.stages.narration import run as run_narration

    run_narration(project_dir, config)


@app.command()
def visuals(
    project_dir: Path = typer.Argument(help="Path to the project directory"),
    config_path: Path = typer.Option(
        "config.yaml", "--config", "-c", help="Path to config file"
    ),
) -> None:
    """Generate visual assets from a storyboard."""
    config = load_config(config_path)

    from vidpipe.stages.visuals import run as run_visuals

    run_visuals(project_dir, config)


@app.command()
def assemble(
    project_dir: Path = typer.Argument(help="Path to the project directory"),
    config_path: Path = typer.Option(
        "config.yaml", "--config", "-c", help="Path to config file"
    ),
) -> None:
    """Assemble final video from narration + visuals."""
    config = load_config(config_path)

    from vidpipe.stages.assembly import run as run_assembly

    run_assembly(project_dir, config)


@app.command(name="list")
def list_projects(
    projects_dir: Path = typer.Option(
        "projects", help="Parent directory for projects"
    ),
) -> None:
    """List all video projects."""
    projects_path = Path(projects_dir)
    if not projects_path.exists():
        console.print("[yellow]No projects directory found.[/yellow]")
        return

    table = Table(title="Video Projects")
    table.add_column("Project", style="bold")
    table.add_column("Script", justify="center")
    table.add_column("Storyboard", justify="center")
    table.add_column("Narration", justify="center")
    table.add_column("Visuals", justify="center")
    table.add_column("Final", justify="center")

    for project in sorted(projects_path.iterdir()):
        if not project.is_dir() or project.name.startswith("."):
            continue

        table.add_row(
            project.name,
            _check(project / "02_script.json"),
            _check(project / "03_storyboard.json"),
            _check_dir(project / "narration"),
            _check_dir(project / "visuals"),
            _check(project / "final.mp4"),
        )

    console.print(table)


def _check(path: Path) -> str:
    return "[green]yes[/green]" if path.exists() else "[dim]no[/dim]"


def _check_dir(path: Path) -> str:
    if path.exists() and any(path.iterdir()):
        count = len(list(path.iterdir()))
        return f"[green]{count}[/green]"
    return "[dim]no[/dim]"


if __name__ == "__main__":
    app()
