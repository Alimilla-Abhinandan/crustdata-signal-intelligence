import os
import logging
import requests
from typing import List
from pydantic import BaseModel
from pydantic import Field
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("SignalScoutEngine")

CRUSTDATA_API_KEY = os.environ.get("CRUSTDATA_API_KEY")
API_VERSION = "2025-11-01"
JOB_SEARCH_ENDPOINT = "https://api.crustdata.com/job/search"

BASE_HEADERS = {
    "Authorization": f"Bearer {CRUSTDATA_API_KEY}",
    "Content-Type": "application/json",
    "x-api-version": API_VERSION,
}

# Fields confirmed from Atlas's Output Fields tab and cURL export
REQUEST_FIELDS = [
    "crustdata_job_id",
    "job_details.title",
    "job_details.url",
    "company.basic_info.name",
    "company.basic_info.primary_domain",
    "location.raw",
    "metadata.date_added",
    "content.description",
]


def _get_nested(d: dict, dotted_key: str, default=None):
    """Safely reads a nested value from a dict using a dotted path like 'job_details.title'."""
    keys = dotted_key.split(".")
    current = d
    for k in keys:
        if isinstance(current, dict) and k in current:
            current = current[k]
        else:
            return default
    return current


class CompetitorSignal(BaseModel):
    """
    Pydantic model representing a structured lead opportunity mined from competitor signals.
    """
    company_name: str = Field(..., min_length=1, description="Target company using the competitor product")
    job_title: str = Field(..., min_length=1, description="Hiring role details")
    competitor: str = Field(..., description="Target competitor mentioned (e.g. ZoomInfo, Apollo, Clearbit)")
    snippet: str = Field(..., description="Context snippet containing the keyword trigger")
    sentiment_keywords: List[str] = Field(default_factory=list, description="Keywords identifying user unhappiness or stack specifics")
    confidence_score: int = Field(..., ge=1, le=10, description="Lead confidence score (1-10)")
    campaign_category: str = Field(..., description="'Displacement' (high pain) or 'Active Customer' (confirmed competitor user)")
    job_url: str = Field(default="", description="Direct link to the job posting")
    company_domain: str = Field(default="", description="Company's primary domain")


class SignalScoutEngine:
    def __init__(self):
        self.competitors = ["ZoomInfo", "Apollo", "Clearbit"]
        self.displacement_keywords = ["frustrated", "gaps", "accuracy", "limitation", "stale", "limits", "unhappy"]

    def fetch_crustdata_job_signals(self, limit: int = 100) -> list:
        """
        Calls Crustdata's Job Search API for postings mentioning any of the tracked
        competitors in the job description. Returns raw job entries as dicts.
        """
        if not CRUSTDATA_API_KEY:
            logger.warning("No CRUSTDATA_API_KEY found in .env — cannot fetch live signals.")
            return []

        payload = {
            "filters": {
                "op": "or",
                "conditions": [
                    {"field": "content.description", "type": "[.]", "value": c}
                    for c in self.competitors
                ],
            },
            "fields": REQUEST_FIELDS,
            "limit": limit,
        }

        try:
            logger.info(f"Querying Crustdata Job Search API for: {', '.join(self.competitors)}")
            response = requests.post(
                JOB_SEARCH_ENDPOINT, headers=BASE_HEADERS, json=payload, timeout=20
            )
            response.raise_for_status()
            data = response.json()

            jobs = data.get("job_listings", [])
            logger.info(f"Fetched {len(jobs)} live job listings from Crustdata.")
            return jobs

        except Exception as e:
            logger.error(f"Crustdata API call failed: {e}")
            return []

    def analyze_signals(self, job_entries: list) -> List[CompetitorSignal]:
        """
        Parses raw Crustdata job entries (nested JSON), detects which tracked competitor
        is mentioned, scores them based on pain keywords vs. confirmed usage, and
        validates via Pydantic.
        """
        parsed_signals = []

        for entry in job_entries:
            title = _get_nested(entry, "job_details.title", "Unknown Role")
            job_url = _get_nested(entry, "job_details.url", "")
            company = _get_nested(entry, "company.basic_info.name", "Unknown")
            domain = _get_nested(entry, "company.basic_info.primary_domain", "")
            description = _get_nested(entry, "content.description", "") or ""

            if not description:
                continue

            for competitor in self.competitors:
                if competitor.lower() not in description.lower():
                    continue

                detected_kws = [
                    kw for kw in self.displacement_keywords
                    if kw.lower() in description.lower()
                ]

                if detected_kws:
                    campaign_category = "Displacement"
                    confidence_score = min(8 + len(detected_kws) - 1, 10)
                else:
                    campaign_category = "Active Customer"
                    confidence_score = 6

                try:
                    signal = CompetitorSignal(
                        company_name=company,
                        job_title=title,
                        competitor=competitor,
                        snippet=description[:300],
                        sentiment_keywords=detected_kws,
                        confidence_score=confidence_score,
                        campaign_category=campaign_category,
                        job_url=job_url,
                        company_domain=domain,
                    )
                    parsed_signals.append(signal)
                    logger.info(f"Signal found: {company} ({competitor}, {campaign_category})")
                except Exception as pydantic_err:
                    logger.error(f"Validation failed for entry {entry}: {pydantic_err}")

        return parsed_signals

    def run(self, limit: int = 100) -> List[CompetitorSignal]:
        """
        Orchestrates the full pipeline: fetch live job signals, score and validate them,
        then dedupe by (company, competitor) pair — keeping only the highest-confidence
        signal per pair — and sort by confidence score, strongest leads first.
        """
        job_entries = self.fetch_crustdata_job_signals(limit=limit)
        all_signals = self.analyze_signals(job_entries)

        # Dedupe: keep the highest-confidence signal per (company, competitor) pair
        best_by_key = {}
        for signal in all_signals:
            key = (signal.company_name, signal.competitor)
            if key not in best_by_key or signal.confidence_score > best_by_key[key].confidence_score:
                best_by_key[key] = signal

        # Sort by confidence score, strongest leads first
        return sorted(best_by_key.values(), key=lambda s: s.confidence_score, reverse=True)