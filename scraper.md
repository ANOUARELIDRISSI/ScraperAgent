# Politics and Geopolitics Scraper Agent

This project contains a Python-based scraper agent designed to search for and extract content from news articles and PDF documents on political and geopolitical topics.

## How It Works

The agent is built with a modular architecture that combines several powerful open-source libraries to create an efficient and robust scraping pipeline.

### 1. News Search

The agent uses the `duckduckgo-search` library to perform news searches. When a topic is provided, the agent constructs a query and fetches a list of relevant news articles. To ensure the results are focused on politics, it automatically appends keywords like "politics" and "geopolitics" to the search query.

### 2. Content Scraping

Once a list of URLs is obtained, the agent determines the content type (article or PDF) and uses the appropriate extraction method:

- **Articles**: For standard web articles, the agent first uses `trafilatura`, a highly effective library for extracting the main text content, title, author, and date from a webpage. It strips away ads, navigation menus, and other boilerplate. If `trafilatura` fails, it falls back to a combination of `requests` and `BeautifulSoup` for basic HTML parsing.

- **PDFs**: If a URL points to a PDF file, the agent uses `PyMuPDF` (fitz) to download the document and extract its text content page by page.

## Deep Dive: The Scraping Process

To understand how the agent really scrapes, it's helpful to look at the different strategies it uses for different types of content.

### 1. The Search Engine: `duckduckgo-search`
The agent doesn't start with a list of URLs; it finds them. When you provide a topic, the agent uses the `duckduckgo-search` library, specifically the `DDGS().news()` method. This is powerful because:
- **Real-time News**: It fetches the latest news results, not just general web pages.
- **Geopolitical Bias**: The agent automatically appends `politics` and `geopolitics` to your search query. This forces the search engine to prioritize results from news sources like the BBC, Reuters, Al Jazeera, or specialized political blogs.

### 2. The Primary Extractor: `trafilatura`
For standard news articles, the biggest challenge is "noise"—ads, navigation menus, and related article links. The agent uses `trafilatura` as its primary tool because it's a state-of-the-art library for:
- **Boilerplate Removal**: It uses sophisticated algorithms to identify the main text of an article and discard everything else.
- **Metadata Extraction**: It can often extract the author, publication date, and a clean title directly from the HTML structure.
- **Efficiency**: It's incredibly fast and doesn't require a full browser to run.

### 3. The Fallback: `BeautifulSoup4`
Sometimes, `trafilatura` might fail to find the content or return an empty result. In these cases, the agent switches to a more traditional scraping method using `BeautifulSoup`.
- **Raw HTML Parsing**: It downloads the entire HTML page using `requests` with a custom `User-Agent` to mimic a real web browser.
- **Paragraph Extraction**: It searches for all `<p>` tags and joins their text content. This is a "brute force" method that ensures we get *some* content even if the page structure is unusual.

### 4. The PDF Specialist: `PyMuPDF` (fitz)
A lot of high-quality geopolitical data (like whitepapers or government reports) is published as PDFs. Standard web scrapers can't read these. The agent handles them by:
- **Byte-Stream Processing**: It downloads the PDF as a stream of bytes.
- **Text Layer Extraction**: `PyMuPDF` (imported as `fitz`) opens the PDF and iterates through every page, extracting the text layer. This allows the agent to treat a 50-page report just like a news article.

### 5. Resilient Execution Loop
The agent's `run()` method is designed to be a "set and forget" process:
- **Asynchronous Flow**: It uses `asyncio` to manage multiple search and scrape tasks without blocking.
- **Anti-Blocking**: A `1s` sleep between each URL ensures that we don't trigger anti-scraping protections on the target websites.
- **Error Isolation**: Each article is processed in its own `try...except` block. If one website is down or a PDF is corrupted, the agent simply logs the error and moves on to the next item, ensuring the final JSON is as complete as possible.

## Architecture

The Politics and Geopolitics Scraper Agent is designed with a robust and modular architecture that ensures clean data extraction and resilient operation.

### Data Flow Diagram

1.  **Input**: User specifies a topic via CLI (e.g., `main.py "NATO Expansion"`).
2.  **Query Augmentation**: `PoliticsScraperAgent` appends geopolitical keywords to the query.
3.  **News Search**: `search_news()` queries DuckDuckGo News for the latest articles.
4.  **Filtering & Processing**: The `run()` loop iterates through search results.
5.  **Scraping Strategy**:
    -   If URL is a **PDF**: Uses `scrape_pdf()` (via `PyMuPDF`).
    -   If URL is an **Article**: Uses `scrape_article()` (via `trafilatura` or `BeautifulSoup`).
6.  **Resilience**: Implements a 1-second delay and per-item error handling.
7.  **Output**: Aggregated data is saved to `scraped_news.json`.

### Core Components

- **`PoliticsScraperAgent`**: The central orchestrator that manages the scraping lifecycle.
- **`search_news()`**: Asynchronous method for fetching news metadata from the web.
- **`scrape_article()`**: Extracts clean text, titles, and metadata from standard web pages.
- **`scrape_pdf()`**: Specialized method for extracting text content from PDF documents.

### Workflow & Resilience

The agent is built for efficiency and reliability:
-   **Rate Limiting**: Includes a `1s` sleep between requests to avoid being blocked.
-   **Graceful Failure**: Each scraping attempt is isolated in a `try...except` block, ensuring one bad link doesn't stop the entire process.
-   **Fallback Mechanisms**: If the primary extraction tool (`trafilatura`) fails, the agent automatically falls back to a custom `BeautifulSoup` parser.

### 4. Command-Line Interface (CLI)

The `main.py` script provides a simple CLI for running the agent. You can specify a topic, the maximum number of results to fetch, and the output file.

```bash
python main.py "Your Topic" --max_results 5
```

### 5. Output

The scraped data, including the extracted content and metadata (source, URL, date), is saved in a JSON file for easy analysis.

## Internships & End of Studies (PFE) Context

This scraper is designed as a **data acquisition module** for advanced Natural Language Processing (NLP) projects. For an end-of-studies internship (PFE), this tool serves as the "Ingestion Layer" of a larger data pipeline.

### Integration with GraphRAG

One of the primary future use cases for this agent is to act as a **Data Provider for GraphRAG** (Graph Retrieval-Augmented Generation). 

- **Unstructured to Structured**: The scraper takes raw, unstructured HTML/PDF data and converts it into a clean JSON format.
- **Entity Extraction**: The output can be fed into an LLM (like GPT-4 or Claude) to extract entities (Countries, Politicians, Organizations) and relationships (Conflicts, Treaties, Agreements).
- **Knowledge Graph Construction**: These entities and relationships form the nodes and edges of a Knowledge Graph.
- **Enhanced Context**: Unlike standard RAG which uses vector similarity, GraphRAG can traverse the relationships found in this scraped data to answer complex geopolitical questions (e.g., "How does the energy crisis in the EU affect NATO expansion?").

## Future Improvements for Internships

If you are presenting this for your internship, consider these expansion areas:

1.  **Database Integration**: Replace the JSON output with a vector database (like Milvus or Pinecone) or a graph database (like Neo4j).
2.  **LLM Summarization**: Add a module that summarizes the scraped content using an LLM before saving it.
3.  **Proxy Rotation**: For large-scale scraping (1000+ articles), implement proxy rotation to avoid more aggressive rate-limiting.
4.  **Semantic Filtering**: Use a small cross-encoder model to score the relevance of the scraped content against the search topic.

## Dependencies

The project relies on the following key libraries:

- `duckduckgo-search`: For searching news.
- `trafilatura`: For high-quality article text extraction.
- `PyMuPDF`: For extracting text from PDFs.
- `requests`: For making HTTP requests.
- `BeautifulSoup4`: As a fallback for HTML parsing.

All dependencies are listed in the `requirements.txt` file.
