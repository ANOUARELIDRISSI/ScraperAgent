import asyncio
import os
import requests
import fitz  # PyMuPDF
from typing import List, Dict, Optional
from duckduckgo_search import DDGS
from trafilatura import extract, fetch_url

class PoliticsScraperAgent:
    def __init__(self):
        self.ddgs = DDGS()
        
    async def search_news(self, query: str, max_results: int = 5) -> List[Dict[str, str]]:
        """Search for news articles using DuckDuckGo."""
        results = []
        try:
            # Add politics/geopolitics keywords if not present
            if "politics" not in query.lower() and "geopolitics" not in query.lower():
                query += " politics geopolitics"
            
            print(f"Searching for: {query}")
            with DDGS() as ddgs:
                search_results = list(ddgs.news(query, max_results=max_results))
            
            print(f"Found {len(search_results)} search results.")
            for r in search_results:
                results.append({
                    "title": r.get("title"),
                    "url": r.get("url"),
                    "source": r.get("source"),
                    "date": r.get("date"),
                    "snippet": r.get("body")
                })
        except Exception as e:
            print(f"Error searching news: {e}")
        return results

    async def scrape_article(self, url: str) -> Optional[Dict[str, str]]:
        """Scrape article content using trafilatura or crawl4ai."""
        try:
            # Try trafilatura first for clean text extraction
            downloaded = fetch_url(url)
            if downloaded:
                result = extract(downloaded, include_links=True, include_images=False, output_format="json")
                if result:
                    import json
                    data = json.loads(result)
                    return {
                        "content": data.get("text"),
                        "title": data.get("title"),
                        "author": data.get("author"),
                        "date": data.get("date"),
                        "type": "article"
                    }
            
            # Fallback to requests + BeautifulSoup if trafilatura fails
            response = requests.get(url, timeout=15, headers={'User-Agent': 'Mozilla/5.0'})
            if response.status_code == 200:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(response.content, 'html.parser')
                # Simple extraction: title and all paragraphs
                title = soup.title.string if soup.title else url.split("/")[-1]
                paragraphs = [p.get_text() for p in soup.find_all('p')]
                content = "\n".join(paragraphs)
                if content:
                    return {
                        "content": content,
                        "title": title,
                        "type": "article"
                    }
        except Exception as e:
            print(f"Error scraping article {url}: {e}")
        return None

    def scrape_pdf(self, url: str) -> Optional[Dict[str, str]]:
        """Download and extract text from a PDF."""
        try:
            response = requests.get(url, timeout=15)
            if response.status_code == 200:
                # Save temporarily or read from memory
                pdf_content = response.content
                doc = fitz.open(stream=pdf_content, filetype="pdf")
                text = ""
                for page in doc:
                    text += page.get_text()
                
                return {
                    "content": text,
                    "title": url.split("/")[-1],
                    "type": "pdf",
                    "url": url
                }
        except Exception as e:
            print(f"Error scraping PDF {url}: {e}")
        return None

    async def run(self, topic: str, max_results: int = 3):
        """Main agent loop to search and scrape."""
        print(f"Searching for news on: {topic}...")
        news_items = await self.search_news(topic, max_results=max_results)
        
        scraped_data = []
        for item in news_items:
            try:
                await asyncio.sleep(1)  # 1-second delay
                url = item["url"]
                print(f"Scraping: {url}")
                
                if url.endswith(".pdf"):
                    content = self.scrape_pdf(url)
                else:
                    content = await self.scrape_article(url)
                
                if content:
                    content.update({"metadata": item})
                    scraped_data.append(content)
            except Exception as e:
                print(f"Error processing {item.get('url', 'N/A')}: {e}")
        
        return scraped_data

if __name__ == "__main__":
    agent = PoliticsScraperAgent()
    # Test run
    # asyncio.run(agent.run("Ukraine conflict"))
