import requests
from bs4 import BeautifulSoup
import re

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}


def fetch_transcript_text(ticker: str) -> dict:
    """Attempt to automatically locate a transcript. Currently unreliable for free sources,
    so this returns a clear failure message directing the user to Manual Upload."""
    return {
        "success": False,
        "error": f"Automatic fetching for {ticker} is not yet reliable from free public sources. "
                  f"Please use Manual Upload mode: copy the transcript text from fool.com, "
                  f"seekingalpha.com, or the company's investor relations page and paste it in."
    }


def process_uploaded_transcript(transcript_text: str, company_name: str, quarter: str, year: int) -> dict:
    """Process a manually provided transcript with an explicit, clean company name."""
    clean_text = transcript_text.strip() if transcript_text else ""
    clean_name = company_name.strip() if company_name else ""

    if len(clean_text) < 100:
        return {"success": False, "error": "Transcript text is too short. Paste the full transcript."}

    if not clean_name:
        return {"success": False, "error": "Company name is required."}

    ticker_guess = "".join(ch for ch in clean_name.upper() if ch.isalnum())[:10]
    if not ticker_guess:
        ticker_guess = "UNKNOWN"

    return {
        "success": True,
        "ticker": ticker_guess,
        "company_name": clean_name,
        "period": f"{quarter} {year}",
        "source": "Manual Upload",
        "transcript": clean_text
    }


if __name__ == "__main__":
    result = process_uploaded_transcript(
        "This is a test transcript with enough characters to pass the minimum length check for testing purposes.",
        "Microsoft",
        "Q2",
        2026
    )
    print(result)