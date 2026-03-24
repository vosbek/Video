"""Terminal recording provider using VHS (charmbracelet/vhs)."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from vidpipe.config import Config


def record_terminal(
    commands: list[str],
    output_path: Path,
    config: Config,
    typing_speed: str = "50ms",
) -> Path:
    """Record a terminal session using VHS.

    VHS uses `.tape` files that describe a terminal session. This function
    generates a tape file from the given commands and runs VHS to produce
    an MP4.

    Args:
        commands: List of CLI commands to execute.
        output_path: Where to save the MP4 video.
        config: Pipeline configuration.
        typing_speed: Simulated typing speed (e.g. "50ms", "100ms").

    Returns:
        Path to the recorded MP4 file.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tc = config.terminal_recording

    # Build the .tape file content
    tape_lines = [
        f'Output "{output_path}"',
        f"Set Width {tc.width}",
        f"Set Height {tc.height}",
        f"Set FontSize {tc.font_size}",
        f'Set Theme "{tc.theme}"',
        f"Set TypingSpeed {typing_speed}",
        "",
    ]

    for cmd in commands:
        tape_lines.append(f'Type "{_escape_tape_string(cmd)}"')
        tape_lines.append("Enter")
        tape_lines.append("Sleep 2s")
        tape_lines.append("")

    # Final pause to show output
    tape_lines.append("Sleep 3s")

    tape_content = "\n".join(tape_lines)

    # Write tape file and run VHS
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".tape", delete=False
    ) as f:
        f.write(tape_content)
        tape_path = f.name

    try:
        subprocess.run(
            ["vhs", tape_path],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        raise RuntimeError(
            "VHS is not installed. Install it from https://github.com/charmbracelet/vhs\n"
            "  brew install charmbracelet/tap/vhs  # macOS\n"
            "  go install github.com/charmbracelet/vhs@latest  # Go"
        )
    finally:
        Path(tape_path).unlink(missing_ok=True)

    return output_path


def _escape_tape_string(s: str) -> str:
    """Escape special characters for VHS tape file strings."""
    return s.replace("\\", "\\\\").replace('"', '\\"')
