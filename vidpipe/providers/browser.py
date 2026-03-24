"""Browser recording provider using Playwright."""

from __future__ import annotations

from pathlib import Path

from vidpipe.config import Config


async def record_browser(
    url: str,
    actions: list[str],
    output_path: Path,
    config: Config,
    duration: float = 10.0,
) -> Path:
    """Record a browser session using Playwright.

    Args:
        url: URL to navigate to.
        actions: List of Playwright action descriptions to execute.
        output_path: Where to save the recorded video.
        config: Pipeline configuration.
        duration: Maximum recording duration in seconds.

    Returns:
        Path to the recorded video file.
    """
    from playwright.async_api import async_playwright

    output_path.parent.mkdir(parents=True, exist_ok=True)
    viewport_w, viewport_h = config.browser_recording.viewport

    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        context = await browser.new_context(
            viewport={"width": viewport_w, "height": viewport_h},
            record_video_dir=str(output_path.parent),
            record_video_size={"width": viewport_w, "height": viewport_h},
        )
        page = await context.new_page()

        # Navigate to URL
        await page.goto(url, wait_until="networkidle")

        # Execute actions
        for action in actions:
            await _execute_action(page, action)

        # Wait a moment to capture the final state
        await page.wait_for_timeout(int(min(duration, 2.0) * 1000))

        # Close to flush the video
        video_path = await page.video.path()
        await context.close()
        await browser.close()

    # Rename the auto-generated video file to our desired path
    if video_path and Path(video_path).exists():
        Path(video_path).rename(output_path)

    return output_path


async def _execute_action(page, action: str) -> None:
    """Parse and execute a simple action description.

    Supported action formats:
        click <selector>
        type <selector> <text>
        wait <milliseconds>
        scroll <pixels>
        screenshot
    """
    parts = action.strip().split(maxsplit=2)
    if not parts:
        return

    cmd = parts[0].lower()

    if cmd == "click" and len(parts) >= 2:
        await page.click(parts[1])
        await page.wait_for_timeout(500)

    elif cmd == "type" and len(parts) >= 3:
        await page.fill(parts[1], parts[2])
        await page.wait_for_timeout(300)

    elif cmd == "wait" and len(parts) >= 2:
        await page.wait_for_timeout(int(parts[1]))

    elif cmd == "scroll" and len(parts) >= 2:
        await page.evaluate(f"window.scrollBy(0, {int(parts[1])})")
        await page.wait_for_timeout(500)

    elif cmd == "press" and len(parts) >= 2:
        await page.keyboard.press(parts[1])
        await page.wait_for_timeout(300)

    elif cmd == "hover" and len(parts) >= 2:
        await page.hover(parts[1])
        await page.wait_for_timeout(300)
