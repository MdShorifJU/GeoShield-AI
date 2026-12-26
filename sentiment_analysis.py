import json
import re
import streamlit as st
from groq import Groq
from tavily import TavilyClient
import os
from dotenv import load_dotenv

# ==========================================
# 0. PAGE CONFIG
# ==========================================
st.set_page_config(
    page_title="AI Weather Fact Checker • Bangladesh",
    page_icon="🌦️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# ==========================================
# 1. CONFIGURATION
# ==========================================
MODEL_NAME = "openai/gpt-oss-20b"

# ==========================================
# 2. BANGLADESH WEATHER SOURCES
# ==========================================
WEATHER_SOURCES = {
    "Bangladesh Meteorological Department (BMD)": "https://www.bmd.gov.bd/",
    "Flood Forecasting and Warning Centre (FFWC)": "https://ffwc.gov.bd/",
    "Bangladesh Water Development Board (BWDB)": "https://bwdb.gov.bd/",
    "Open-Meteo": "https://open-meteo.com/"
}

WEATHER_DOMAINS = [
    "bmd.gov.bd",
    "ffwc.gov.bd",
    "bwdb.gov.bd",
    "open-meteo.com"
]


# ==========================================
# 3. LANGUAGE DETECTOR (BANGLA / ENGLISH)
# ==========================================
def is_bangla_text(text: str) -> bool:
    return bool(re.search(r"[\u0980-\u09FF]", text or ""))


# ==========================================
# 4. TAVILY WEB SEARCH
# ==========================================
def search_weather_information(user_text: str):
    tavily = TavilyClient(api_key=TAVILY_API_KEY)

    query = (
        "Bangladesh weather forecast rainfall "
        "weather warning official update "
        + user_text[:300]
    )

    response = tavily.search(
        query=query,
        search_depth="basic",
        max_results=3,
        include_domains=WEATHER_DOMAINS,
        include_domains_mode="prefer",
        include_raw_content=False
    )

    return response.get("results", [])


# ==========================================
# 5. GROQ AI VERIFICATION (JSON STRUCTURED & SAFE)
# ==========================================
def verify_weather_claim(user_text: str, search_results: list) -> dict:
    bangla_mode = is_bangla_text(user_text)

    if not search_results:
        return {
            "verdict": "INSUFFICIENT_EVIDENCE",
            "confidence": (
                "নিম্ন (Low) — নির্ভরযোগ্য তথ্য পাওয়া যায়নি।"
                if bangla_mode else
                "Low — No reliable weather data found."
            )
        }

    client = Groq(api_key=GROQ_API_KEY)
    evidence_parts = []

    for i, result in enumerate(search_results[:3], 1):
        title = str(result.get("title", ""))[:90]
        url = str(result.get("url", ""))[:150]
        summary = str(result.get("content", ""))[:260]
        evidence_parts.append(f"Source {i}: {title}\nURL: {url}\nInfo: {summary}\n")

    evidence = "\n".join(evidence_parts)

    lang_rule = (
        "Write the 'confidence' value strictly in BANGLA (e.g. 'উচ্চ (High) — ১ লাইনে কারণ')."
        if bangla_mode else
        "Write the 'confidence' value strictly in ENGLISH (e.g. 'High — 1 short sentence reason')."
    )

    system_prompt = f"""
You are a professional Bangladesh Weather Fact Checker.
Verify the claim using ONLY the provided search evidence. Never invent information.
{lang_rule}

Respond ONLY in valid JSON with these exact keys:
{{
  "verdict": "VERIFIED" or "FALSE" or "PARTIALLY_VERIFIED" or "INSUFFICIENT_EVIDENCE",
  "confidence": "Level — 1 short sentence reason"
}}
"""

    user_prompt = f"CLAIM:\n{user_text[:500]}\n\nSEARCH EVIDENCE:\n{evidence}"

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0.1,
        max_completion_tokens=450
    )

    raw_content = response.choices[0].message.content or "{}"

    try:
        data = json.loads(raw_content)
        verdict = str(data.get("verdict", "INSUFFICIENT_EVIDENCE")).strip().upper()
        if verdict not in {"VERIFIED", "FALSE", "PARTIALLY_VERIFIED", "INSUFFICIENT_EVIDENCE"}:
            verdict = "INSUFFICIENT_EVIDENCE"

        confidence = str(data.get("confidence", "")).strip()
        if not confidence:
            confidence = (
                "নিম্ন (Low) — পর্যাপ্ত প্রমাণ পাওয়া যায়নি।"
                if bangla_mode else
                "Low — Insufficient supporting evidence."
            )
    except json.JSONDecodeError:
        verdict = "INSUFFICIENT_EVIDENCE"
        confidence = (
            "নিম্ন (Low) — তথ্য বিশ্লেষণ করা সম্ভব হয়নি।"
            if bangla_mode else
            "Low — Could not parse verification result."
        )

    return {
        "verdict": verdict,
        "confidence": confidence
    }


# ==========================================
# 6. PRODUCTION UI
# ==========================================
def show_weather_fact_checker():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+Bengali:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', 'Noto Sans Bengali', sans-serif;
    }

    #MainMenu, footer, header {
        visibility: hidden;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 850px;
    }

    .weather-header {
        padding: 30px 32px;
        border-radius: 18px;
        background: linear-gradient(125deg, #0F2942 0%, #164E63 60%, #0E7490 100%);
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 12px 28px -10px rgba(15, 41, 66, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.12);
    }

    .weather-header h1 {
        color: #FFFFFF;
        font-size: 30px;
        font-weight: 800;
        margin: 0 0 8px 0;
        letter-spacing: -0.02em;
    }

    .weather-header p {
        color: #E0F2FE;
        font-size: 15px;
        margin: 0;
        line-height: 1.55;
    }

    div[data-testid="stMetric"] {
        background: rgba(148, 163, 184, 0.05);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 14px;
        padding: 14px 18px;
    }

    div[data-testid="stForm"] {
        border: 1px solid rgba(148, 163, 184, 0.25);
        border-radius: 16px;
        padding: 22px;
        background: rgba(148, 163, 184, 0.03);
    }

    div[data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(120deg, #123B63, #176B87);
        color: #FFFFFF;
        border: none;
        height: 48px;
        border-radius: 10px;
        font-weight: 700;
        font-size: 15.5px;
        margin-top: 6px;
        transition: all 0.2s ease;
    }

    div[data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 8px 20px -6px rgba(23, 107, 135, 0.55);
        color: #FFFFFF;
    }

    .verdict-banner {
        padding: 18px 22px;
        border-radius: 14px;
        font-size: 18px;
        font-weight: 800;
        margin-bottom: 14px;
        border: 1px solid;
    }

    .v-verified {
        background: rgba(16, 185, 129, 0.12);
        border-color: rgba(16, 185, 129, 0.45);
        color: #10B981;
    }

    .v-false {
        background: rgba(239, 68, 68, 0.12);
        border-color: rgba(239, 68, 68, 0.45);
        color: #EF4444;
    }

    .v-partial {
        background: rgba(245, 158, 11, 0.12);
        border-color: rgba(245, 158, 11, 0.45);
        color: #F59E0B;
    }

    .v-insufficient {
        background: rgba(59, 130, 246, 0.12);
        border-color: rgba(59, 130, 246, 0.45);
        color: #3B82F6;
    }

    .info-box {
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 14px;
        background: rgba(148, 163, 184, 0.04);
        font-size: 15px;
    }

    .source-link-card {
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 12px;
        padding: 12px 16px;
        margin-bottom: 8px;
        background: rgba(148, 163, 184, 0.03);
        transition: border-color 0.2s ease;
    }

    .source-link-card:hover {
        border-color: #176B87;
    }

    .source-link-card a {
        text-decoration: none;
        font-weight: 600;
        font-size: 14.5px;
        color: #0284C7;
        word-break: break-word;
    }

    .footer-text {
        text-align: center;
        color: #89939E;
        font-size: 12.5px;
        padding-top: 28px;
        margin-top: 24px;
        border-top: 1px solid rgba(148, 163, 184, 0.15);
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="weather-header">
        <h1>🌦️ AI Weather Fact Checker</h1>
        <p>
            Intelligent weather news verification for Bangladesh using real-time web search 
            and AI-powered analysis. Supports both Bangla & English.
        </p>
    </div>
    """, unsafe_allow_html=True)


    st.write("")

    with st.form("weather_verification_form"):
        user_text = st.text_area(
            "Weather News or Claim",
            placeholder=(
                "Example: Heavy rainfall is expected in Sylhet tomorrow.\n"
                "অথবা: আগামীকাল ঢাকায় ভারী বৃষ্টিপাত হবে।"
            ),
            height=135
        )

        submitted = st.form_submit_button(
            "🔍 Verify Weather Claim",
            use_container_width=True
        )

    if submitted:
        bangla_mode = is_bangla_text(user_text)

        if not user_text.strip():
            st.warning(
                "অনুগ্রহ করে যাচাই করার জন্য একটি আবহাওয়ার দাবি লিখুন।"
                if bangla_mode else
                "Please enter a weather-related claim first."
            )
            return

        if not GROQ_API_KEY or not TAVILY_API_KEY:
            st.error(
                "API কী পাওয়া যায়নি। অনুগ্রহ করে `.env` ফাইল চেক করুন।"
                if bangla_mode else
                "API keys are missing. Please check your .env file."
            )
            return

        try:
            with st.spinner(
                "🔄 আবহাওয়ার তথ্য অনুসন্ধান ও যাচাই করা হচ্ছে..."
                if bangla_mode else
                "🔄 Searching weather information and analyzing your claim..."
            ):
                search_results = search_weather_information(user_text)
                result = verify_weather_claim(user_text, search_results)

            st.write("")

            verdict = result["verdict"]
            if verdict == "VERIFIED":
                label = "✅ সংবাদটি সত্য (VERIFIED)" if bangla_mode else "✅ VERIFIED (REAL NEWS)"
                css_cls = "v-verified"
            elif verdict == "FALSE":
                label = "❌ সংবাদটি ভুয়া (FAKE)" if bangla_mode else "❌ FAKE / FALSE CLAIM"
                css_cls = "v-false"
            elif verdict == "PARTIALLY_VERIFIED":
                label = "⚠️ আংশিক সত্য (PARTIALLY VERIFIED)" if bangla_mode else "⚠️ PARTIALLY VERIFIED"
                css_cls = "v-partial"
            else:
                label = "ℹ️ পর্যাপ্ত তথ্য নেই (UNVERIFIED)" if bangla_mode else "ℹ️ INSUFFICIENT EVIDENCE"
                css_cls = "v-insufficient"

            st.markdown(
                f'<div class="verdict-banner {css_cls}">{label}</div>',
                unsafe_allow_html=True
            )

            conf_label = "🎯 কনফিডেন্স লেভেল:" if bangla_mode else "🎯 Confidence Level:"
            st.markdown(
                f'<div class="info-box"><strong>{conf_label}</strong> {result["confidence"]}</div>',
                unsafe_allow_html=True
            )

            links_heading = "🔗 রেফারেন্স লিংকসমূহ" if bangla_mode else "🔗 Reference Links"
            st.markdown(f"**{links_heading}**")

            if search_results:
                for res in search_results:
                    title = res.get("title", "Weather Source")
                    url = res.get("url", "#")
                    st.markdown(
                        f'<div class="source-link-card"><a href="{url}" target="_blank">🔗 {title} ↗</a></div>',
                        unsafe_allow_html=True
                    )
            else:
                for name, url in list(WEATHER_SOURCES.items())[:3]:
                    st.markdown(
                        f'<div class="source-link-card"><a href="{url}" target="_blank">🔗 {name} ↗</a></div>',
                        unsafe_allow_html=True
                    )

            with st.expander(
                "🌐 বাংলাদেশের দাপ্তরিক আবহাওয়া পোর্টালসমূহ"
                if bangla_mode else
                "🌐 Bangladesh Official Weather Sources"
            ):
                for name, url in WEATHER_SOURCES.items():
                    st.markdown(f"- **[{name}]({url})**")

            st.caption(
                "সতর্কতা: জরুরি আবহাওয়া পরিস্থিতিতে সর্বদা বাংলাদেশ আবহাওয়া অধিদপ্তরের (BMD) দাপ্তরিক সতর্কবার্তা অনুসরণ করুন।"
                if bangla_mode else
                "Disclaimer: Always follow official government weather warnings and updates from BMD."
            )

        except Exception as e:
            st.error(
                f"যাচাই ব্যর্থ হয়েছে: {str(e)}"
                if bangla_mode else
                f"Verification failed: {str(e)}"
            )

    st.markdown("""
    <div class="footer-text">
        AI Weather Fact Checker • Bangladesh<br>
        Powered by Groq AI & Tavily Search
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    show_weather_fact_checker()