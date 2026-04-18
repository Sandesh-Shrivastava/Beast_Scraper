from typing import List, Dict, Any
from bs4 import BeautifulSoup
from ..engine import ScraperEngine
import logging

logger = logging.getLogger(__name__)

class CorporateParser:
    """
    Advanced Parser for OpenCorporates.
    Demonstrates complex CSS selector logic and result extraction.
    """
    
    BASE_URL = "https://opencorporates.com"

    def __init__(self, engine: ScraperEngine):
        self.engine = engine

    async def search_company(self, company_name: str) -> List[Dict[str, Any]]:
        """Search for a company and return a list of matching results."""
        page = await self.engine.get_page()
        search_url = f"{self.BASE_URL}/companies?q={company_name.replace(' ', '+')}"
        
        try:
            await self.engine.navigate_and_wait(page, search_url, selector=".search-results")
            html = await page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            results = []
            result_items = soup.select(".search-results .company")
            
            for item in result_items:
                name_el = item.select_one(".company_name a")
                if not name_el: continue
                
                results.append({
                    "name": name_el.get_text(strip=True),
                    "link": self.BASE_URL + name_el['href'],
                    "status": item.select_one(".status").get_text(strip=True) if item.select_one(".status") else "N/A",
                    "id": item.select_one(".company_number").get_text(strip=True) if item.select_one(".company_number") else "N/A",
                    "jurisdiction": item.select_one(".jurisdiction").get_text(strip=True) if item.select_one(".jurisdiction") else "N/A"
                })
            
            logger.info(f"Found {len(results)} corporate results for '{company_name}'")
            return results
            
        except Exception as e:
            logger.error(f"Corporate search failed: {str(e)}")
            return []
        finally:
            await page.close()

    async def get_details(self, company_url: str) -> Dict[str, Any]:
        """Deep dive into a specific company page to extract filings, directors, etc."""
        page = await self.engine.get_page()
        try:
            await self.engine.navigate_and_wait(page, company_url, selector="#attributes")
            html = await page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # This is where we demonstrate 'Deep DOM' parsing
            details = {
                "directors": [d.get_text(strip=True) for d in soup.select(".officer_link")],
                "addresses": [a.get_text(strip=True) for a in soup.select(".address")],
                "filings": [f.get_text(strip=True) for f in soup.select(".filing_type")]
            }
            return details
        finally:
            await page.close()
