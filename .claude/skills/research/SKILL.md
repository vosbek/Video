---
name: research
description: Research a technical topic for video creation. Produces structured research notes with key points, audience, and angle.
argument-hint: <topic> [--project <project-name>]
user-invocable: true
allowed-tools: Read, Write, Bash, Glob, Grep
agent: researcher
---

Research the following topic for a short-form technical video: **$ARGUMENTS**

## Instructions

1. If a project name is specified (after `--project`), use that. Otherwise, create a slug from the topic.
2. Create the project directory if it doesn't exist: `projects/<slug>/`
3. Research the topic thoroughly, focusing on:
   - What it is and why it matters to developers
   - Specific features or workflows that can be demonstrated on screen
   - The best angle for a compelling 1-3 minute video
   - Which parts work best as terminal demos, browser demos, or VS Code demos
4. Write the output to `projects/<slug>/01_research.json` following the ResearchNotes schema in `vidpipe/models.py`

## Schema Reference

Read `vidpipe/models.py` for the exact ResearchNotes schema. Key fields:
- `topic`, `summary`, `key_points`, `target_audience`, `suggested_angle`, `reference_links`
