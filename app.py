import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime
from database import init_db
from fetcher import fetch_transcript_text, process_uploaded_transcript
from analyzer import run_full_analysis

st.set_page_config(
    page_title="Earnings Intelligence Platform",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()
DB_NAME = "earnings.db"


def safe_text(value):
    text = str(value) if value is not None else ""
    return text.replace("$", "\\$")


def save_analysis(ticker: str, company_name: str, period: str, source: str, transcript: str, analysis: dict):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        "INSERT INTO companies (ticker, company_name, exchange) VALUES (?, ?, ?) "
        "ON CONFLICT(ticker) DO UPDATE SET company_name = excluded.company_name",
        (ticker, company_name, source)
    )
    c.execute("SELECT id FROM companies WHERE ticker = ?", (ticker,))
    company_id = c.fetchone()[0]

    c.execute(
        "INSERT INTO transcripts (company_id, quarter, year, transcript_text, source) VALUES (?, ?, ?, ?, ?)",
        (company_id, period, datetime.now().year, transcript[:5000], source)
    )
    transcript_id = c.lastrowid

    signals = analysis.get('financial_signals', {})
    c.execute(
        "INSERT INTO financial_signals (transcript_id, revenue_mentioned, margin_commentary, guidance_numbers, yoy_growth, key_metrics) VALUES (?, ?, ?, ?, ?, ?)",
        (transcript_id, str(signals.get('revenue_mentioned', '')), str(signals.get('margin_commentary', '')),
         str(signals.get('guidance_numbers', '')), str(signals.get('yoy_growth', '')), str(signals.get('key_metrics', '')))
    )

    tone = analysis.get('tone_analysis', {})
    score_raw = tone.get('confidence_score', 0)
    score = int(score_raw) if str(score_raw).isdigit() else 0
    c.execute(
        "INSERT INTO tone_analysis (transcript_id, overall_tone, confidence_score, risk_language, positive_signals, negative_signals, tone_vs_prior) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (transcript_id, str(tone.get('overall_tone', '')), score, str(tone.get('risk_language', '')),
         str(tone.get('positive_signals', '')), str(tone.get('negative_signals', '')), str(tone.get('tone_vs_prior', '')))
    )

    guidance = analysis.get('guidance', {})
    c.execute(
        "INSERT INTO guidance (transcript_id, committed_targets, hedged_language, risk_factors, analyst_questions) VALUES (?, ?, ?, ?, ?)",
        (transcript_id, str(guidance.get('committed_targets', '')), str(guidance.get('hedged_language', '')),
         str(guidance.get('risk_factors', '')), str(guidance.get('analyst_questions', '')))
    )

    conn.commit()
    conn.close()


def load_history():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql("""
        SELECT c.ticker, c.company_name, t.quarter AS period, t.source, t.created_at,
               ta.overall_tone, ta.confidence_score, f.revenue_mentioned
        FROM transcripts t
        JOIN companies c ON t.company_id = c.id
        LEFT JOIN tone_analysis ta ON ta.transcript_id = t.id
        LEFT JOIN financial_signals f ON f.transcript_id = t.id
        ORDER BY t.created_at DESC
    """, conn)
    conn.close()
    return df


st.sidebar.title("Earnings Intelligence")
st.sidebar.markdown("Powered by Claude AI")
st.sidebar.divider()

page = st.sidebar.radio("Navigate", ["New Analysis", "Analysis History", "Company Comparison"])

if page == "New Analysis":
    st.title("Earnings Call Intelligence Platform")
    st.markdown("Analyse earnings calls for any company, US-listed or otherwise.")
    st.divider()

    mode = st.radio("Select mode", ["Automatic Fetch (US Listed)", "Manual Upload (Any Company)"], horizontal=True)
    st.divider()

    if mode == "Automatic Fetch (US Listed)":
        ticker_input = st.text_input("Stock ticker", placeholder="e.g. MSFT, AAPL, GOOGL").upper().strip()

        if st.button("Fetch and Analyse", type="primary"):
            if not ticker_input:
                st.error("Please enter a ticker symbol.")
            else:
                with st.spinner(f"Searching for {ticker_input} earnings call transcript..."):
                    result = fetch_transcript_text(ticker_input)

                if not result.get('success'):
                    st.error(result.get('error'))
                else:
                    with st.spinner("Running 4-stage AI analysis..."):
                        analysis = run_full_analysis(result['transcript'], result['company_name'], result['period'])
                    save_analysis(result['ticker'], result['company_name'], result['period'], result['source'], result['transcript'], analysis)
                    st.session_state['latest_analysis'] = {
                        'company': result['company_name'], 'period': result['period'], 'analysis': analysis
                    }

    else:
        col1, col2, col3 = st.columns(3)
        with col1:
            company_name_input = st.text_input("Company name", placeholder="e.g. Microsoft, Zenith Bank, GTBank")
        with col2:
            quarter_input = st.selectbox("Quarter", ["Q1", "Q2", "Q3", "Q4"])
        with col3:
            year_input = st.selectbox("Year", [2026, 2025, 2024, 2023])

        transcript_input = st.text_area(
            "Paste earnings call transcript or investor report here",
            height=220,
            placeholder="Paste the full transcript text here."
        )

        uploaded_file = st.file_uploader("Or upload a TXT file", type=["txt"])
        if uploaded_file:
            transcript_input = uploaded_file.read().decode("utf-8")
            st.success(f"Loaded {len(transcript_input)} characters from file")

        if st.button("Analyse", type="primary"):
            result = process_uploaded_transcript(transcript_input, company_name_input, quarter_input, year_input)

            if not result.get('success'):
                st.error(result.get('error'))
            else:
                with st.spinner("Running 4-stage AI analysis..."):
                    analysis = run_full_analysis(result['transcript'], result['company_name'], result['period'])
                save_analysis(result['ticker'], result['company_name'], result['period'], result['source'], result['transcript'], analysis)
                st.session_state['latest_analysis'] = {
                    'company': result['company_name'], 'period': result['period'], 'analysis': analysis
                }

    if 'latest_analysis' in st.session_state:
        data = st.session_state['latest_analysis']
        analysis = data['analysis']
        company = data['company']
        period = data['period']

        st.divider()
        st.subheader(f"{company} — {period} Earnings Analysis")

        st.markdown("### Analyst Brief")
        st.markdown(safe_text(analysis.get('analyst_brief', '')))

        st.divider()
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Financial Signals")
            signals = analysis.get('financial_signals', {})
            if 'error' in signals:
                st.warning("Could not extract structured financial signals from this transcript.")
            else:
                for key, value in signals.items():
                    if value:
                        st.markdown(f"**{key.replace('_', ' ').title()}:**")
                        st.markdown(safe_text(value))
                        st.markdown("")

        with col2:
            st.markdown("### Management Tone")
            tone = analysis.get('tone_analysis', {})
            if 'error' in tone:
                st.warning("Could not extract structured tone analysis from this transcript.")
            else:
                overall = tone.get('overall_tone', 'N/A')
                score = tone.get('confidence_score', 0)
                st.markdown(f"**Overall Tone:** {overall}")
                st.metric("Confidence Score", f"{score}/10")
                for key, value in tone.items():
                    if key not in ['overall_tone', 'confidence_score'] and value:
                        st.markdown(f"**{key.replace('_', ' ').title()}:**")
                        st.markdown(safe_text(value))
                        st.markdown("")

        st.divider()
        st.markdown("### Forward Guidance")
        guidance = analysis.get('guidance', {})
        if 'error' in guidance:
            st.warning("Could not extract structured guidance from this transcript.")
        else:
            for key, value in guidance.items():
                if value:
                    st.markdown(f"**{key.replace('_', ' ').title()}:**")
                    st.markdown(safe_text(value))
                    st.markdown("")

elif page == "Analysis History":
    st.title("Analysis History")
    st.markdown("All previously analysed earnings calls.")
    st.divider()
    df = load_history()
    if df.empty:
        st.info("No analyses yet. Run your first analysis from the New Analysis page.")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)

elif page == "Company Comparison":
    st.title("Company Comparison")
    st.markdown("Compare tone and signals across companies.")
    st.divider()
    df = load_history()
    if df.empty:
        st.info("Analyse at least two companies first.")
    else:
        companies = df['ticker'].unique().tolist()
        selected = st.multiselect("Select companies to compare", companies, default=companies[:min(2, len(companies))])
        if selected:
            comparison = df[df['ticker'].isin(selected)]
            st.dataframe(
                comparison[['ticker', 'company_name', 'period', 'overall_tone', 'confidence_score', 'revenue_mentioned']],
                use_container_width=True, hide_index=True
            )
            if 'confidence_score' in comparison.columns:
                import plotly.express as px
                fig = px.bar(comparison, x='ticker', y='confidence_score', color='overall_tone',
                             title='Management Confidence Score by Company')
                st.plotly_chart(fig, use_container_width=True)