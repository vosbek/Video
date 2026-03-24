# Video Pipeline Project

This is an automated video creation pipeline for short-form technical content. It creates videos about AI tooling, developer workflows, agents, skills, prompts, hooks, and meta-frameworks.

## Architecture

Two layers:
1. **Claude Code skills & agents** (`.claude/`) — handle research, script writing, storyboard creation
2. **Python CLI `vidpipe`** (`vidpipe/`) — handles automated production (TTS narration, screen recording, video assembly)

## Key Files

- `vidpipe/models.py` — Pydantic models defining all artifact schemas (ResearchNotes, Script, Storyboard)
- `vidpipe/config.py` + `config.yaml` — pipeline configuration
- `vidpipe/cli.py` — CLI entry point (`vidpipe run`, `vidpipe new`, etc.)
- `vidpipe/pipeline.py` — stage orchestrator
- `vidpipe/stages/` — production stages (narration, visuals, assembly)
- `vidpipe/providers/` — TTS, screen recording, image generation implementations

## Project Directory Structure

Each video project lives under `projects/<slug>/` and contains:
- `01_research.json` — ResearchNotes
- `02_script.json` — Script with segments
- `03_storyboard.json` — Timed storyboard frames
- `narration/` — Audio files per segment
- `visuals/` — Visual assets per segment
- `final.mp4` — Assembled video

## JSON Schema Reference

When creating script or storyboard JSON files, follow the Pydantic models in `vidpipe/models.py`. Key types:

**VisualType** options: `browser_recording`, `terminal_recording`, `vscode_recording`, `generated_image`, `code_snippet`, `text_overlay`, `static_image`, `prerecorded_video`

**Transition** options: `cut`, `crossfade`, `fade_to_black`

## Running

```bash
vidpipe new "Topic Name"           # Create project from template
vidpipe run projects/topic-name/   # Run full production pipeline
vidpipe narrate projects/topic/    # Just TTS narration
vidpipe visuals projects/topic/    # Just visual assets
vidpipe assemble projects/topic/   # Just final assembly
```

## Dependencies

System: `ffmpeg`, `vhs` (charmbracelet/vhs for terminal recording)
Python: see `requirements.txt`
