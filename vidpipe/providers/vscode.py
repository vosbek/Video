"""VS Code window recording via screen capture.

For VS Code recording, we use a combination approach:
1. If the user has a prerecorded video, use it directly (prerecorded_video type)
2. For automated capture, we use xdotool to find the VS Code window and
   ffmpeg to record it

Note: This is best-effort — VS Code automation is harder than browser/terminal.
For the best results, prerecord VS Code segments and reference them as
prerecorded_video in the script.
"""

from __future__ import annotations

import subprocess
import time
from pathlib import Path

from vidpipe.config import Config


def record_vscode(
    actions: list[str],
    output_path: Path,
    config: Config,
    duration: float = 15.0,
) -> Path:
    """Record the VS Code window using ffmpeg screen capture.

    This finds the VS Code window using xdotool and records it with ffmpeg.
    Actions are executed as keyboard/mouse events via xdotool.

    Args:
        actions: List of VS Code actions to perform.
        output_path: Where to save the MP4 video.
        config: Pipeline configuration.
        duration: Recording duration in seconds.

    Returns:
        Path to the recorded MP4 file.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Find VS Code window
    window_id = _find_vscode_window()
    if not window_id:
        raise RuntimeError(
            "Could not find VS Code window. Make sure VS Code is open.\n"
            "Tip: Use visual_type 'prerecorded_video' and record VS Code "
            "segments manually for best results."
        )

    # Get window geometry
    geometry = _get_window_geometry(window_id)

    # Focus the VS Code window
    subprocess.run(["xdotool", "windowactivate", window_id], check=True)
    time.sleep(0.5)

    # Start recording with ffmpeg
    width, height = config.video.resolution
    ffmpeg_proc = subprocess.Popen(
        [
            "ffmpeg",
            "-y",
            "-video_size", f"{geometry['width']}x{geometry['height']}",
            "-framerate", str(config.video.fps),
            "-f", "x11grab",
            "-i", f":0.0+{geometry['x']},{geometry['y']}",
            "-t", str(duration),
            "-vf", f"scale={width}:{height}",
            "-c:v", "libx264",
            "-preset", "fast",
            str(output_path),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Execute actions while recording
    time.sleep(1)  # Let recording start
    for action in actions:
        _execute_vscode_action(action, window_id)
        time.sleep(1)

    ffmpeg_proc.wait()
    return output_path


def _find_vscode_window() -> str | None:
    """Find the VS Code window ID using xdotool."""
    try:
        result = subprocess.run(
            ["xdotool", "search", "--name", "Visual Studio Code"],
            capture_output=True,
            text=True,
        )
        windows = result.stdout.strip().split("\n")
        return windows[0] if windows and windows[0] else None
    except FileNotFoundError:
        raise RuntimeError(
            "xdotool is not installed. Install with: sudo apt install xdotool"
        )


def _get_window_geometry(window_id: str) -> dict:
    """Get window position and size."""
    result = subprocess.run(
        ["xdotool", "getwindowgeometry", "--shell", window_id],
        capture_output=True,
        text=True,
        check=True,
    )
    geo = {}
    for line in result.stdout.strip().split("\n"):
        key, _, value = line.partition("=")
        geo[key.lower()] = int(value)
    return geo


def _execute_vscode_action(action: str, window_id: str) -> None:
    """Execute a VS Code action via keyboard shortcuts.

    Supported actions:
        open_file <path>         - Open a file (Ctrl+O)
        goto_line <number>       - Go to line (Ctrl+G)
        command_palette <cmd>    - Open command palette and type (Ctrl+Shift+P)
        type <text>              - Type text
        key <keyname>            - Press a key (e.g. Return, Tab)
        wait <seconds>           - Wait
    """
    parts = action.strip().split(maxsplit=1)
    if not parts:
        return

    cmd = parts[0].lower()
    arg = parts[1] if len(parts) > 1 else ""

    if cmd == "open_file":
        subprocess.run(["xdotool", "key", "--window", window_id, "ctrl+o"], check=True)
        time.sleep(0.5)
        subprocess.run(["xdotool", "type", "--delay", "30", arg], check=True)
        time.sleep(0.3)
        subprocess.run(["xdotool", "key", "Return"], check=True)

    elif cmd == "goto_line":
        subprocess.run(["xdotool", "key", "--window", window_id, "ctrl+g"], check=True)
        time.sleep(0.3)
        subprocess.run(["xdotool", "type", arg], check=True)
        subprocess.run(["xdotool", "key", "Return"], check=True)

    elif cmd == "command_palette":
        subprocess.run(
            ["xdotool", "key", "--window", window_id, "ctrl+shift+p"],
            check=True,
        )
        time.sleep(0.5)
        subprocess.run(["xdotool", "type", "--delay", "30", arg], check=True)
        time.sleep(0.5)
        subprocess.run(["xdotool", "key", "Return"], check=True)

    elif cmd == "type":
        subprocess.run(["xdotool", "type", "--delay", "50", arg], check=True)

    elif cmd == "key":
        subprocess.run(["xdotool", "key", "--window", window_id, arg], check=True)

    elif cmd == "wait":
        time.sleep(float(arg) if arg else 1.0)
