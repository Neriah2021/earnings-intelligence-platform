# Earnings Intelligence Platform

An AI-powered platform that analyses earnings calls and investor reports for any company and generates structured, analyst-grade intelligence. Built to work for both US-listed companies and Nigerian-listed companies, and designed to be re-run every quarter with minimal effort.

**Live app:** https://earnings-intelligence-platform-t7dkieacvzf4xtx7nggzu5.streamlit.app/

---

## What it does

Given a company's earnings call transcript or investor report, the platform runs it through a four-stage AI analysis pipeline and returns:

- A structured extraction of financial signals (revenue, margins, guidance figures, year-over-year growth, key metrics)
- A tone and sentiment analysis of management's language (overall tone, confidence score, risk language, positive and negative signals, tone versus prior quarters)
- A classification of forward guidance into committed targets versus hedged language, plus key analyst questions
- A clean, four-paragraph analyst brief written in the style of a sell-side or buy-side research note

Every analysis is saved to a local database, building a permanent history that can be compared across companies and across quarters over time.

---

## Why a multi-stage pipeline

Rather than asking an AI model to summarise an earnings call in a single prompt, this platform splits the task into four specialised stages, each with its own carefully scoped prompt and structured JSON output:

1. Financial signal extraction focuses purely on numbers and figures, instructed to avoid interpretation
2. Tone analysis focuses purely on language patterns, hedging, and sentiment, instructed to ignore the numbers
3. Guidance extraction focuses purely on forward-looking statements and separates committed targets from hedged language
4. The final brief synthesises the outputs of the first three stages into a single coherent narrative

This separation produces more accurate and more useful output than a single combined prompt, because each stage has a narrow, well-defined job rather than trying to do everything at once. It also makes the system auditable: each stage's output can be inspected independently to verify the final brief is grounded in what the earlier stages actually found.

---

## Supporting any company, not just US-listed ones

Most earnings analysis tools are built exclusively around US data sources like SEC filings or US-only transcript providers. This platform was deliberately built with two ingestion modes:

- **Manual upload mode** accepts any transcript or investor report, pasted as text or uploaded as a file, regardless of source or country. This has been tested successfully against real transcripts from Microsoft and Apple, as well as real investor updates from Zenith Bank and Guaranty Trust Holding Company (GTCO), two of Nigeria's largest listed banks.
- **Automatic fetch mode** is scoped for US-listed companies and is currently a work in progress (see Roadmap below).

The output quality is consistent across both US technology earnings calls and Nigerian bank investor updates, despite the very different financial vocabulary, currency, and disclosure style between the two.

---

## Features

- Four-stage AI analysis pipeline with structured JSON output at each stage
- Persistent analysis history stored in a local database, queryable across companies and quarters
- Company comparison view with a confidence-score bar chart across multiple companies
- Clean handling of currency symbols and special characters to avoid markdown rendering issues
- Works equally well for any company in the world, provided a transcript or report is available

---

## Tech stack

Python, Streamlit, SQLite, Claude API (Anthropic), Plotly, BeautifulSoup, Pandas

---

## How to run locally

1. Clone the repository
2. Install dependencies: pip install -r requirements.txt
3. Add your Anthropic API key to a config.env file: ANTHROPIC_API_KEY=your-key-here
4. Run: streamlit run app.py

---

## Roadmap

- Automatic transcript fetching for US-listed companies by parsing public transcript provider listing pages directly, rather than relying on search engine scraping, which is unreliable
- PDF export of the analyst brief formatted for direct circulation
- Quarter-over-quarter trend visualisation for a single company across multiple earnings calls
- Support for 10-K and annual report ingestion as a complementary financial-signal-only mode

---

## Project context

Built to demonstrate that AI-assisted financial analysis tooling does not need to be limited to companies with the richest public data infrastructure. The same multi-stage analysis architecture that processes a Microsoft earnings call produces equally rigorous output for a Nigerian bank's quarterly investor update, reflecting the reality that finance data engineering as a discipline is global, not confined to any single market.
