"""Data models for all pipeline artifacts.

These Pydantic models define the schema for JSON artifacts passed between
pipeline stages. Each model can be serialized to / loaded from JSON files
in the project directory.
"""

from __future__ import annotations

from enum import Enum
from pathlib import Path

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class VisualType(str, Enum):
    """What kind of visual asset a segment requires."""

    BROWSER_RECORDING = "browser_recording"
    TERMINAL_RECORDING = "terminal_recording"
    VSCODE_RECORDING = "vscode_recording"
    GENERATED_IMAGE = "generated_image"
    CODE_SNIPPET = "code_snippet"
    TEXT_OVERLAY = "text_overlay"
    STATIC_IMAGE = "static_image"
    PRERECORDED_VIDEO = "prerecorded_video"


class Transition(str, Enum):
    """Transition between storyboard frames."""

    CUT = "cut"
    CROSSFADE = "crossfade"
    FADE_TO_BLACK = "fade_to_black"


# ---------------------------------------------------------------------------
# Stage 1: Research Notes
# ---------------------------------------------------------------------------


class ResearchNotes(BaseModel):
    """Output of the research stage — structured notes on the topic."""

    topic: str
    summary: str = Field(description="2-3 paragraph overview of the topic")
    key_points: list[str] = Field(description="Bullet points to cover in the video")
    target_audience: str = Field(default="developers", description="Who this video is for")
    suggested_angle: str = Field(description="The hook or unique angle for the video")
    reference_links: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Stage 2: Script
# ---------------------------------------------------------------------------


class ScriptSegment(BaseModel):
    """One segment of the video script — a single narration + visual pair."""

    id: str = Field(description="Unique segment ID, e.g. seg_001")
    narration: str = Field(description="What the narrator says during this segment")
    visual_description: str = Field(description="What should appear on screen")
    visual_type: VisualType

    # Browser recording fields
    screen_url: str | None = Field(default=None, description="URL to navigate to")
    screen_actions: list[str] = Field(
        default_factory=list,
        description="Playwright actions to perform (e.g. 'click button.submit')",
    )

    # Terminal recording fields
    terminal_commands: list[str] = Field(
        default_factory=list,
        description="CLI commands to execute in sequence",
    )

    # VS Code recording fields
    vscode_actions: list[str] = Field(
        default_factory=list,
        description="Actions to perform in VS Code",
    )

    # Code snippet fields
    code: str | None = Field(default=None, description="Code to render as snippet")
    code_language: str = Field(default="python", description="Language for syntax highlighting")

    # Text overlay fields
    overlay_text: str | None = Field(default=None, description="Text for title card / overlay")

    # Static / prerecorded media
    media_path: str | None = Field(default=None, description="Path to existing media file")

    # Image generation
    image_prompt: str | None = Field(default=None, description="Prompt for image generation")


class Script(BaseModel):
    """Complete video script — ordered list of segments."""

    title: str
    description: str = Field(default="", description="Brief description of the video")
    target_duration_seconds: int = Field(
        default=180, description="Target video length in seconds"
    )
    segments: list[ScriptSegment]


# ---------------------------------------------------------------------------
# Stage 3: Storyboard
# ---------------------------------------------------------------------------


class StoryboardFrame(BaseModel):
    """One timed frame in the storyboard — maps to a script segment."""

    segment_id: str
    start_time: float = Field(description="Start time in seconds")
    end_time: float = Field(description="End time in seconds")
    duration: float = Field(description="Duration in seconds")
    narration_text: str
    visual_type: VisualType
    visual_prompt: str = Field(
        description="Refined instructions for visual asset generation"
    )
    transition: Transition = Transition.CUT

    # Carried forward from script segment for convenience
    screen_url: str | None = None
    screen_actions: list[str] = Field(default_factory=list)
    terminal_commands: list[str] = Field(default_factory=list)
    vscode_actions: list[str] = Field(default_factory=list)
    code: str | None = None
    code_language: str = "python"
    overlay_text: str | None = None
    media_path: str | None = None
    image_prompt: str | None = None


class Storyboard(BaseModel):
    """Complete timed storyboard — ready for production pipeline."""

    title: str
    total_duration: float = Field(description="Total video duration in seconds")
    frames: list[StoryboardFrame]


# ---------------------------------------------------------------------------
# Pipeline metadata
# ---------------------------------------------------------------------------


class StageStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class ProjectMetadata(BaseModel):
    """Tracks pipeline state for a project."""

    topic: str
    project_dir: str
    stages: dict[str, StageStatus] = Field(default_factory=dict)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def load_artifact(path: Path, model_class: type[BaseModel]) -> BaseModel:
    """Load a JSON artifact from disk and validate against a Pydantic model."""
    return model_class.model_validate_json(path.read_text())


def save_artifact(path: Path, model: BaseModel) -> None:
    """Save a Pydantic model to disk as formatted JSON."""
    path.write_text(model.model_dump_json(indent=2))
