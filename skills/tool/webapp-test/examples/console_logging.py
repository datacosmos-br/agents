# Copyright (c) 2026 Datacosmos (modifications). All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Collect console messages during browser automation."""

import pathlib

from playwright.sync_api import ConsoleMessage, sync_playwright

# Example: Capturing console logs during browser automation

url = "http://localhost:5173"  # Replace with your URL

console_logs: list[str] = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})

    # Set up console log capture
    def handle_console_message(msg: ConsoleMessage) -> None:
        """Collect a browser message with its severity."""
        console_logs.append(f"[{msg.type}] {msg.text}")

    page.on("console", handle_console_message)

    # Navigate to page
    page.goto(url)
    page.wait_for_load_state("networkidle")

    # Interact with the page (triggers console logs)
    page.click("text=Dashboard")
    page.wait_for_timeout(1000)

    browser.close()

# Save console logs to file
pathlib.Path("/mnt/user-data/outputs/console.log").write_text(
    "\n".join(console_logs), encoding="utf-8"
)
