import argparse
import asyncio
import json
import os
from scraper_agent import PoliticsScraperAgent

HOT_TOPICS = [
    "US-China relations",
    "Russia-Ukraine conflict",
    "global climate change policy",
    "NATO expansion",
    "Iran nuclear deal",
    "Israeli-Palestinian conflict",
    "North Korea missile tests",
    "global economic recession fears",
    "artificial intelligence regulation",
    "cybersecurity threats",
    "European Union energy crisis",
    "South China Sea disputes",
    "global supply chain disruptions",
    "international trade agreements",
    "refugee and migration policies"
]

async def main():
    parser = argparse.ArgumentParser(description="Politics and Geopolitics Scraper Agent")
    parser.add_argument("--total_articles", type=int, default=20, help="Total number of articles to scrape.")
    parser.add_argument("--output", type=str, default="scraped_news_1000.json", help="Output file path (JSON format).")
    
    args = parser.parse_args()
    
    agent = PoliticsScraperAgent()
    all_results = []
    articles_scraped = 0

    print(f"--- Politics Scraper Agent ---")
    print(f"Goal: Scrape {args.total_articles} articles on hot political topics.")
    print(f"------------------------------")

    while articles_scraped < args.total_articles:
        for topic in HOT_TOPICS:
            if articles_scraped >= args.total_articles:
                break

            print(f"\nScraping topic: {topic}")
            # Calculate how many articles to get for this topic
            remaining_articles = args.total_articles - articles_scraped
            # Distribute requests among topics, fetching a small number per topic in each loop
            articles_to_fetch = min(5, remaining_articles)

            results = await agent.run(topic, max_results=articles_to_fetch)
            
            if results:
                all_results.extend(results)
                articles_scraped += len(results)
                print(f"Scraped {len(results)} articles for '{topic}'. Total scraped: {articles_scraped}/{args.total_articles}")

    if all_results:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(all_results, f, indent=4, ensure_ascii=False)
        
        print(f"\nSuccessfully scraped {len(all_results)} items.")
        print(f"Results saved to: {args.output}")
    else:
        print("\nNo news found or scraping failed.")

if __name__ == "__main__":
    asyncio.run(main())
