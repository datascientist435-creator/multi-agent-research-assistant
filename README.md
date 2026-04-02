# 🔬 Multi-Agent Research Assistant

An AI-powered research system where **4 specialized agents collaborate** to deliver comprehensive, fact-checked research reports on any topic.

## 🤖 Agent Architecture

```
User Query
    │
    ▼
┌─────────────────┐
│  🔍 Search Agent  │  ← Tavily Web Search API (real-time web data)
└────────┬────────┘
         │
         ▼
┌──────────────────────┐
│  📝 Summarizer Agent  │  ← LLaMA 3.3 70B (via Groq)
└────────┬─────────────┘
         │
         ▼
┌────────────────────┐
│  🧐 Critic Agent    │  ← LLaMA 3.3 70B (identifies gaps & biases)
└────────┬───────────┘
         │
         ▼
┌──────────────────────────┐
│  ✍️ Report Writer Agent   │  ← LLaMA 3.3 70B (final polished report)
└──────────────────────────┘
```

## ✨ Features

- **4 Specialized Agents** — Each with a distinct role and expertise
- **Real-Time Web Search** — Powered by Tavily's advanced search API
- **Structured Report Output** — Executive Summary, Key Findings, Analysis, Conclusions
- **Critic Loop** — Quality assurance agent improves report accuracy
- **Downloadable Reports** — Export full research as `.txt`
- **Beautiful Dark UI** — Premium glassmorphic design
- **Research History** — Sidebar tracks past queries

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Frontend | Streamlit |
| LLM | LLaMA 3.3 70B via Groq (Free) |
| Web Search | Tavily Search API (Free) |
| Agent Framework | LangChain |
| Language | Python 3.9+ |

## 🚀 Getting Started

### 1. Get Free API Keys
- **Groq API Key** → [console.groq.com](https://console.groq.com) (free)
- **Tavily API Key** → [tavily.com](https://tavily.com) (free tier: 1000 searches/month)

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the App
```bash
streamlit run app.py
```

### 4. Use It
1. Enter Groq & Tavily API keys in the sidebar
2. Type any research topic
3. Click **🚀 Research**
4. Watch 4 agents collaborate in real-time!

## 📋 Example Research Topics

- *"What are the latest breakthroughs in quantum computing in 2025?"*
- *"Explain the current state of AI Agent frameworks"*
- *"What is the future of renewable energy storage?"*
- *"How is generative AI transforming healthcare?"*

## 🏗️ How Each Agent Works

The system follows a **sequential multi-agent pipeline** — each agent receives the output of the previous one as its input, building progressively richer knowledge at every step.

---

### 🔍 Agent 1 — Search Agent
**Role:** Web Intelligence Gatherer  
**Tool Used:** Tavily Search API  
**Model:** No LLM — purely a search tool wrapper

**What it does:**
- Takes the user's research query and sends it to Tavily's real-time web search API
- Uses `search_depth=advanced` to retrieve deep, high-quality results (not just headlines)
- Fetches up to **5 relevant web pages** with full content snippets
- Also retrieves a **Tavily quick-answer** — a one-line AI-generated answer based on top results
- Returns structured data: source titles, URLs, and full text snippets

**Why it matters:**  
Unlike standard LLMs that have a training cutoff, this agent provides **live, up-to-date information** from the internet. This makes the research accurate and current.

**Example Output:**  
> *Found 5 sources: MIT Tech Review, Nature.com, ArXiv, TechCrunch, Wikipedia — with full content snippets from each.*

---

### 📝 Agent 2 — Summarizer Agent
**Role:** Research Synthesis Expert  
**Tool Used:** LLaMA 3.3 70B via Groq  
**Input:** Raw search snippets + Tavily quick answer  

**What it does:**
- Receives all the raw, unstructured text from 5 different web sources
- Uses a carefully crafted prompt to instruct LLaMA to **synthesize** this into a coherent narrative
- Produces a **4–6 paragraph structured summary** organized into logical sections
- Focuses only on factual, important information — removing noise and repetition
- Writes in clear, professional language suitable for a research report

**Why it matters:**  
Raw search results are messy, repetitive, and hard to read. This agent acts like a **professional research assistant** who reads everything and distills it into what truly matters.

**Example Output:**  
> *"Quantum computing has seen three major breakthroughs in 2025. IBM's 1000-qubit processor achieved error rates below 0.1%, while Google's Willow chip demonstrated..."*

---

### 🧐 Agent 3 — Critic Agent
**Role:** Quality & Accuracy Reviewer  
**Tool Used:** LLaMA 3.3 70B via Groq  
**Input:** Research topic + the Summarizer's output  

**What it does:**
- Acts as an **independent reviewer** — critically reads the summary without bias
- Evaluates it across 5 dimensions:
  1. **Strengths** — what the summary covers well
  2. **Gaps & Limitations** — what important information is missing
  3. **Potential Biases** — any one-sided or misleading claims
  4. **Key Additions** — 2–3 critical points that must be added
  5. **Quality Score** — rates the summary from 1–10 with justification
- Does NOT rewrite anything — only provides structured critique and recommendations

**Why it matters:**  
This is what separates a multi-agent system from a single LLM call. The Critic catches mistakes, missing perspectives, and shallow coverage that the Summarizer might miss — acting as a **built-in quality gate**.

**Example Output:**  
> *"Quality Score: 7/10. Strengths: Good coverage of hardware progress. Gap: No mention of quantum error correction challenges. Bias: Over-represents IBM, under-represents Chinese quantum programs. Addition needed: Real-world application timelines."*

---

### ✍️ Agent 4 — Report Writer Agent
**Role:** Professional Report Compiler  
**Tool Used:** LLaMA 3.3 70B via Groq  
**Input:** Research topic + Summary + Critic's feedback + Source URLs  

**What it does:**
- Receives the summary AND the critic's feedback together
- Integrates the critic's suggested improvements into a **polished, upgraded final report**
- Writes the report in a structured professional format with these sections:
  - **Executive Summary** — 3–4 sentence overview
  - **Key Findings** — bullet-pointed most important discoveries
  - **Detailed Analysis** — in-depth exploration of each finding
  - **Conclusions & Implications** — what this means for the future
  - **Limitations** — honest acknowledgment of what the research couldn't cover
- Adds source references at the end for credibility

**Why it matters:**  
This agent delivers the **final polished output** that no single LLM call could produce alone. It combines real data, synthesized knowledge, and critical review — mimicking how a human research team would collaborate.

**Example Output:**  
> *"## Executive Summary — Quantum computing entered a pivotal phase in 2025, with hardware advances by IBM and Google bringing practical quantum advantage within a 3–5 year horizon..."*

## 📁 Project Structure

```
Multi_Agent_Research_Assistant/
│
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## 💼 Portfolio Notes

This project demonstrates:
- **Multi-Agent Orchestration** — Sequential agent pipeline design
- **Tool Use / Function Calling** — Web search tool integration
- **LLM Chaining** — LangChain prompt templates and output parsing
- **Agentic Architecture** — Decomposing complex tasks into specialized roles
- **Full-Stack AI** — End-to-end from UI to backend to LLM

---
*Built with LangChain • Groq • Tavily • Streamlit*
