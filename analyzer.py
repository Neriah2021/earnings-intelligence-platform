import anthropic
import json
import os
from dotenv import load_dotenv

load_dotenv('config.env')
client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))


def _parse_json_response(raw_text: str) -> dict:
    """Reliably parse Claude's JSON response, handling markdown code fences."""
    text = raw_text.strip()
    if text.startswith("```"):
        parts = text.split("```")
        if len(parts) >= 2:
            text = parts[1]
            if text.startswith("json"):
                text = text[4:]
    text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        return {"error": "Could not parse response into structured data"}


def extract_financial_signals(transcript: str, company: str, period: str) -> dict:
    """Stage 1: Extract hard financial signals from transcript."""
    prompt = f"""You are a senior equity analyst. Analyse this earnings call transcript for {company} ({period}) and extract financial signals.

Return ONLY valid JSON with exactly these fields. Do not wrap it in markdown code blocks. Do not add any text before or after the JSON. Start your response with {{ and end with }}.

{{
    "revenue_mentioned": "specific revenue figures mentioned with context",
    "margin_commentary": "gross margin, operating margin, net margin commentary",
    "guidance_numbers": "specific forward guidance numbers mentioned",
    "yoy_growth": "year over year growth figures mentioned",
    "key_metrics": "other key financial metrics like EPS, FCF, ARR, etc"
}}

TRANSCRIPT:
{transcript[:8000]}"""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )
    return _parse_json_response(message.content[0].text)


def analyse_management_tone(transcript: str, company: str, period: str) -> dict:
    """Stage 2: Analyse management tone and language."""
    prompt = f"""You are a behavioural finance analyst specialising in earnings call sentiment. Analyse the management tone in this {company} earnings call ({period}).

Return ONLY valid JSON with exactly these fields. Do not wrap it in markdown code blocks. Do not add any text before or after the JSON. Start your response with {{ and end with }}.

{{
    "overall_tone": "Bullish / Cautiously Optimistic / Neutral / Cautious / Bearish",
    "confidence_score": a number from 1 to 10 where 10 is most confident,
    "risk_language": "specific risk words or phrases used by management",
    "positive_signals": "strongest positive language or claims made",
    "negative_signals": "concerns, hedges, or negative language used",
    "tone_vs_prior": "assessment of whether tone seems stronger or weaker than typical"
}}

TRANSCRIPT:
{transcript[:8000]}"""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )
    return _parse_json_response(message.content[0].text)


def extract_guidance(transcript: str, company: str, period: str) -> dict:
    """Stage 3: Extract and classify forward guidance."""
    prompt = f"""You are a research analyst covering {company}. Extract all forward guidance from this earnings call ({period}).

Return ONLY valid JSON with exactly these fields. Do not wrap it in markdown code blocks. Do not add any text before or after the JSON. Start your response with {{ and end with }}.

{{
    "committed_targets": "specific targets management committed to with numbers",
    "hedged_language": "guidance given with qualifiers like 'we expect', 'approximately', 'subject to'",
    "risk_factors": "risks management explicitly flagged that could affect guidance",
    "analyst_questions": "key themes from analyst Q&A that reveal investor concerns"
}}

TRANSCRIPT:
{transcript[:8000]}"""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )
    return _parse_json_response(message.content[0].text)


def generate_analyst_brief(company: str, period: str, signals: dict, tone: dict, guidance: dict) -> str:
    """Stage 4: Generate a professional analyst brief from all three analyses."""
    prompt = f"""You are a senior equity analyst writing a post-earnings brief for a portfolio manager.

Company: {company}
Period: {period}

Financial Signals: {json.dumps(signals)}
Tone Analysis: {json.dumps(tone)}
Guidance: {json.dumps(guidance)}

Write a professional 4-paragraph analyst brief:
Paragraph 1: Financial performance summary with specific numbers
Paragraph 2: Management tone and confidence assessment
Paragraph 3: Forward guidance and key targets
Paragraph 4: Key risks and overall investment signal

Write in plain text only. Do not use dollar sign formatting that could be confused with markdown. Write amounts like "81.3 billion dollars" instead of using the dollar symbol directly before numbers. No bullet points. No headers. Just four clean paragraphs that a portfolio manager would read in 90 seconds."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text


def run_full_analysis(transcript: str, company: str, period: str) -> dict:
    """Run all four stages of analysis."""
    print(f"Stage 1: Extracting financial signals for {company}...")
    signals = extract_financial_signals(transcript, company, period)

    print("Stage 2: Analysing management tone...")
    tone = analyse_management_tone(transcript, company, period)

    print("Stage 3: Extracting forward guidance...")
    guidance = extract_guidance(transcript, company, period)

    print("Stage 4: Generating analyst brief...")
    brief = generate_analyst_brief(company, period, signals, tone, guidance)

    return {
        "financial_signals": signals,
        "tone_analysis": tone,
        "guidance": guidance,
        "analyst_brief": brief
    }