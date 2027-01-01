"""Regression checks for clearing stale results after the username changes.
Run: python3 e2e/username-change.py (E2E_BASE_URL defaults to http://localhost:8080).
"""
import asyncio
import os
from playwright.async_api import async_playwright, expect


async def check(browser, width, height):
    context = await browser.new_context(viewport={"width": width, "height": height})
    page = await context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    try:
        await page.goto(
            os.environ.get("E2E_BASE_URL", "http://localhost:8080") + "/?u=john",
            wait_until="domcontentloaded",
        )
        username = page.get_by_role("textbox", name="Your Gmail username", exact=True)
        results = page.get_by_role("list", name="Generated addresses", exact=True)
        copy_all = page.get_by_role("button", name="Copy all", exact=True)

        await expect(page.locator("#username-enter-hint")).to_have_text(
            "Press Enter to generate variations"
        )
        await expect(username).to_have_attribute("aria-describedby", "username-enter-hint")
        print(f"check ok ({width}px): username field exposes the Enter keyboard hint")

        await expect(page.get_by_role("heading", name="8 variations", exact=True)).to_be_visible()
        await expect(username).to_have_value("john")
        await results.get_by_role("listitem").first.click()
        await expect(page.get_by_role("button", name="Copy (1)", exact=True)).to_be_enabled()
        await expect(copy_all).to_be_enabled()
        print(f"check ok ({width}px): initial generated results and copy controls are active")

        await username.fill("alice")
        await expect(page.get_by_role("heading", name="8 variations", exact=True)).to_have_count(0)
        await expect(results).to_have_count(0)
        await expect(copy_all).to_have_count(0)
        await expect(page.get_by_role("button", name="Copy (1)", exact=True)).to_have_count(0)
        await expect(page.get_by_role("button", name="Copy", exact=True)).to_have_count(0)
        await expect(
            page.get_by_text("Try it - here is what one would generate:", exact=True)
        ).to_be_visible()
        print(f"check ok ({width}px): changing username clears stale results and copying")

        await username.fill("a")
        await username.press("Enter")
        await expect(
            page.get_by_text("At least 2 characters (without dots).", exact=True)
        ).to_be_visible()
        await expect(results).to_have_count(0)
        await expect(copy_all).to_have_count(0)
        print(f"check ok ({width}px): Enter applies validation without restoring stale results")

        await username.fill("alice")
        await username.press("Enter")
        await expect(page.get_by_role("heading", name="16 variations", exact=True)).to_be_visible()
        await expect(results.get_by_role("listitem")).to_have_count(16)
        await expect(
            page.get_by_role("listitem", name="Select alice@gmail.com", exact=True)
        ).to_be_visible()
        await expect(
            page.get_by_role("listitem", name="Select john@gmail.com", exact=True)
        ).to_have_count(0)
        await expect(copy_all).to_be_enabled()
        await expect(results.get_by_role("button", name="Copy", exact=True).first).to_be_enabled()
        assert await page.evaluate(
            "document.documentElement.scrollWidth <= document.documentElement.clientWidth"
        )
        assert not errors, errors
        print(f"check ok ({width}px): Enter regenerates only new results and active copy controls")
    except Exception:
        print("FAILED at", page.url)
        print(await page.locator("body").aria_snapshot())
        await page.screenshot(path=f"/tmp/browser/username-change/failure-{width}.png")
        raise
    finally:
        await context.close()


async def main():
    expect.set_options(timeout=15_000)
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)
        for width, height in [(1280, 1800), (390, 844)]:
            await check(browser, width, height)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
