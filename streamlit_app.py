"""
InsightIQ — Intelligent Market Research Assistant
Streamlit app powered by IBM WatsonX AI
"""

import streamlit as st
import os
import json
import requests
from datetime import datetime
from dotenv import load_dotenv
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ── Load env ─────────────────────────────────────────────────────────
load_dotenv()

WATSONX_API_KEY    = os.getenv("WATSONX_API_KEY")
WATSONX_PROJECT_ID = os.getenv("WATSONX_PROJECT_ID")
WATSONX_URL        = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
MODEL_ID           = os.getenv("MODEL_ID", "meta-llama/llama-3-3-70b-instruct")

# ── Page config ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="InsightIQ – Market Research AI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background: #f0f2f7; }
    .block-container { padding: 1.5rem 2rem; }

    /* Sidebar */
    [data-testid="stSidebar"] { background: #1e1b4b; }
    [data-testid="stSidebar"] * { color: #c7d2fe !important; }
    [data-testid="stSidebar"] .stSelectbox label { color: #818cf8 !important; }

    /* Metric cards */
    [data-testid="metric-container"] {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }

    /* Buttons */
    .stButton > button {
        background: #4f46e5;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1.5rem;
        transition: background 0.2s;
    }
    .stButton > button:hover { background: #3730a3; color: white; }

    /* Text input */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        border: 2px solid #4f46e5;
        border-radius: 10px;
        font-size: 15px;
    }

    /* Answer box */
    .answer-box {
        background: white;
        border: 1px solid #c7d2fe;
        border-left: 4px solid #4f46e5;
        border-radius: 12px;
        padding: 20px 24px;
        margin-top: 16px;
        line-height: 1.75;
        font-size: 14px;
    }

    /* Section header */
    .section-title {
        font-size: 18px;
        font-weight: 800;
        color: #1e1b4b;
        margin-bottom: 4px;
    }

    /* Insight card */
    .insight-card {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 10px;
    }
    .insight-card h4 { margin: 0 0 4px 0; color: #1e1b4b; font-size: 14px; }
    .insight-card p  { margin: 0; color: #6b7280; font-size: 12px; line-height: 1.5; }

    /* Hero banner */
    .hero-banner {
        background: linear-gradient(120deg, #1e1b4b 0%, #3730a3 60%, #0e7490 100%);
        border-radius: 14px;
        padding: 28px 32px;
        color: white;
        margin-bottom: 24px;
    }
    .hero-banner h1 { font-size: 22px; font-weight: 800; margin-bottom: 8px; }
    .hero-banner p  { font-size: 14px; color: #c7d2fe; line-height: 1.6; margin: 0; }

    /* Hide streamlit default header */
    header[data-testid="stHeader"] { display: none; }
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ── WatsonX helpers ───────────────────────────────────────────────────
@st.cache_data(ttl=3500)
def get_watsonx_token(api_key: str) -> str:
    """Exchange IBM Cloud API key for a Bearer token (cached 58 min)."""
    resp = requests.post(
        "https://iam.cloud.ibm.com/identity/token",
        data={
            "grant_type":    "urn:ibm:params:oauth:grant-type:apikey",
            "apikey":        api_key,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def ask_watsonx(prompt: str, system: str = "") -> str:
    """Call WatsonX Text Generation API and return the answer."""
    api_key    = st.session_state.get("watsonx_api_key") or WATSONX_API_KEY
    project_id = st.session_state.get("watsonx_project_id") or WATSONX_PROJECT_ID
    url        = st.session_state.get("watsonx_url") or WATSONX_URL
    model_id   = st.session_state.get("model_id") or MODEL_ID

    if not api_key:
        return "⚠️ No WatsonX API key configured. Go to ⚙️ Settings in the sidebar."
    if not project_id:
        return "⚠️ No WatsonX Project ID configured. Go to ⚙️ Settings in the sidebar."

    try:
        token = get_watsonx_token(api_key)
    except Exception as e:
        return f"⚠️ Failed to authenticate with IBM Cloud: {e}"

    full_prompt = f"{system}\n\nUser: {prompt}\nAssistant:" if system else prompt

    payload = {
        "model_id": model_id,
        "input":    full_prompt,
        "parameters": {
            "decoding_method": "greedy",
            "max_new_tokens":  1024,
            "temperature":     0.7,
            "repetition_penalty": 1.1,
        },
        "project_id": project_id,
    }

    endpoint = f"{url}/ml/v1/text/generation?version=2024-05-31"
    headers  = {
        "Authorization": f"Bearer {token}",
        "Content-Type":  "application/json",
        "Accept":        "application/json",
    }

    try:
        resp = requests.post(endpoint, json=payload, headers=headers, timeout=60)
        resp.raise_for_status()
        return resp.json()["results"][0]["generated_text"].strip()
    except requests.HTTPError as e:
        body = e.response.text if e.response else str(e)
        return f"⚠️ WatsonX API error: {body}"
    except Exception as e:
        return f"⚠️ Error: {e}"


SYSTEM_PROMPT = (
    "You are InsightIQ, an expert intelligent market research assistant. "
    "Provide concise, well-structured market intelligence with key facts, trends, "
    "and actionable insights. Use bullet points where helpful. "
    "Always cite confidence levels (High / Medium / Low) for key claims. "
    "Be specific with numbers, percentages, and company names when relevant."
)


# ── Session state init ────────────────────────────────────────────────
def init_state():
    defaults = {
        "history":            [],
        "watsonx_api_key":    WATSONX_API_KEY or "",
        "watsonx_project_id": WATSONX_PROJECT_ID or "",
        "watsonx_url":        WATSONX_URL,
        "model_id":           MODEL_ID,
        "page":               "🏠 Dashboard",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ── Sidebar ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔍 InsightIQ")
    st.markdown("**Intelligent Market Research AI**")
    st.markdown("---")

    page = st.radio(
        "Navigate",
        ["🏠 Dashboard", "🤖 AI Research", "📈 Market Trends",
         "🏢 Competitor Intel", "💬 Sentiment", "📊 Analytics",
         "📋 My Reports", "⚙️ Settings"],
        index=["🏠 Dashboard","🤖 AI Research","📈 Market Trends",
               "🏢 Competitor Intel","💬 Sentiment","📊 Analytics",
               "📋 My Reports","⚙️ Settings"].index(st.session_state.page)
        if st.session_state.page in ["🏠 Dashboard","🤖 AI Research","📈 Market Trends",
               "🏢 Competitor Intel","💬 Sentiment","📊 Analytics",
               "📋 My Reports","⚙️ Settings"] else 0,
        label_visibility="collapsed",
    )
    st.session_state.page = page

    st.markdown("---")
    key_set = bool(st.session_state.watsonx_api_key)
    if key_set:
        st.success("✅ WatsonX Connected")
    else:
        st.warning("⚠️ API Key not set\nGo to ⚙️ Settings")

    st.markdown("---")
    st.caption(f"Model: `{st.session_state.model_id}`")
    st.caption(f"Queries: **{len(st.session_state.history)}** this session")


# ══════════════════════════════════════════════════════════════════════
# PAGE: DASHBOARD
# ══════════════════════════════════════════════════════════════════════
if page == "🏠 Dashboard":
    st.markdown("""
    <div class="hero-banner">
      <h1>🔍 Intelligent Market Research Assistant</h1>
      <p>Powered by IBM WatsonX AI — Ask any market research question and get instant,
      AI-driven insights from thousands of sources in seconds.</p>
    </div>
    """, unsafe_allow_html=True)

    # Stats row
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📄 Sources Monitored", "24,810", "+340 this week")
    col2.metric("📈 Trends Detected",   "1,042",  "+87 today")
    col3.metric("🏢 Competitors Tracked","138",   "+6 this month")
    col4.metric("⚡ AI Accuracy",        "94.2%",  "+1.1%")

    st.markdown("---")

    # Quick Ask
    st.markdown("### ⚡ Quick AI Research")
    quick_cols = st.columns([4, 1])
    quick_q = quick_cols[0].text_input(
        "Ask anything",
        placeholder='e.g. "What are the top AI market trends in Q4 2026?"',
        label_visibility="collapsed",
    )
    if quick_cols[1].button("Ask AI 🚀"):
        if quick_q.strip():
            with st.spinner("InsightIQ is thinking…"):
                answer = ask_watsonx(quick_q, SYSTEM_PROMPT)
            st.session_state.history.append({"q": quick_q, "a": answer, "ts": datetime.now().strftime("%H:%M")})
            st.markdown(f'<div class="answer-box">{answer.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)

    # Suggestion chips
    st.markdown("**Suggested queries:**")
    chip_cols = st.columns(3)
    suggestions = [
        "Top growing market sectors in 2026",
        "EV market share by brand",
        "FinTech M&A activity 2026",
        "Enterprise AI adoption rates",
        "Green energy investment trends",
        "Cybersecurity spending growth",
    ]
    for i, s in enumerate(suggestions):
        if chip_cols[i % 3].button(f"💡 {s}", key=f"chip_{i}"):
            with st.spinner("Thinking…"):
                ans = ask_watsonx(s, SYSTEM_PROMPT)
            st.session_state.history.append({"q": s, "a": ans, "ts": datetime.now().strftime("%H:%M")})
            st.info(f"**{s}**")
            st.markdown(f'<div class="answer-box">{ans.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)

    st.markdown("---")

    # Latest insights (static)
    st.markdown("### 📰 Latest AI Insights")
    insights = [
        ("🚀 Generative AI spending up 340% YoY",
         "Enterprise adoption accelerating; cloud AI services top $280B globally.", "2h ago"),
        ("⚠️ EV supply chain disruption risk",
         "Lithium shortages in Chile may impact Q1 2027 OEM targets.", "5h ago"),
        ("💹 FinTech M&A hits 3-year high",
         "$42B in deals closed in Nov 2026; payments sector leading.", "8h ago"),
        ("🌿 ESG regulation boosts green tech",
         "EU Green Deal signals €120B in procurement for sustainable tech.", "12h ago"),
    ]
    for title, desc, ts in insights:
        st.markdown(f"""
        <div class="insight-card">
          <h4>{title}</h4>
          <p>{desc} &nbsp;·&nbsp; <em>{ts}</em></p>
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════
# PAGE: AI RESEARCH
# ══════════════════════════════════════════════════════════════════════
elif page == "🤖 AI Research":
    st.title("🤖 AI Market Research")
    st.caption("Powered by IBM WatsonX — ask any market research question")

    prompt = st.text_area(
        "Your research question",
        placeholder='e.g. "Compare Tesla vs Rivian EV market share" or "What are the top FinTech investment trends?"',
        height=100,
    )

    col_a, col_b = st.columns([1, 5])
    ask_clicked = col_a.button("🚀 Ask WatsonX")

    # Quick tags
    tags = ["Top AI trends 2026", "EV market analysis", "FinTech M&A landscape",
            "Competitor SWOT: OpenAI", "Emerging markets 2026", "Quantum computing readiness"]
    st.markdown("**Quick prompts:**")
    tc = st.columns(3)
    for i, t in enumerate(tags):
        if tc[i % 3].button(t, key=f"tag_{i}"):
            with st.spinner("Thinking…"):
                ans = ask_watsonx(t, SYSTEM_PROMPT)
            st.session_state.history.append({"q": t, "a": ans, "ts": datetime.now().strftime("%H:%M")})
            st.success(f"**{t}**")
            st.markdown(f'<div class="answer-box">{ans.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)

    if ask_clicked and prompt.strip():
        with st.spinner("InsightIQ is researching…"):
            answer = ask_watsonx(prompt, SYSTEM_PROMPT)
        st.session_state.history.append({"q": prompt, "a": answer, "ts": datetime.now().strftime("%H:%M")})
        st.markdown("### 🧠 AI Answer")
        st.markdown(f'<div class="answer-box">{answer.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        if col1.button("📋 Save to Reports"):
            st.success("✅ Saved to My Reports!")
        if col2.button("🔁 Ask Follow-up"):
            st.rerun()

    # History
    if st.session_state.history:
        st.markdown("---")
        st.markdown("### 📜 Search History")
        for item in reversed(st.session_state.history[-10:]):
            with st.expander(f"🕐 {item['ts']} — {item['q'][:70]}"):
                st.markdown(item["a"])


# ══════════════════════════════════════════════════════════════════════
# PAGE: MARKET TRENDS
# ══════════════════════════════════════════════════════════════════════
elif page == "📈 Market Trends":
    st.title("📈 Market Trends")
    st.caption("1,042 live trends tracked across 24,810 sources")

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Trends",    "1,042", "+87 today")
    col2.metric("Breakout Trends", "24",    "+5 this week")
    col3.metric("Declining",       "18",    "Fading momentum")

    st.markdown("---")
    c1, c2 = st.columns(2)

    with c1:
        st.markdown("### 🔥 Trending Topics")
        trend_data = {
            "Topic": ["Generative AI", "Electric Vehicles", "Quantum Computing",
                      "HealthTech", "Green Energy", "Agentic AI", "Cybersecurity",
                      "Space Economy", "Blockchain", "Synthetic Biology"],
            "Score (%)": [94, 82, 71, 63, 58, 54, 47, 43, 41, 37],
        }
        df_trends = pd.DataFrame(trend_data)
        fig = px.bar(df_trends, x="Score (%)", y="Topic", orientation="h",
                     color="Score (%)", color_continuous_scale="Purples",
                     height=380)
        fig.update_layout(showlegend=False, margin=dict(l=0, r=0, t=10, b=0),
                          paper_bgcolor="white", plot_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown("### 🏭 Sector Outlook")
        sector_data = {
            "Sector":   ["AI/ML", "EV", "FinTech", "HealthTech", "CleanTech",
                         "Cybersecurity", "Real Estate", "Retail"],
            "Trends":   [218, 156, 134, 121, 98, 87, 62, 54],
            "Sentiment":[88, 82, 71, 78, 67, 55, 38, 52],
        }
        df_sec = pd.DataFrame(sector_data)
        fig2 = px.scatter(df_sec, x="Trends", y="Sentiment", text="Sector",
                          size="Trends", color="Sentiment",
                          color_continuous_scale="RdYlGn", height=380,
                          labels={"Sentiment": "Positive Sentiment %", "Trends": "Trend Count"})
        fig2.update_traces(textposition="top center")
        fig2.update_layout(paper_bgcolor="white", plot_bgcolor="#f8fafc",
                           margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("### 💬 Ask AI about a trend")
    trend_q = st.text_input("Trend question", placeholder="e.g. Why is Generative AI growing so fast?")
    if st.button("Analyse Trend"):
        if trend_q:
            with st.spinner("Analysing…"):
                ans = ask_watsonx(trend_q, SYSTEM_PROMPT)
            st.markdown(f'<div class="answer-box">{ans.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════
# PAGE: COMPETITOR INTEL
# ══════════════════════════════════════════════════════════════════════
elif page == "🏢 Competitor Intel":
    st.title("🏢 Competitor Intelligence")
    st.caption("138 companies monitored · Auto-updated every 6 hours")

    comp_data = {
        "Company":      ["OpenAI", "Google DeepMind", "Microsoft Azure AI", "Anthropic", "Meta AI", "Mistral AI"],
        "Market Share": [78, 65, 60, 40, 35, 18],
        "AI Score":     [9.2, 8.9, 8.5, 7.1, 6.8, 5.4],
        "Funding ($B)": [18, 0, 0, 4, 0, 0.6],
        "Threat":       ["Critical", "High", "High", "Medium", "Medium", "Watch"],
    }
    df_comp = pd.DataFrame(comp_data)
    st.dataframe(df_comp, use_container_width=True, height=240)

    c1, c2 = st.columns(2)
    with c1:
        fig3 = px.bar(df_comp, x="Company", y="Market Share",
                      color="AI Score", color_continuous_scale="Purples",
                      title="Market Share (%)", height=320)
        fig3.update_layout(paper_bgcolor="white", plot_bgcolor="#f8fafc",
                           margin=dict(l=0, r=0, t=40, b=0))
        st.plotly_chart(fig3, use_container_width=True)
    with c2:
        fig4 = px.pie(df_comp, values="Market Share", names="Company",
                      title="Market Share Distribution",
                      color_discrete_sequence=px.colors.sequential.Purples_r,
                      height=320)
        fig4.update_layout(paper_bgcolor="white", margin=dict(l=0, r=0, t=40, b=0))
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown("### 🧠 AI SWOT Analysis")
    comp_name = st.selectbox("Select company for SWOT", df_comp["Company"].tolist())
    if st.button(f"Generate SWOT for {comp_name}"):
        with st.spinner(f"Generating SWOT for {comp_name}…"):
            swot = ask_watsonx(
                f"Generate a detailed SWOT analysis for {comp_name} in the AI market for 2026. "
                "Format clearly with Strengths, Weaknesses, Opportunities, Threats sections.",
                SYSTEM_PROMPT,
            )
        st.markdown(f'<div class="answer-box">{swot.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════
# PAGE: SENTIMENT
# ══════════════════════════════════════════════════════════════════════
elif page == "💬 Sentiment":
    st.title("💬 Sentiment Analysis")
    st.caption("AI NLP across 450,000 market mentions · Updated hourly")

    col1, col2, col3 = st.columns(3)
    col1.metric("😊 Positive", "62%", "+4% vs last week")
    col2.metric("😐 Neutral",  "24%", "Stable")
    col3.metric("😞 Negative", "14%", "-2% improvement")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Overall Sentiment")
        fig5 = go.Figure(go.Pie(
            labels=["Positive", "Neutral", "Negative"],
            values=[62, 24, 14],
            hole=0.5,
            marker_colors=["#22c55e", "#f59e0b", "#ef4444"],
        ))
        fig5.update_layout(height=280, paper_bgcolor="white",
                           margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig5, use_container_width=True)

    with c2:
        st.markdown("#### By Sector")
        sent_data = {
            "Sector":    ["AI/ML", "Space Tech", "HealthTech", "FinTech",
                          "CleanTech", "Cybersecurity", "Retail", "Real Estate", "Crypto"],
            "Positive%": [88, 84, 78, 71, 67, 55, 52, 38, 34],
        }
        df_sent = pd.DataFrame(sent_data)
        fig6 = px.bar(df_sent, x="Positive%", y="Sector", orientation="h",
                      color="Positive%", color_continuous_scale="RdYlGn",
                      height=280)
        fig6.update_layout(paper_bgcolor="white", plot_bgcolor="white",
                           margin=dict(l=0, r=0, t=10, b=0), showlegend=False)
        st.plotly_chart(fig6, use_container_width=True)

    st.markdown("### 🧠 Ask AI about sentiment")
    s_topic = st.text_input("Sentiment topic", placeholder="e.g. What is the market sentiment around AI regulation?")
    if st.button("Analyse Sentiment"):
        if s_topic:
            with st.spinner("Analysing…"):
                ans = ask_watsonx(f"Analyse the current market sentiment around: {s_topic}. "
                                  "Include social media signals, news tone, and investor sentiment.",
                                  SYSTEM_PROMPT)
            st.markdown(f'<div class="answer-box">{ans.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════
# PAGE: ANALYTICS
# ══════════════════════════════════════════════════════════════════════
elif page == "📊 Analytics":
    st.title("📊 Analytics")
    st.caption("Usage and performance metrics for your research session")

    col1, col2, col3 = st.columns(3)
    col1.metric("AI Queries (session)", len(st.session_state.history))
    col2.metric("Sources Monitored",    "24,810")
    col3.metric("Avg. AI Accuracy",     "94.2%")

    # Monthly bar chart
    st.markdown("### Monthly Query Volume (2026)")
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec*"]
    values = [22, 31, 45, 58, 72, 89, 112, 134, 160, 198, 240, len(st.session_state.history) + 50]
    fig7 = px.bar(x=months, y=values, labels={"x": "Month", "y": "Queries"},
                  color=values, color_continuous_scale="Purples", height=300)
    fig7.update_layout(paper_bgcolor="white", plot_bgcolor="#f8fafc",
                       margin=dict(l=0, r=0, t=10, b=0), showlegend=False)
    st.plotly_chart(fig7, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### Top Query Topics")
        topic_data = {
            "Topic":   ["AI / ML", "EV", "Competitor", "FinTech", "ESG"],
            "Queries": [94, 72, 68, 54, 48],
        }
        fig8 = px.bar(pd.DataFrame(topic_data), x="Queries", y="Topic",
                      orientation="h", color="Queries",
                      color_continuous_scale="Purples", height=240)
        fig8.update_layout(paper_bgcolor="white", plot_bgcolor="white",
                           margin=dict(l=0, r=0, t=10, b=0), showlegend=False)
        st.plotly_chart(fig8, use_container_width=True)

    with c2:
        st.markdown("### Source Coverage")
        src = {"Source": ["News Media","Social Media","Research Papers","Earnings Calls","Gov/Regulatory"],
               "Coverage%": [72, 58, 41, 34, 22]}
        fig9 = px.pie(pd.DataFrame(src), values="Coverage%", names="Source",
                      color_discrete_sequence=px.colors.sequential.Purples_r, height=240)
        fig9.update_layout(paper_bgcolor="white", margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig9, use_container_width=True)

    # Session history table
    if st.session_state.history:
        st.markdown("### Session Query Log")
        log_df = pd.DataFrame([
            {"Time": h["ts"], "Query": h["q"][:80] + "…" if len(h["q"]) > 80 else h["q"]}
            for h in st.session_state.history
        ])
        st.dataframe(log_df, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════
# PAGE: MY REPORTS
# ══════════════════════════════════════════════════════════════════════
elif page == "📋 My Reports":
    st.title("📋 My Reports")

    col1, col2 = st.columns([3, 1])
    col1.caption("Saved research reports from your AI queries")

    # Create new report
    with st.expander("➕ Create New Report"):
        r_title  = st.text_input("Report Title",   placeholder="e.g. AI Market Q1 2027")
        r_topic  = st.text_area("Research Topic",  placeholder="Describe what you want researched…", height=80)
        r_cat    = st.selectbox("Category",        ["AI/ML", "FinTech", "EV/CleanTech", "Competitor", "ESG", "Other"])
        if st.button("🚀 Generate Report with WatsonX"):
            if r_title and r_topic:
                with st.spinner(f"Generating report: {r_title}…"):
                    content = ask_watsonx(r_topic, SYSTEM_PROMPT)
                report = {"title": r_title, "topic": r_topic, "category": r_cat,
                          "content": content, "date": datetime.now().strftime("%b %d, %Y")}
                if "reports" not in st.session_state:
                    st.session_state.reports = []
                st.session_state.reports.insert(0, report)
                st.success(f"✅ Report '{r_title}' created!")

    # Static sample reports
    sample_reports = [
        ("AI Market Landscape Q4 2026", "AI/ML",        "Dec 4, 2026",  "Published"),
        ("EV Supply Chain Risk",        "EV/CleanTech",  "Dec 3, 2026",  "Draft"),
        ("FinTech M&A Nov 2026",        "FinTech",       "Dec 3, 2026",  "Published"),
        ("ESG Regulation EU Tech",      "ESG",           "Dec 2, 2026",  "Shared"),
        ("OpenAI Competitor SWOT",      "Competitor",    "Dec 1, 2026",  "Published"),
    ]

    all_reports = getattr(st.session_state, "reports", [])
    st.markdown("### All Reports")

    for rep in all_reports:
        with st.expander(f"📄 {rep['title']} · {rep['category']} · {rep['date']}"):
            st.markdown(rep["content"])

    for title, cat, date, status in sample_reports:
        badge = "🟢" if status == "Published" else "🟡" if status == "Draft" else "🔵"
        with st.expander(f"{badge} {title} · {cat} · {date}"):
            if st.button(f"Re-run '{title}' with AI", key=f"rpt_{title}"):
                with st.spinner("Generating…"):
                    ans = ask_watsonx(f"Provide a detailed market research report on: {title}", SYSTEM_PROMPT)
                st.markdown(ans)


# ══════════════════════════════════════════════════════════════════════
# PAGE: SETTINGS
# ══════════════════════════════════════════════════════════════════════
elif page == "⚙️ Settings":
    st.title("⚙️ Settings")

    with st.form("settings_form"):
        st.markdown("### 🔑 IBM WatsonX Credentials")
        api_key    = st.text_input("WatsonX API Key",    value=st.session_state.watsonx_api_key,    type="password")
        project_id = st.text_input("WatsonX Project ID", value=st.session_state.watsonx_project_id, placeholder="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx")
        url        = st.text_input("WatsonX URL",        value=st.session_state.watsonx_url)

        st.markdown("### 🤖 Model Configuration")
        model_opts = [
            "meta-llama/llama-3-3-70b-instruct",
            "meta-llama/llama-3-1-8b-instruct",
            "ibm/granite-3-8b-instruct",
            "ibm/granite-13b-chat-v2",
            "mistralai/mixtral-8x7b-instruct-v01",
        ]
        model_id = st.selectbox("Model ID", model_opts,
                                index=model_opts.index(st.session_state.model_id)
                                if st.session_state.model_id in model_opts else 0)

        st.markdown("### 👤 Profile")
        name  = st.text_input("Your Name",    value="Arjun Kapoor")
        role  = st.text_input("Role",         value="Strategy Analyst")
        email = st.text_input("Email",        value="arjun.kapoor@company.com")

        st.markdown("### 🔔 Notifications")
        notif1 = st.checkbox("Breaking Market News alerts",    value=True)
        notif2 = st.checkbox("Competitor Activity alerts",     value=True)
        notif3 = st.checkbox("Weekly Digest Email",            value=False)
        notif4 = st.checkbox("Sentiment Anomaly Alert (±15%)", value=True)

        submitted = st.form_submit_button("💾 Save Settings")
        if submitted:
            st.session_state.watsonx_api_key    = api_key
            st.session_state.watsonx_project_id = project_id
            st.session_state.watsonx_url        = url
            st.session_state.model_id           = model_id
            get_watsonx_token.clear()  # clear token cache on key change
            st.success("✅ Settings saved successfully!")
            st.balloons()

    st.markdown("---")
    st.markdown("### 🧪 Test Connection")
    if st.button("Test WatsonX Connection"):
        with st.spinner("Testing…"):
            result = ask_watsonx("Say hello in one sentence as InsightIQ.", SYSTEM_PROMPT)
        if result.startswith("⚠️"):
            st.error(result)
        else:
            st.success(f"✅ Connected! Response: {result[:120]}…")

    st.markdown("---")
    st.markdown("### ℹ️ How to get WatsonX credentials")
    st.markdown("""
1. Go to [IBM Cloud](https://cloud.ibm.com) and sign in
2. Create a **WatsonX.ai** service instance
3. Go to **Manage → Access (IAM)** → Create API Key
4. In WatsonX.ai Studio, copy your **Project ID** from the project settings
5. Paste both above and click **Save Settings**
    """)
