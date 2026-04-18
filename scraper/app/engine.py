import asyncio
import logging
from typing import Optional, Dict, Any
from playwright.async_api import async_playwright, Browser, Page, BrowserContext

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ScraperEngine:
    """
    The 'Beast' Core Engine for high-performance, resilient web scraping.
    Handles browser lifecycle, anti-detection context, and sophisticated navigation.
    """
    
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.pw = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None

    async def start(self):
        """Initialize the browser and context with stealth settings."""
        self.pw = await async_playwright().start()
        self.browser = await self.pw.chromium.launch(
            headless=self.headless,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-setuid-sandbox",
            ]
        )
        
        # Sophisticated context to mimic a real high-end user
        self.context = await self.browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            viewport={"width": 1920, "height": 1080},
            device_scale_factor=2,
        )
        logger.info("Scraper engine initialized with stealth context.")

    async def stop(self):
        """Gracefully shut down the engine."""
        if self.browser:
            await self.browser.close()
        if self.pw:
            await self.pw.stop()
        logger.info("Scraper engine shutdown complete.")

    async def navigate_and_wait(self, page: Page, url: str, selector: str = None, timeout: int = 30000):
        """Resilient navigation with specific element waiting."""
        try:
            logger.info(f"Navigating to {url}...")
            await page.goto(url, wait_until="networkidle", timeout=timeout)
            if selector:
                await page.wait_for_selector(selector, timeout=timeout)
            logger.info(f"Navigation to {url} successful.")
        except Exception as e:
            logger.error(f"Navigation failed for {url}: {str(e)}")
            raise

    async def get_page(self) -> Page:
        """Create a new page in the current context."""
        if not self.context:
            await self.start()
        return await self.context.new_page()

# Example usage for demonstration if run directly
if __name__ == "__main__":
    async def test():
        engine = ScraperEngine(headless=True)
        try:
            await engine.start()
            page = await engine.get_page()
            await engine.navigate_and_wait(page, "https://example.com")
            content = await page.title()
            print(f"Page Title: {content}")
        finally:
            await engine.stop()
    
    asyncio.run(test())
