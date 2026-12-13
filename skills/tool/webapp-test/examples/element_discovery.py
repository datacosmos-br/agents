# Copyright (c) 2026 Datacosmos (modifications). All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Discover controls and capture the current page."""

from pathlib import Path
from tempfile import gettempdir

from playwright.sync_api import sync_playwright

# Example: Discovering buttons and other elements on a page

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    # Navigate to page and wait for it to fully load
    page.goto("http://localhost:5173")
    page.wait_for_load_state("networkidle")

    # Discover all buttons on the page
    buttons = page.locator("button").all()
    for button in buttons:
        text = button.inner_text() if button.is_visible() else "[hidden]"

    # Discover links
    links = page.locator("a[href]").all()
    for link in links[:5]:  # Show first 5
        text = link.inner_text().strip()
        href = link.get_attribute("href")

    # Discover input fields
    inputs = page.locator("input, textarea, select").all()
    for input_elem in inputs:
        name = (
            input_elem.get_attribute("name")
            or input_elem.get_attribute("id")
            or "[unnamed]"
        )
        input_type = input_elem.get_attribute("type") or "text"

    # Take screenshot for visual reference
    page.screenshot(path=Path(gettempdir()) / "page_discovery.png", full_page=True)

    browser.close()
