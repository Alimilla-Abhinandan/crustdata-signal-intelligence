# Crustdata Competitor Signal Intelligence System

An automated Growth Engineering pipeline built in Python to programmatically extract competitor job signals, analyze customer sentiment/friction points, validate lead data, and generate high-agency cold outreach sequences.

## 🚀 Key Advantages & Features
- **BeautifulSoup Parser**: Scrapes job listings or live web HTML feeds for mentions of major competitors (ZoomInfo, Apollo, and Clearbit).
- **Pydantic Validation**: Standardizes lead schemas and guarantees structure validation before dispatching to CRM or email pipelines.
- **Sentiment Scoring Engine**: Flags leads dynamically:
  - **Displacement**: Triggers on pain indicators (like stale data, limits, inaccuracies) with high confidence scores (8-10).
  - **Enrichment**: Standard competitive software mentions scored at moderate warmth levels.
- **High-Agency Outreach Generator**: Drafts highly-targeted cold emails highlighting Crustdata’s live, real-time public registry API advantage.
- **Rich Console Instrumentation**: Outputs real-time logging, interactive lead tables, and formatted email copy panels directly to the CLI interface.

---

## 🛠️ Stack & Libraries
- **Language**: Python 3.9+
- **Key Modules**:
  - `beautifulsoup4` — HTML parsing & crawling
  - `pydantic` — Structured schema & type checking
  - `requests` — HTTP signal fetching
  - `rich` — Terminal component visualization

---

## ⚙️ Installation & Run

1. **Activate Environment & Install Dependencies**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Execute Scraper and Email Draft Pipeline**:
   ```bash
   python app.py
   ```

---

## 👤 Projects & Growth Capabilities
Developed as a high-impact pipeline automation demonstration for Crustdata to showcase GTM engineering skills, automated scraping, schema design, and terminal interface design.
