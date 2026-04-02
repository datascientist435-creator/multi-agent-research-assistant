import streamlit as st
import json
import time
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tavily import TavilyClient

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Multi-Agent Research Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

* { font-family: 'Inter', sans-serif; }

/* Dark gradient background */
.stApp {
    background: linear-gradient(135deg, #0a0e1a 0%, #0d1b2e 50%, #0a1628 100%);
    color: #e0e6f0;
}

/* Hide default Streamlit branding */
#MainMenu, footer { visibility: hidden; }

/* Sidebar styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1b2e 0%, #0a1220 100%);
    border-right: 1px solid rgba(99, 179, 237, 0.15);
}

/* Agent card styling */
.agent-card {
    background: linear-gradient(135deg, rgba(15, 30, 55, 0.9) 0%, rgba(10, 20, 40, 0.95) 100%);
    border: 1px solid rgba(99, 179, 237, 0.2);
    border-radius: 16px;
    padding: 20px;
    margin: 12px 0;
    backdrop-filter: blur(10px);
    transition: all 0.3s ease;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.agent-card:hover {
    border-color: rgba(99, 179, 237, 0.5);
    box-shadow: 0 8px 30px rgba(99, 179, 237, 0.1);
    transform: translateY(-2px);
}

.agent-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 14px;
}

.agent-icon {
    width: 42px;
    height: 42px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    flex-shrink: 0;
}

.agent-name {
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

.agent-role {
    font-size: 12px;
    color: #7a9cc0;
    margin-top: 2px;
}

.agent-output {
    font-size: 14px;
    line-height: 1.7;
    color: #c8d8ec;
    border-top: 1px solid rgba(255,255,255,0.07);
    padding-top: 14px;
    white-space: pre-wrap;
}

/* Icon backgrounds */
.icon-search  { background: linear-gradient(135deg, #1a3a6e, #0f2448); border: 1px solid rgba(59,130,246,0.4); }
.icon-summary { background: linear-gradient(135deg, #1a4a3a, #0f3028); border: 1px solid rgba(52,211,153,0.4); }
.icon-critic  { background: linear-gradient(135deg, #4a2a1a, #301808); border: 1px solid rgba(251,146,60,0.4); }
.icon-writer  { background: linear-gradient(135deg, #3a1a4a, #280f38); border: 1px solid rgba(167,139,250,0.4); }

/* Status badges */
.status-running {
    background: linear-gradient(90deg, #1a3a6e, #1e4a80);
    border: 1px solid rgba(59,130,246,0.5);
    color: #93c5fd;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    display: inline-block;
    animation: pulse 1.5s infinite;
}

.status-done {
    background: linear-gradient(90deg, #1a3a2a, #1e4a32);
    border: 1px solid rgba(52,211,153,0.5);
    color: #6ee7b7;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    display: inline-block;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.6; }
}

/* Hero title */
.hero-title {
    background: linear-gradient(135deg, #63b3ed, #9f7aea, #ed64a6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-size: 2.5rem;
    font-weight: 800;
    line-height: 1.2;
}

.hero-subtitle {
    color: #7a9cc0;
    font-size: 1rem;
    margin-top: 8px;
}

/* Final report box */
.final-report {
    background: linear-gradient(135deg, rgba(10, 20, 50, 0.95) 0%, rgba(8, 15, 35, 0.98) 100%);
    border: 1px solid rgba(99, 179, 237, 0.3);
    border-radius: 20px;
    padding: 30px;
    margin-top: 20px;
    box-shadow: 0 10px 40px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.05);
}

.report-title {
    font-size: 18px;
    font-weight: 700;
    background: linear-gradient(90deg, #63b3ed, #9f7aea);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 16px;
}

/* Source pill */
.source-pill {
    background: rgba(99, 179, 237, 0.1);
    border: 1px solid rgba(99, 179, 237, 0.25);
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 12px;
    color: #90cdf4;
    display: inline-block;
    margin: 4px;
    text-decoration: none;
}

/* Input styling */
.stTextInput > div > div > input {
    background: rgba(15, 25, 50, 0.8) !important;
    border: 1px solid rgba(99, 179, 237, 0.25) !important;
    border-radius: 12px !important;
    color: #e0e6f0 !important;
    font-size: 15px !important;
    padding: 12px 16px !important;
}

.stTextInput > div > div > input:focus {
    border-color: rgba(99, 179, 237, 0.6) !important;
    box-shadow: 0 0 0 3px rgba(99, 179, 237, 0.1) !important;
}

/* Button */
.stButton > button {
    background: linear-gradient(135deg, #2b6cb0, #553c9a) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 12px 28px !important;
    font-weight: 600 !important;
    font-size: 15px !important;
    letter-spacing: 0.3px !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 15px rgba(43, 108, 176, 0.3) !important;
}

.stButton > button:hover {
    background: linear-gradient(135deg, #3182ce, #6b46c1) !important;
    box-shadow: 0 6px 25px rgba(43, 108, 176, 0.5) !important;
    transform: translateY(-2px) !important;
}

/* Divider */
.custom-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(99,179,237,0.3), transparent);
    margin: 24px 0;
}

/* Error box */
.error-box {
    background: rgba(220, 38, 38, 0.1);
    border: 1px solid rgba(220, 38, 38, 0.3);
    border-radius: 12px;
    padding: 16px;
    color: #fca5a5;
}

/* Spinner override */
.stSpinner > div { border-top-color: #63b3ed !important; }
</style>
""", unsafe_allow_html=True)

# ── Session State ─────────────────────────────────────────────────────────────
if "research_history" not in st.session_state:
    st.session_state.research_history = []
if "current_results" not in st.session_state:
    st.session_state.current_results = None


# ══════════════════════════════════════════════════════════════════════════════
#  AGENT DEFINITIONS
# ══════════════════════════════════════════════════════════════════════════════

def get_llm(groq_key: str, temperature: float = 0.3):
    return ChatGroq(groq_api_key=groq_key, model_name="llama-3.3-70b-versatile", temperature=temperature)


# ── Agent 1: Search Agent ─────────────────────────────────────────────────────
def search_agent(query: str, tavily_key: str) -> dict:
    """Searches the web using Tavily and returns raw search results."""
    try:
        client = TavilyClient(api_key=tavily_key)
        results = client.search(
            query=query,
            search_depth="advanced",
            max_results=5,
            include_answer=True,
            include_raw_content=False
        )
        sources = []
        snippets = []
        for r in results.get("results", []):
            sources.append({"title": r.get("title", ""), "url": r.get("url", "")})
            snippets.append(f"[{r.get('title', '')}]: {r.get('content', '')}")

        return {
            "success": True,
            "answer": results.get("answer", ""),
            "snippets": snippets,
            "sources": sources,
            "raw": "\n\n".join(snippets)
        }
    except Exception as e:
        return {"success": False, "error": str(e), "snippets": [], "sources": [], "raw": ""}


# ── Agent 2: Summarizer Agent ─────────────────────────────────────────────────
def summarizer_agent(query: str, search_data: dict, llm) -> str:
    """Condenses raw search results into a clear, structured summary."""
    prompt = ChatPromptTemplate.from_template("""
You are a research summarizer agent. Your job is to synthesize web search results into a clear, structured summary.

Research Topic: {query}

Raw Search Results:
{raw_content}

Tavily Quick Answer: {quick_answer}

Instructions:
- Write a comprehensive but concise summary (4–6 paragraphs)
- Organize information into logical sections
- Focus on the most important and reliable facts
- Use clear, professional language
- Do NOT include citations yet — just the content

Summary:
""")
    chain = prompt | llm | StrOutputParser()
    return chain.invoke({
        "query": query,
        "raw_content": search_data.get("raw", "No data"),
        "quick_answer": search_data.get("answer", "N/A")
    })


# ── Agent 3: Critic Agent ─────────────────────────────────────────────────────
def critic_agent(query: str, summary: str, llm) -> str:
    """Critically evaluates the summary and identifies gaps, biases, or key additions."""
    prompt = ChatPromptTemplate.from_template("""
You are a critical analysis agent. Your role is to review a research summary and provide a rigorous critique.

Research Topic: {query}

Summary to Review:
{summary}

Your Task:
1. **Strengths** — What does this summary cover well?
2. **Gaps & Limitations** — What important aspects are missing or under-covered?
3. **Potential Biases** — Any one-sided or misleading claims?
4. **Key Additions** — What 2–3 critical points should be added to make this more complete?
5. **Quality Score** — Rate the summary from 1–10 and explain briefly.

Critique:
""")
    chain = prompt | llm | StrOutputParser()
    return chain.invoke({"query": query, "summary": summary})


# ── Agent 4: Report Writer Agent ──────────────────────────────────────────────
def report_writer_agent(query: str, summary: str, critique: str, sources: list, llm) -> str:
    """Compiles everything into a polished final research report."""
    sources_text = "\n".join([f"- {s['title']}: {s['url']}" for s in sources])
    prompt = ChatPromptTemplate.from_template("""
You are an expert report writer agent. Using the research summary and the critic's feedback, produce a polished, well-structured final research report.

Research Topic: {query}

Research Summary:
{summary}

Critic's Feedback:
{critique}

Sources Available:
{sources}

Instructions:
- Write a comprehensive final report that addresses the critic's feedback
- Use this structure:
  ## Executive Summary
  ## Key Findings
  ## Detailed Analysis
  ## Conclusions & Implications
  ## Limitations
- Integrate improvements suggested by the critic
- Be factual, well-reasoned, and professional
- Do NOT add fictional information — only expand on what exists

Final Report:
""")
    chain = prompt | llm | StrOutputParser()
    return chain.invoke({
        "query": query,
        "summary": summary,
        "critique": critique,
        "sources": sources_text
    })


# ══════════════════════════════════════════════════════════════════════════════
#  ORCHESTRATOR
# ══════════════════════════════════════════════════════════════════════════════

def run_research_pipeline(query: str, groq_key: str, tavily_key: str, status_container):
    """Run all 4 agents in sequence and stream results."""
    llm = get_llm(groq_key)
    results = {}

    # ── Agent 1 ────────────────────────────────────────────────────────────────
    with status_container:
        render_agent_card("🔍", "Search Agent", "Web Intelligence Gatherer",
                          "icon-search", "Searching the web for latest information...", "running")
    search_data = search_agent(query, tavily_key)
    results["search"] = search_data

    if not search_data["success"]:
        results["error"] = search_data.get("error", "Search failed")
        return results

    # ── Agent 2 ────────────────────────────────────────────────────────────────
    with status_container:
        render_agent_card("📝", "Summarizer Agent", "Research Synthesis Expert",
                          "icon-summary", "Condensing and organizing search results...", "running")
    summary = summarizer_agent(query, search_data, llm)
    results["summary"] = summary

    # ── Agent 3 ────────────────────────────────────────────────────────────────
    with status_container:
        render_agent_card("🧐", "Critic Agent", "Quality & Accuracy Reviewer",
                          "icon-critic", "Analyzing for gaps, biases, and improvements...", "running")
    critique = critic_agent(query, summary, llm)
    results["critique"] = critique

    # ── Agent 4 ────────────────────────────────────────────────────────────────
    with status_container:
        render_agent_card("✍️", "Report Writer Agent", "Professional Report Compiler",
                          "icon-writer", "Writing comprehensive final report...", "running")
    final_report = report_writer_agent(query, summary, critique, search_data["sources"], llm)
    results["final_report"] = final_report
    results["sources"] = search_data["sources"]

    return results


def render_agent_card(icon, name, role, icon_class, message, status):
    status_html = (
        '<span class="status-running">⚡ Running...</span>' if status == "running"
        else '<span class="status-done">✅ Complete</span>'
    )
    st.markdown(f"""
    <div class="agent-card">
        <div class="agent-header">
            <div class="agent-icon {icon_class}">{icon}</div>
            <div>
                <div class="agent-name">{name}</div>
                <div class="agent-role">{role}</div>
            </div>
            <div style="margin-left:auto">{status_html}</div>
        </div>
        <div class="agent-output">{message}</div>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("""
    <div style="padding: 10px 0 20px;">
        <div style="font-size:24px; font-weight:800; background: linear-gradient(135deg, #63b3ed, #9f7aea);
             -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;">
            🔬 Research Lab
        </div>
        <div style="font-size:12px; color:#7a9cc0; margin-top:4px;">Multi-Agent AI System</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### ⚙️ API Configuration")
    groq_key = st.text_input("🔑 Groq API Key", type="password", placeholder="gsk_...",
                              help="Free at console.groq.com")
    tavily_key = st.text_input("🌐 Tavily API Key", type="password", placeholder="tvly-...",
                                help="Free at tavily.com")

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    st.markdown("### 🤖 Active Agents")
    agents_info = [
        ("🔍", "Search Agent", "Tavily Web Search", "#3b82f6"),
        ("📝", "Summarizer", "LLaMA 3.3 70B", "#34d399"),
        ("🧐", "Critic", "LLaMA 3.3 70B", "#fb923c"),
        ("✍️", "Report Writer", "LLaMA 3.3 70B", "#a78bfa"),
    ]
    for icon, name, model, color in agents_info:
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid rgba(255,255,255,0.05);">
            <span style="font-size:18px">{icon}</span>
            <div>
                <div style="font-size:13px;font-weight:600;color:{color}">{name}</div>
                <div style="font-size:11px;color:#5a7a9a">{model}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    st.markdown("### 📋 Research History")
    if st.session_state.research_history:
        for i, h in enumerate(reversed(st.session_state.research_history[-5:])):
            st.markdown(f"""
            <div style="padding:8px 12px;background:rgba(99,179,237,0.05);border:1px solid rgba(99,179,237,0.1);
                 border-radius:8px;margin:4px 0;font-size:12px;color:#90cdf4;cursor:pointer;">
                📌 {h[:50]}{'...' if len(h)>50 else ''}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown('<div style="font-size:12px;color:#4a6a8a">No searches yet.</div>', unsafe_allow_html=True)

    if st.button("🗑️ Clear History", use_container_width=True):
        st.session_state.research_history = []
        st.session_state.current_results = None
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN PAGE
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("""
<div style="padding: 20px 0 10px;">
    <div class="hero-title">🔬 Multi-Agent Research Assistant</div>
    <div class="hero-subtitle">
        4 specialized AI agents collaborate to deliver comprehensive, fact-checked research reports
    </div>
</div>
""", unsafe_allow_html=True)

# Agent pipeline visualization
st.markdown("""
<div style="display:flex;align-items:center;justify-content:center;gap:8px;padding:20px 0 10px;flex-wrap:wrap;">
    <div style="text-align:center;padding:10px 18px;background:rgba(59,130,246,0.1);border:1px solid rgba(59,130,246,0.3);border-radius:12px;">
        <div style="font-size:20px">🔍</div>
        <div style="font-size:11px;color:#93c5fd;font-weight:600;margin-top:4px">SEARCH</div>
    </div>
    <div style="color:#4a6a8a;font-size:18px">→</div>
    <div style="text-align:center;padding:10px 18px;background:rgba(52,211,153,0.1);border:1px solid rgba(52,211,153,0.3);border-radius:12px;">
        <div style="font-size:20px">📝</div>
        <div style="font-size:11px;color:#6ee7b7;font-weight:600;margin-top:4px">SUMMARIZE</div>
    </div>
    <div style="color:#4a6a8a;font-size:18px">→</div>
    <div style="text-align:center;padding:10px 18px;background:rgba(251,146,60,0.1);border:1px solid rgba(251,146,60,0.3);border-radius:12px;">
        <div style="font-size:20px">🧐</div>
        <div style="font-size:11px;color:#fdba74;font-weight:600;margin-top:4px">CRITIQUE</div>
    </div>
    <div style="color:#4a6a8a;font-size:18px">→</div>
    <div style="text-align:center;padding:10px 18px;background:rgba(167,139,250,0.1);border:1px solid rgba(167,139,250,0.3);border-radius:12px;">
        <div style="font-size:20px">✍️</div>
        <div style="font-size:11px;color:#c4b5fd;font-weight:600;margin-top:4px">REPORT</div>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

# ── Search Input ───────────────────────────────────────────────────────────────
col1, col2 = st.columns([4, 1])
with col1:
    query = st.text_input(
        "Research Topic",
        placeholder="e.g. 'What are the latest breakthroughs in quantum computing in 2025?'",
        label_visibility="collapsed"
    )
with col2:
    run_btn = st.button("🚀 Research", use_container_width=True)

# Quick topic suggestions
st.markdown("""
<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:8px;">
    <span style="font-size:12px;color:#4a6a8a;padding-top:2px">Try:</span>
""", unsafe_allow_html=True)

suggestions = [
    "AI Agents in 2025", "Quantum Computing breakthroughs",
    "Renewable energy trends", "State of Large Language Models"
]
suggestion_cols = st.columns(len(suggestions))
for i, (col, sug) in enumerate(zip(suggestion_cols, suggestions)):
    with col:
        if st.button(f"💡 {sug}", key=f"sug_{i}", use_container_width=True):
            query = sug
            run_btn = True

# ── API Key Validation ─────────────────────────────────────────────────────────
if run_btn and query:
    if not groq_key:
        st.markdown('<div class="error-box">⚠️ Please enter your <b>Groq API Key</b> in the sidebar. Get one free at <a href="https://console.groq.com" style="color:#93c5fd">console.groq.com</a></div>', unsafe_allow_html=True)
        st.stop()
    if not tavily_key:
        st.markdown('<div class="error-box">⚠️ Please enter your <b>Tavily API Key</b> in the sidebar. Get one free at <a href="https://tavily.com" style="color:#93c5fd">tavily.com</a></div>', unsafe_allow_html=True)
        st.stop()

    # Add to history
    if query not in st.session_state.research_history:
        st.session_state.research_history.append(query)

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div style="font-size:22px;font-weight:700;color:#e0e6f0;margin-bottom:16px;">
        🔬 Researching: <span style="color:#93c5fd">"{query}"</span>
    </div>
    """, unsafe_allow_html=True)

    # ── Pipeline Execution ─────────────────────────────────────────────────────
    agent_col, _ = st.columns([1, 0.001])
    status_ph = agent_col.empty()

    results = {}

    try:
        llm = get_llm(groq_key)

        # Agent 1 — Search
        with status_ph.container():
            render_agent_card("🔍", "Search Agent", "Web Intelligence Gatherer",
                              "icon-search", "Scanning the web for latest information...", "running")
        search_data = search_agent(query, tavily_key)

        if not search_data["success"]:
            st.markdown(f'<div class="error-box">❌ Search failed: {search_data.get("error")}<br>Please check your Tavily API key.</div>', unsafe_allow_html=True)
            st.stop()

        with status_ph.container():
            render_agent_card("🔍", "Search Agent", "Web Intelligence Gatherer",
                              "icon-search",
                              f"✅ Found {len(search_data['sources'])} sources.\n\n" +
                              "\n".join([f"• {s['title']}" for s in search_data['sources'][:4]]),
                              "done")

        # Agent 2 — Summarizer
        summary_ph = st.empty()
        with summary_ph.container():
            render_agent_card("📝", "Summarizer Agent", "Research Synthesis Expert",
                              "icon-summary", "Condensing and organizing all retrieved information...", "running")
        summary = summarizer_agent(query, search_data, llm)
        with summary_ph.container():
            render_agent_card("📝", "Summarizer Agent", "Research Synthesis Expert",
                              "icon-summary", summary, "done")

        # Agent 3 — Critic
        critic_ph = st.empty()
        with critic_ph.container():
            render_agent_card("🧐", "Critic Agent", "Quality & Accuracy Reviewer",
                              "icon-critic", "Analyzing summary for gaps, biases, and missing insights...", "running")
        critique = critic_agent(query, summary, llm)
        with critic_ph.container():
            render_agent_card("🧐", "Critic Agent", "Quality & Accuracy Reviewer",
                              "icon-critic", critique, "done")

        # Agent 4 — Report Writer
        report_ph = st.empty()
        with report_ph.container():
            render_agent_card("✍️", "Report Writer Agent", "Professional Report Compiler",
                              "icon-writer", "Compiling everything into a polished final report...", "running")
        final_report = report_writer_agent(query, summary, critique, search_data["sources"], llm)
        with report_ph.container():
            render_agent_card("✍️", "Report Writer Agent", "Professional Report Compiler",
                              "icon-writer", "✅ Report compiled successfully.", "done")

        # ── Final Report ───────────────────────────────────────────────────────
        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="final-report">
            <div class="report-title">📄 Final Research Report</div>
        """, unsafe_allow_html=True)
        st.markdown(final_report)

        # Sources
        if search_data["sources"]:
            st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
            st.markdown('<div style="font-size:14px;font-weight:600;color:#7a9cc0;margin-bottom:10px">📎 Sources</div>', unsafe_allow_html=True)
            sources_html = "".join([
                f'<a href="{s["url"]}" target="_blank" class="source-pill">🔗 {s["title"][:35]}{"..." if len(s["title"])>35 else ""}</a>'
                for s in search_data["sources"]
            ])
            st.markdown(sources_html, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # Download button
        st.markdown('<div style="margin-top:16px"></div>', unsafe_allow_html=True)
        full_report_text = f"""MULTI-AGENT RESEARCH REPORT
============================
Topic: {query}

SUMMARY:
{summary}

CRITIQUE:
{critique}

FINAL REPORT:
{final_report}

SOURCES:
""" + "\n".join([f"- {s['title']}: {s['url']}" for s in search_data["sources"]])

        st.download_button(
            label="⬇️ Download Full Report (.txt)",
            data=full_report_text,
            file_name=f"research_{query[:30].replace(' ','_')}.txt",
            mime="text/plain",
            use_container_width=False
        )

        st.session_state.current_results = {
            "query": query, "summary": summary,
            "critique": critique, "final_report": final_report,
            "sources": search_data["sources"]
        }

    except Exception as e:
        st.markdown(f'<div class="error-box">❌ An error occurred: <b>{str(e)}</b><br>Please verify your API keys and try again.</div>', unsafe_allow_html=True)

elif not query and run_btn:
    st.warning("Please enter a research topic above.")

# ── Empty state ────────────────────────────────────────────────────────────────
else:
    st.markdown("""
    <div style="text-align:center;padding:60px 20px;color:#4a6a8a;">
        <div style="font-size:64px;margin-bottom:20px">🔬</div>
        <div style="font-size:20px;font-weight:600;color:#6a8aaa;margin-bottom:8px">Ready to Research</div>
        <div style="font-size:14px;line-height:1.6">
            Enter any topic above and let 4 specialized AI agents<br>
            collaborate to deliver a comprehensive research report.
        </div>
    </div>
    """, unsafe_allow_html=True)
