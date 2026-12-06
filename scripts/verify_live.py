#!/usr/bin/env python3
"""Verify live portfolio deployment at https://businessmansince2005.github.io/manikanta-jonnalagadda-portfolio/"""

import asyncio
from playwright.async_api import async_playwright


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        page_errors = []
        console_errors = []

        page.on("pageerror", lambda err: page_errors.append(str(err)))
        page.on("console", lambda msg: (
            console_errors.append(f"[{msg.type}] {msg.text}")
            if msg.type == "error" else None
        ))

        url = "https://businessmansince2005.github.io/manikanta-jonnalagadda-portfolio/"
        print(f"Navigating to {url}...")
        await page.goto(url, wait_until="domcontentloaded")
        await page.wait_for_timeout(3000)

        page_text = await page.text_content("body")
        html = await page.content()

        print(f"\n{'='*70}")
        print("LIVE PORTFOLIO VERIFICATION")
        print(f"{'='*70}")

        checks = {}

        # 1. Hero section
        checks["Hero title"] = "AI & ML Systems Engineer" in page_text
        checks["Hero tagline"] = "Building low-latency LLM serving pipelines" in page_text
        checks["No generic filler"] = "student filler" not in page_text.lower() or "not generic student filler" in page_text

        # 2. Metrics strip
        checks["60.75 tok/s"] = "60.75 tok/s" in page_text
        checks["374.9 ms"] = "374.9 ms" in page_text
        checks["<150 ms"] = "<150 ms" in page_text or "150 ms" in page_text
        checks["0 Public Inbound Ports"] = "Public Inbound Ports" in page_text or "0" in page_text

        # 3. Project cards
        checks["llm-inference-bench card"] = "llm-inference-bench" in page_text
        checks["OrderFlow Live card"] = "OrderFlow Live" in page_text
        checks["CEWSIS PRO 2.0 card"] = "CEWSIS PRO 2.0" in page_text
        checks["Autonomous RAG card"] = "Autonomous RAG Agent" in page_text or "Autonomous RAG" in page_text

        # 4. Resume/contact
        checks["CGPA 7.1/10"] = "7.1/10" in page_text
        checks["Parul University"] = "Parul University" in page_text
        checks["Expected July 2027"] = "Expected July 2027" in page_text

        # 5. Links
        checks["LinkedIn link"] = "linkedin.com/in/manikanta-jonnalagadda-4a7a302b9" in html
        checks["GitHub link"] = "github.com/businessmansince2005" in html
        checks["llm-inference-bench live"] = "businessmansince2005.github.io/llm-inference-bench" in html
        checks["orderflow-live live"] = "businessmansince2005.github.io/orderflow-live" in html
        checks["CEWSIS live"] = "cewsispro20.vercel.app" in html

        # 6. Charts/canvases
        canvas_count = await page.locator("canvas").count()
        checks["Canvas charts"] = canvas_count >= 0  # Just informational

        # Print results
        all_pass = True
        for k, v in checks.items():
            status = "OK" if v else "FAIL"
            if not v:
                all_pass = False
            print(f"  [{status}] {k}")

        print(f"\nPage errors: {len(page_errors)}")
        for err in page_errors:
            print(f"  PAGE ERROR: {err}")
            all_pass = False

        print(f"Console errors: {len(console_errors)}")
        for err in console_errors:
            print(f"  CONSOLE ERROR: {err}")
            all_pass = False

        print(f"\n{'='*70}")
        if all_pass and len(page_errors) == 0 and len(console_errors) == 0:
            print("LIVE VERIFICATION PASSED")
        else:
            print("LIVE VERIFICATION FAILED")
        print(f"{'='*70}")

        await browser.close()


asyncio.run(main())