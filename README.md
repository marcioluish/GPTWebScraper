# GPTWebScraper

This project scrapes relevant pages (About, Careers, etc.) from a given web page URL using GPT to generate a short brochure for prospective customers, investors, and recruits.

## Features

- **Web scraping**: Fetches landing page and extracts links using BeautifulSoup
- **LLM link selection**: Uses GPT-5-nano to pick brochure-relevant links (about, company, careers) and resolve relative URLs
- **Brochure generation**: Uses GPT-4.1-mini to produce a markdown brochure from scraped content
- **Streaming output**: Brochure text streams in the Gradio UI as it is generated
- **PDF download**: Once generated, the brochure can be downloaded as a PDF file

## Architecture

```
┌─────────────────────────────────────────┐
│           Docker Compose                │
│  ┌───────────────────────────────────┐  │
│  │     Python App (port 7860)        │  │
│  │  ───────────────────────────────  │  │
│  │  • Gradio UI                      │  │
│  │  • scraper.py (fetch links/page)  │  │
│  │  • brochure.py (LLM link + gen)   │  │
│  │  • OpenAI API (gpt-5-nano, 4.1)   │  │
│  └───────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

## Prerequisites

- Docker and Docker Compose
- OpenAI API key with access to:
  - **gpt-5-nano** (link selection, JSON output)
  - **gpt-4.1-mini** (brochure generation)

## Quick Start

### 1. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and set your OpenAI API key:

```env
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 2. Build and run

```bash
docker-compose up --build
```

### 3. Open the app

In your browser go to:

```
http://localhost:7860
```

## Usage

1. Enter the **company name** (e.g. "Hugging Face").
2. Enter the **company URL** (e.g. `https://huggingface.co`).
3. Click **Generate Brochure** (button disables while processing).
4. The brochure appears in markdown and streams in as it is generated.
5. Once complete, a **Download Brochure (PDF)** link appears.

## Project structure

```
GPTWebScraper/
├── .env.example       # Environment template (OPENAI_API_KEY)
├── .gitignore         # Ignores .env
├── README.md
├── docker-compose.yml # Single app service
└── app/
    ├── Dockerfile
    ├── requirements.txt
    ├── app.py         # Gradio UI entry point
    ├── scraper.py     # fetch_website_links, fetch_website_contents
    └── brochure.py    # stream_brochure (public API), internal link selection + prompt building
```

## Running without Docker

From the `app/` directory:

```bash
pip install -r requirements.txt
# Set OPENAI_API_KEY in .env or environment
python app.py
```

Then open http://localhost:7860.
