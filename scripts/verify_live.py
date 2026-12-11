#!/usr/bin/env python3
"""Check the portfolio currently published on GitHub Pages or the local edit."""
from __future__ import annotations

import argparse
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

LIVE = "https://businessmansince2005.github.io/manikanta-jonnalagadda-portfolio/"
PROJECTS = {
    "CEWSIS PRO 2.0": "https://businessmansince2005.github.io/CEWSIS-PRO-2.0/",
    "SentinelScore": "https://businessmansince2005.github.io/sentinelscore/",
    "CiteVault": "https://businessmansince2005.github.io/citevault/",
    "AegisGate": "https://businessmansince2005.github.io/aegisgate/",
    "OrderFlow-Atlas": "https://businessmansince2005.github.io/orderflow-atlas/",
}

async def main(local: bool) -> int:
    errors = []
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 390, "height": 844})
        page.on("pageerror", lambda error: errors.append(str(error)))
        url = Path(__file__).resolve().parents[1].joinpath("index.html").as_uri() if local else LIVE
        response = await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(350)
        links = await page.locator("a[href]").evaluate_all("nodes => nodes.map(node => node.href)")
        headings = await page.locator(".project h3").all_text_contents()
        checks = {"page loaded": response is not None and response.status < 400,
                  "mobile has no horizontal overflow": not await page.evaluate(
                      "document.documentElement.scrollWidth > document.documentElement.clientWidth"),
                  "no script errors": not errors,
                  "all five featured consoles listed": all(name in headings for name in PROJECTS),
                  "correct CEWSIS deployment linked": PROJECTS["CEWSIS PRO 2.0"] in links}
        async def check_page(name: str, project_url: str):
            try:
                result = await page.request.get(project_url, timeout=15000)
                return name, result.status == 200 and "text/html" in result.headers.get("content-type", "")
            except Exception:
                return name, False
        for name, works in await asyncio.gather(*(check_page(name, project_url) for name, project_url in PROJECTS.items())):
            checks[f"{name} deployment returns HTML 200"] = works
        for name, passed in checks.items():
            print(f"{'PASS' if passed else 'FAIL'} {name}")
        await browser.close()
        return 0 if all(checks.values()) else 1

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--local", action="store_true")
    args = parser.parse_args()
    raise SystemExit(asyncio.run(main(args.local)))
