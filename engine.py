import logging
import requests
from bs4 import BeautifulSoup
from typing import List, Optional
from pydantic import BaseModel, Field

# Setup production logger
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(name)s - %(message)s")
logger = logging.getLogger("SignalScoutEngine")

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
    campaign_category: str = Field(..., description="'Displacement' (high pain) or 'Enrichment' (standard reference)")

class SignalScoutEngine:
    def __init__(self):
        self.competitors = ["ZoomInfo", "Apollo", "Clearbit"]
        # Core keywords suggesting technical friction, limitations, or general unhappiness
        self.displacement_keywords = ["frustrated", "gaps", "accuracy", "limitation", "stale", "limits", "unhappy"]
        
        # Simulated live HTML stream for robust execution out of the box
        self.mock_html = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <title>Mock Job Board Pipeline - Stream 2026</title>
        </head>
        <body>
            <main class="pipeline-container">
                <section class="job-list">
                    <article class="job-card" data-id="101">
                        <header>
                            <h2 class="job-title">Senior Growth Lead, Outbound Sales</h2>
                            <div class="company">SaaSify Inc.</div>
                        </header>
                        <p class="description">
                            We are expanding our GTM team. Currently, the team uses ZoomInfo to pull accounts, but we are extremely frustrated by their data accuracy gaps and stale phone numbers. You will help us optimize this or transition to a premium real-time data source.
                        </p>
                    </article>
                    <article class="job-card" data-id="102">
                        <header>
                            <h2 class="job-title">Director of Sales Development</h2>
                            <div class="company">DataFlow AI</div>
                        </header>
                        <p class="description">
                            Join our scaling team. We use Apollo for outbound sequencing, lead lists, and routine data enrichments. You will be responsible for orchestrating campaigns across SDR groups.
                        </p>
                    </article>
                    <article class="job-card" data-id="103">
                        <header>
                            <h2 class="job-title">Head of Marketing Operations</h2>
                            <div class="company">CloudScale Systems</div>
                        </header>
                        <p class="description">
                            We are experiencing scaling hurdles. Our team relies on Clearbit, but we face a major API rate limitation and coverage gaps in APAC. We need a real-time data API that ensures accuracy.
                        </p>
                    </article>
                    <article class="job-card" data-id="104">
                        <header>
                            <h2 class="job-title">Enterprise Account Executive</h2>
                            <div class="company">Apex Financial</div>
                        </header>
                        <p class="description">
                            We use Salesforce and ZoomInfo daily to manage pipeline and target mid-market accounts. Seeking high performers who can drive large enterprise contracts.
                        </p>
                    </article>
                </section>
            </main>
        </body>
        </html>
        """

    def fetch_live_signals(self, url: Optional[str] = None) -> str:
        """
        Fetches job page HTML/content from a live URL using requests.
        If no URL is passed or if the request fails, it falls back to the simulated HTML stream safely.
        """
        if not url:
            logger.info("No URL supplied. Fetching simulated live job board stream.")
            return self.mock_html

        logger.info(f"Connecting to live competitor signals source: {url}")
        try:
            # Set headers to look like a standard web client and prevent blocklists
            headers = {
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8"
            }
            # Execute HTTP GET with strict timeout
            response = requests.get(url, headers=headers, timeout=12)
            response.raise_for_status()
            logger.info("Successfully fetched live job signals payload.")
            return response.text
        except Exception as e:
            logger.warning(f"HTTP request failed for {url} ({e}). Falling back to local mock HTML pipeline stream safely.")
            return self.mock_html

    def analyze_signals(self, html_content: str) -> List[CompetitorSignal]:
        """
        Parses live HTML using BeautifulSoup, detects potential targets by matching competitor profiles,
        scores them based on specific pain keywords, and validates all entities using Pydantic.
        """
        parsed_signals = []
        try:
            soup = BeautifulSoup(html_content, "html.parser")
            
            # Look for job article containers
            job_cards = soup.find_all(class_="job-card")
            if not job_cards:
                # Try standard article or div tags if classes differ
                job_cards = soup.find_all(["article", "div"])

            for idx, card in enumerate(job_cards):
                # Class / Tag selector extraction
                title_node = card.find(class_="job-title") or card.find("h2") or card.find("h3")
                company_node = card.find(class_="company") or card.find("div", class_="company") or card.find("span")
                desc_node = card.find(class_="description") or card.find("p")

                if not (title_node and company_node and desc_node):
                    continue

                title = title_node.get_text(strip=True)
                company = company_node.get_text(strip=True)
                description = desc_node.get_text(strip=True)

                # Skip outer wrappers that might match all divs but contain no real content
                if len(description) < 20 or company == title:
                    continue

                # Match competitor name references
                for competitor in self.competitors:
                    if competitor.lower() in description.lower():
                        # Extract the key sentiment markers
                        detected_kws = [
                            kw for kw in self.displacement_keywords 
                            if kw.lower() in description.lower()
                        ]

                        # Scoping & scoring logic
                        if detected_kws:
                            campaign_category = "Displacement"
                            # Calculate score between 8 and 10 based on how many keywords detected
                            confidence_score = min(8 + len(detected_kws) - 1, 10)
                        else:
                            campaign_category = "Enrichment"
                            confidence_score = 5

                        try:
                            # Pydantic validation guarantees schema reliability
                            signal = CompetitorSignal(
                                company_name=company,
                                job_title=title,
                                competitor=competitor,
                                snippet=description,
                                sentiment_keywords=detected_kws,
                                confidence_score=confidence_score,
                                campaign_category=campaign_category
                            )
                            parsed_signals.append(signal)
                            logger.info(f"Discovered matching signal: {company} is a targets lead ({campaign_category})")
                        except Exception as pydantic_err:
                            logger.error(f"Pydantic Validation failed for card {idx}: {pydantic_err}")

        except Exception as e:
            logger.critical(f"Analysis engine failed to process HTML signals: {e}", exc_info=True)

        return parsed_signals