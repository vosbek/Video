"""Image generation providers: code snippets, text overlays, and placeholder images."""

from __future__ import annotations

import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pygments import highlight
from pygments.formatters import ImageFormatter
from pygments.lexers import get_lexer_by_name

from vidpipe.config import Config


def render_code_snippet(
    code: str,
    language: str,
    output_path: Path,
    config: Config,
) -> Path:
    """Render syntax-highlighted code to a PNG image.

    Args:
        code: Source code to render.
        language: Programming language for syntax highlighting.
        output_path: Where to save the PNG.
        config: Pipeline configuration.

    Returns:
        Path to the generated image.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    width, height = config.video.resolution

    lexer = get_lexer_by_name(language)
    formatter = ImageFormatter(
        font_size=20,
        line_numbers=True,
        image_pad=40,
        style="monokai",
    )

    result = highlight(code, lexer, formatter)
    output_path.write_bytes(result)

    # Resize to match video resolution
    img = Image.open(output_path)
    # Center the code image on a dark background at video resolution
    bg = Image.new("RGB", (width, height), color=(30, 30, 30))
    # Scale code image to fit width with padding
    max_code_width = width - 120
    if img.width > max_code_width:
        scale = max_code_width / img.width
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    # Center vertically and horizontally
    x = (width - img.width) // 2
    y = (height - img.height) // 2
    bg.paste(img, (x, y))
    bg.save(output_path)

    return output_path


def render_text_overlay(
    text: str,
    output_path: Path,
    config: Config,
    font_size: int = 72,
    bg_color: tuple[int, int, int] = (20, 20, 30),
    text_color: tuple[int, int, int] = (255, 255, 255),
) -> Path:
    """Render a text card / title slide.

    Args:
        text: Text to display.
        output_path: Where to save the PNG.
        config: Pipeline configuration.
        font_size: Font size for the text.
        bg_color: Background color (RGB).
        text_color: Text color (RGB).

    Returns:
        Path to the generated image.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    width, height = config.video.resolution

    img = Image.new("RGB", (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)

    # Try to use a nice font, fall back to default
    font = _get_font(font_size)

    # Word wrap the text
    wrapped = textwrap.fill(text, width=35)

    # Center text
    bbox = draw.multiline_textbbox((0, 0), wrapped, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (width - text_width) // 2
    y = (height - text_height) // 2

    draw.multiline_text(
        (x, y),
        wrapped,
        fill=text_color,
        font=font,
        align="center",
    )

    img.save(output_path)
    return output_path


def generate_placeholder_image(
    prompt: str,
    output_path: Path,
    config: Config,
) -> Path:
    """Generate a placeholder image with the prompt text.

    This is a fallback when no image generation API is configured.
    Creates a colored card with the prompt text displayed.

    Args:
        prompt: The image generation prompt (displayed as text).
        output_path: Where to save the PNG.
        config: Pipeline configuration.

    Returns:
        Path to the generated image.
    """
    return render_text_overlay(
        text=f"[Image: {prompt}]",
        output_path=output_path,
        config=config,
        font_size=36,
        bg_color=(40, 50, 70),
        text_color=(200, 200, 220),
    )


def _get_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Try to load a good font, falling back to PIL default."""
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for path in font_paths:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()
