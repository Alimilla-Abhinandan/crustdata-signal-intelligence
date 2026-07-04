import sys
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.theme import Theme

# Import the engine and model
from engine import SignalScoutEngine, CompetitorSignal

# Custom theme for professional high-contrast dark-mode terminal layout
custom_theme = Theme({
    "info": "bold cyan",
    "warning": "bold yellow",
    "error": "bold red",
    "success": "bold green",
    "brand": "bold magenta",
})

console = Console(theme=custom_theme)

def generate_outreach_email(target: CompetitorSignal) -> str:
    """
    Generates a high-agency, crisp cold outreach email based on the competitor signals
    and campaign categories. Leads with the specific competitor signal and pitching 
    Crustdata's real-time API advantage.
    """
    company = target.company_name
    role = target.job_title
    competitor = target.competitor
    sentiment_list = target.sentiment_keywords
    
    if target.campaign_category == "Displacement":
        # High pain lead targeting competitor friction/gaps
        key_pains = f"'{sentiment_list[0]}'" if len(sentiment_list) == 1 else f"'{sentiment_list[0]}' and '{sentiment_list[1]}'"
        subject = f"re: solving {competitor} data accuracy gaps at {company}?"
        body = (
            f"Hi team at {company},\n\n"
            f"I saw you are hiring for a {role} and caught that you're utilizing "
            f"{competitor}—but also looking to address some accuracy {key_pains}. "
            f"Stale contact data and API limits are a bottleneck for high-performance GTM teams.\n\n"
            f"This is exactly why we built Crustdata. Unlike standard databases (like {competitor}) "
            f"which rely on cached, scrape-and-store pipelines that decay, Crustdata pulls "
            f"data in real-time straight from live public registries (LinkedIn, GitHub, company websites) "
            f"via API. We deliver 100% active, live company profiles and verified contact info.\n\n"
            f"Would you be open to comparing a sample API query against {competitor}'s data this week?\n\n"
            f"Best,\n"
            f"Growth Engineer, Crustdata"
        )
    else:
        # Standard enrichment lead
        subject = f"real-time data pipeline for {company}'s outbound setup"
        body = (
            f"Hi team at {company},\n\n"
            f"I saw the opening for a {role} indicating that your team is running "
            f"outreach sequences using {competitor}.\n\n"
            f"While {competitor} is great for standard lists, high-growth teams utilize "
            f"Crustdata's real-time API to enrich and clean records the instant they run a campaign. "
            f"We query live online signals (like real-time title changes and website updates) "
            f"on-the-fly, ensuring your pipeline never hits dead ends.\n\n"
            f"Could I drop you a sample payload schema to see how it fits into your {competitor} setup?\n\n"
            f"Best,\n"
            f"Growth Engineer, Crustdata"
        )
        
    return f"Subject: {subject}\n\n{body}"

def main():
    console.print(Panel(
        "[brand]CRUSTDATA COMPETITOR SIGNAL INTELLIGENCE SYSTEM[/brand]\n"
        "[italic]Growth Engineering Pipeline - Mined Leads & High-Agency Outreach Engine[/italic]",
        border_style="magenta"
    ))
    
    # Initialize engine
    scout = SignalScoutEngine()
    
    # Run fetch_live_signals (falls back to mock pipeline internally if URL is empty or fails)
    console.print("\n[info][*] Activating scraper and fetching job board signals...[/info]")
    html_corpus = scout.fetch_live_signals()
    
    # Analyze raw content
    console.print("[info][*] Processing HTML, executing competitors keywords evaluation and validation...[/info]")
    targets = scout.analyze_signals(html_corpus)
    
    if not targets:
        console.print("[warning][!] No matching competitor signals detected.[/warning]")
        sys.exit(0)
        
    # Render rich tabular view of all mined leads
    table = Table(title="Qualified Outreach Targets", show_header=True, header_style="bold magenta")
    table.add_column("Company", style="bold white", width=18)
    table.add_column("Hiring For (Role)", style="cyan", width=26)
    table.add_column("Competitor", style="yellow", width=12)
    table.add_column("Category", style="bold red" )
    table.add_column("Sentiment Keywords", style="italic blue")
    table.add_column("Score", style="bold green", justify="right")
    
    for lead in targets:
        kws_str = ", ".join(lead.sentiment_keywords) if lead.sentiment_keywords else "N/A"
        category_style = "bold red" if lead.campaign_category == "Displacement" else "bold green"
        table.add_row(
            lead.company_name,
            lead.job_title,
            lead.competitor,
            f"[{category_style}]{lead.campaign_category}[/{category_style}]",
            kws_str,
            f"{lead.confidence_score}/10"
        )
        
    console.print("\n")
    console.print(table)
    console.print("\n")
    
    # Generate and print high-agency personalization drafts
    console.print("[info][*] Generating cold outreach sequences...[/info]\n")
    
    for idx, lead in enumerate(targets, 1):
        email_str = generate_outreach_email(lead)
        lead_color = "red" if lead.campaign_category == "Displacement" else "green"
        
        console.print(Panel(
            email_str,
            title=f"[cyan]Target #{idx}: {lead.company_name} ({lead.competitor} - {lead.campaign_category})[/cyan]",
            border_style=lead_color,
            subtitle=f"[bold]Score: {lead.confidence_score}/10[/bold]",
            subtitle_align="right"
        ))
        console.print("\n")

if __name__ == "__main__":
    main()