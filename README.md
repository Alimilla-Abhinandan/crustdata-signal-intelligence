# Crustdata Competitor Signal Intelligence System

A Growth Engineering pipeline built on Crustdata's live **Job Search API**. Identifies companies actively hiring for GTM/sales roles whose job descriptions mention ZoomInfo, Apollo, or Clearbit — scores each lead as **Displacement** (pain signals like "frustrated," "stale," "gaps") or **Active Customer** (confirmed competitor usage), deduplicates by company + competitor, ranks by confidence, and generates tailored cold outreach for each qualified lead.

Runs end-to-end against Crustdata's production `job_search` endpoint — no scraping, no mock data.

## 🚀 Key Features

- **Live Crustdata API Integration**: Queries the `job_search` endpoint directly for real-time job postings mentioning tracked competitors.
- **Pydantic Validation**: Standardizes lead schemas and guarantees structure validation before dispatching to CRM or email pipelines.
- **Two-Tier Signal Scoring**:
  - **Displacement**: High-pain leads where the posting mentions friction, limitations, or dissatisfaction with a competitor's data (score 8–10).
  - **Active Customer**: Confirmed competitor usage without explicit pain language — a warmer-than-cold lead (score 6).
- **Deduplication + Ranking**: Collapses repeat postings from the same company/competitor pair down to the single highest-confidence signal, then sorts strongest leads first.
- **High-Agency Outreach Generator**: Drafts targeted cold emails per lead, tailored to Displacement vs. Active Customer framing and highlighting Crustdata's real-time API advantage.
- **Rich Console Instrumentation**: Real-time logging, interactive lead tables, and formatted email panels directly in the terminal.

## 🛠️ Stack & Libraries

- **Language**: Python 3.9+
- **Key Modules**:
  - `requests` — Crustdata API integration
  - `pydantic` — Structured schema & type checking
  - `rich` — Terminal component visualization
  - `python-dotenv` — Environment-based API key management

## ⚙️ Installation & Run

1. **Set up your environment**:
```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
```

2. **Add your Crustdata API key** — create a `.env` file in the project root:
CRUSTDATA_API_KEY=your_key_here

3. **Run the pipeline**:
```bash
   python app.py
```

## 👤 About This Project

Built as a hands-on demonstration of GTM engineering skills — live API integration, lead scoring logic, deduplication, and automated outreach generation — using Crustdata's own data infrastructure.
