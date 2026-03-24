---
name: script
description: Generate a video script from research notes. Creates segmented narration with visual descriptions for each scene.
argument-hint: <project-path>
user-invocable: true
allowed-tools: Read, Write, Glob
agent: scriptwriter
---

Generate a video script for the project at: **$ARGUMENTS**

## Instructions

1. Read `01_research.json` from the project directory
2. Read the Script and ScriptSegment schemas from `vidpipe/models.py`
3. Write a compelling script with segments that include:
   - Conversational narration text (will be read by TTS)
   - Visual descriptions and type for each segment
   - Specific commands, URLs, or actions for recording segments
4. Save to `02_script.json` in the project directory

## Guidelines

- Aim for ~150 words per minute of target duration
- Start with an attention-grabbing hook (first 5 seconds)
- Alternate visual types for variety
- Each segment: 10-30 seconds of content
- Write for spoken delivery, not reading
- Include specific terminal commands, URLs, and VS Code actions where applicable
- End with a clear takeaway

## Schema Reference

Read `vidpipe/models.py` for Script and ScriptSegment schemas.
