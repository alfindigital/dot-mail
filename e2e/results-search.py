"""Focused results-search regression checks using the sandbox's Python Playwright runtime.
Run: python3 e2e/results-search.py (E2E_BASE_URL defaults to http://localhost:8080).
"""
import asyncio
import os
from playwright.async_api import async_playwright, expect


async def check(browser, width, height):
    context = await browser.new_context(viewport={"width": width, "height": height}, permissions=["clipboard-read", "clipboard-write"])
    page = await context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    try:
        await page.goto(os.environ.get("E2E_BASE_URL", "http://localhost:8080") + "/?u=abcdef", wait_until="domcontentloaded")
        search = page.get_by_role("searchbox", name="Search generated addresses", exact=True)
        rows = page.get_by_role("list", name="Generated addresses", exact=True).get_by_role("listitem")
        status = page.get_by_role("status").filter(has_text="addresses match")
        await expect(search).to_be_visible()
        await expect(status).to_have_text("32 of 32 addresses match")
        await expect(rows).to_have_count(20)

        await expect(page.get_by_role("button", name="Copy matches", exact=False)).to_have_count(0)

        await expect(page.get_by_text("Esc to clear", exact=True)).to_have_count(0)
        await search.fill("A.B")
        await expect(status).to_have_text("16 of 32 addresses match")
        await expect(page.get_by_text("Esc to clear", exact=True)).to_be_visible()
        await expect(search).to_have_attribute("aria-describedby", "results-match-count results-search-hint")
        await search.press("Escape")
        await expect(search).to_have_value("")
        await expect(search).to_be_focused()
        await expect(status).to_have_text("32 of 32 addresses match")
        await expect(rows).to_have_count(20)
        await expect(page.get_by_role("button", name="Load more (12)", exact=True)).to_be_visible()
        await expect(page.get_by_text("Esc to clear", exact=True)).to_have_count(0)
        await expect(page.get_by_role("button", name="Copy matches", exact=False)).to_have_count(0)
        await search.press("Escape")
        await expect(search).to_be_focused()
        await expect(search).to_have_value("")
        await search.fill("no-matches")
        await expect(status).to_have_text("0 of 32 addresses match")
        await search.press("Escape")
        await expect(search).to_have_value("")
        await expect(search).to_be_focused()
        await expect(status).to_have_text("32 of 32 addresses match")
        await expect(rows).to_have_count(20)
        print(f"check ok ({width}px): Escape clears matching/empty results, retains focus, and hides its active-only hint")

        # A result on the last unrendered page must still be searchable; dots are literal.
        await search.fill("A.B.C.D.E.F@GMAIL.COM")
        await expect(status).to_have_text("1 of 32 addresses match")
        await expect(rows).to_have_count(1)
        await expect(rows).to_have_attribute("aria-label", "Select a.b.c.d.e.f@gmail.com")
        await page.get_by_role("button", name="Copy matches (1)", exact=True).click()
        assert await page.evaluate("navigator.clipboard.readText()") == "a.b.c.d.e.f@gmail.com"
        await rows.get_by_role("button", name="Copy", exact=True).click()
        assert await page.evaluate("navigator.clipboard.readText()") == "a.b.c.d.e.f@gmail.com"
        await rows.click()
        await page.get_by_role("button", name="Copy (1)", exact=True).click()
        assert await page.evaluate("navigator.clipboard.readText()") == "a.b.c.d.e.f@gmail.com"
        # Copy all retains its existing meaning even while the view is filtered.
        await page.get_by_role("button", name="Copy all", exact=True).click()
        assert len((await page.evaluate("navigator.clipboard.readText()")).splitlines()) == 32
        await page.get_by_role("button", name="Copy Gmail filter", exact=True).click()
        assert await page.evaluate("navigator.clipboard.readText()") == "to:(a.b.c.d.e.f@gmail.com)"
        await rows.click()
        print(f"check ok ({width}px): case-insensitive full address, literal dots, all-result search, and copy actions")

        await search.fill(".")
        await expect(status).to_have_text("32 of 32 addresses match")
        await expect(rows).to_have_count(20)
        await page.get_by_role("button", name="Load more (12)", exact=True).click()
        await expect(rows).to_have_count(32)
        await expect(page.get_by_role("button", name="Load more (12)", exact=True)).to_have_count(0)
        await search.fill("A.B")
        await expect(status).to_have_text("16 of 32 addresses match")
        await expect(rows).to_have_count(16)
        await search.fill("@GMAIL.COM")
        await expect(status).to_have_text("32 of 32 addresses match")
        await expect(rows).to_have_count(20)
        print(f"check ok ({width}px): filtered pagination and page reset on search change")

        await search.fill("not-an-address")
        await expect(status).to_have_text("0 of 32 addresses match")
        await expect(page.get_by_text("No addresses match your search. Try a different search or clear it.", exact=True)).to_be_visible()
        await expect(rows).to_have_count(0)
        await expect(page.get_by_role("button", name="Copy matches (0)", exact=True)).to_be_disabled()
        await page.get_by_role("button", name="Clear search", exact=True).focus()
        await page.keyboard.press("Enter")
        await expect(search).to_have_value("")
        await expect(page.get_by_role("button", name="Copy matches", exact=False)).to_have_count(0)
        await expect(search).to_be_focused()
        await expect(rows).to_have_count(20)
        print(f"check ok ({width}px): empty state, keyboard clear, and focus restoration")

        await search.fill("no-match")
        await page.get_by_role("button", name="Generate", exact=True).click()
        await expect(search).to_have_value("")
        await expect(status).to_have_text("32 of 32 addresses match")
        await page.get_by_role("textbox", name="Your Gmail username", exact=True).fill("john")
        await expect(search).to_have_count(0)
        await page.get_by_role("button", name="Generate", exact=True).click()
        await expect(status).to_have_text("8 of 8 addresses match")
        await search.fill("no-match")
        await page.get_by_role("button", name="Generate", exact=True).click()
        await expect(search).to_have_value("")
        await expect(status).to_have_text("8 of 8 addresses match")
        await expect(rows).to_have_count(8)
        await page.get_by_role("textbox", name="Your Gmail username", exact=True).fill("abcdefg")
        await page.get_by_role("button", name="Generate", exact=True).click()
        await expect(status).to_have_text("64 of 64 addresses match")
        await search.fill("A.B")
        await expect(status).to_have_text("32 of 64 addresses match")
        await expect(rows).to_have_count(20)
        await page.get_by_role("button", name="Copy matches (32)", exact=True).click()
        copied_matches = await page.evaluate("navigator.clipboard.readText()")
        expected_matches = []
        for mask in range(64):
            variant = "a"
            for gap, char in enumerate("bcdefg"):
                variant += ("." if mask & (1 << gap) else "") + char
            if "a.b" in variant:
                expected_matches.append(variant + "@gmail.com")
        assert copied_matches == "\n".join(expected_matches)
        await page.get_by_role("button", name="Copy all", exact=True).click()
        assert len((await page.evaluate("navigator.clipboard.readText()")).splitlines()) == 64
        print(f"check ok ({width}px): Copy matches includes all 32 matches across pages; Copy all includes 64")
        await page.get_by_role("button", name="Load more (12)", exact=True).click()
        await expect(rows).to_have_count(32)
        await search.fill("A.B.C")
        await expect(status).to_have_text("16 of 64 addresses match")
        await expect(rows).to_have_count(16)
        assert await page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
        assert not errors, errors
        if width == 390:
            await page.screenshot(path="/tmp/browser/results-search/mobile.png")
        print(f"check ok ({width}px): same/new username regeneration, no overflow or page errors")
    except Exception:
        print("FAILED at", page.url)
        print(await page.locator("body").aria_snapshot())
        await page.screenshot(path="/tmp/browser/results-search/failure.png")
        raise
    finally:
        await context.close()


async def main():
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)
        for width, height in [(1280, 1800), (390, 844)]:
            await check(browser, width, height)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
