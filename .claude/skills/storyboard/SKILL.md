---
name: storyboard
description: Generate a timed storyboard from a video script. Assigns timing, transitions, and refined visual prompts to each segment.
argument-hint: <project-path>
user-invocable: true
allowed-tools: Read, Write, Bash
---

Generate a timed storyboard for the project at: **$ARGUMENTS**

## Instructions

1. Read `02_script.json` from the project directory
2. Read the Storyboard and StoryboardFrame schemas from `vidpipe/models.py`
3. For each script segment:
   - Estimate duration based on narration word count (~150 words/minute = 2.5 words/second)
   - Assign start_time and end_time sequentially
   - Refine the visual_prompt with specific instructions for asset generation
   - Choose an appropriate transition (cut, crossfade, fade_to_black)
4. Save to `03_storyboard.json` in the project directory

Alternatively, you can run the automated timing tool:
```bash
cd /home/user/Video && python -m vidpipe.cli storyboard $ARGUMENTS
```

## Timing Rules

- Narration duration: word_count / 2.5 (150 words per minute)
- Add 0.5s padding between segments for transitions
- Minimum segment duration: 3 seconds
- Title cards (text_overlay): at least 3 seconds
- Code snippets: at least 5 seconds (readers need time)

## Schema Reference

Read `vidpipe/models.py` for Storyboard and StoryboardFrame schemas.
