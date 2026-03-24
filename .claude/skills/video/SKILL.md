---
name: video
description: Full video creation pipeline. Researches topic, writes script, creates storyboard, then runs automated production to produce a final MP4.
argument-hint: <topic> [--duration <seconds>]
user-invocable: true
allowed-tools: Read, Write, Bash, Glob, Grep
---

Create a complete video about: **$ARGUMENTS**

## Full Pipeline

This runs the entire video creation pipeline end-to-end:

### Step 1: Research
Research the topic and create `01_research.json`:
- Create project directory: `projects/<topic-slug>/`
- Explore the topic thoroughly
- Produce structured research notes

### Step 2: Script
Generate `02_script.json` from research:
- Read `01_research.json`
- Write segmented script with narration + visual descriptions
- Follow the Script schema in `vidpipe/models.py`

### Step 3: Storyboard
Generate `03_storyboard.json` from script:
- Read `02_script.json`
- Assign timing (~150 wpm), transitions, refined visual prompts
- Follow the Storyboard schema in `vidpipe/models.py`

### Step 4: Production Pipeline
Run the automated production stages:
```bash
cd /home/user/Video && python -m vidpipe.cli run projects/<topic-slug>/
```

This handles:
- TTS narration generation (Fish Speech or edge-tts)
- Visual asset creation (screen recordings, images, text cards)
- Final video assembly with MoviePy

## Important

- After each step, pause and let the user review the artifact before proceeding
- If the user wants changes, edit the JSON and re-run from that point
- The production pipeline (Step 4) requires `vidpipe` to be installed: `pip install -e .`
