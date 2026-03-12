#!/usr/bin/env python3
# ─────────────────────────────────────────────────────────────────────────────
# main.py — Lead Finder MVP
# Run: python main.py
# ─────────────────────────────────────────────────────────────────────────────

import os
import sys
import pandas as pd
from datetime import datetime, timezone
from dotenv import load_dotenv
from colorama import Fore, Style, init
from tabulate import tabulate

from config import SOURCES, OUTPUT_CSV, SCORE_HOT, SCORE_WARM, LOOKBACK_DAYS
from scorer import score_lead, generate_outreach_hook
from scrapers import (
    fetch_reddit_leads,
    fetch_producthunt_leads,
    fetch_indiehackers_leads,
    fetch_twitter_leads,
    fetch_linkedin_leads,
)

# ── Init ──────────────────────────────────────────────────────────────────────
load_dotenv()
init(autoreset=True)
os.makedirs("output", exist_ok=True)
os.makedirs("data",   exist_ok=True)


def print_banner():
    print(f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════╗
║          🚀 LEAD FINDER MVP — Demo Sprint              ║
║          Finds founders actively building & launching  ║
╚══════════════════════════════════════════════════════╝{Style.RESET_ALL}
""")


def fetch_all_leads() -> list[dict]:
    """Run all enabled scrapers and combine results."""
    all_leads = []

    print(f"{Fore.CYAN}━━━ Fetching leads from all sources ━━━{Style.RESET_ALL}\n")

    if SOURCES.get("reddit"):
        all_leads.extend(fetch_reddit_leads())

    if SOURCES.get("product_hunt"):
        all_leads.extend(fetch_producthunt_leads())

    if SOURCES.get("indiehackers"):
        all_leads.extend(fetch_indiehackers_leads())

    if SOURCES.get("twitter"):
        all_leads.extend(fetch_twitter_leads())

    if SOURCES.get("linkedin"):
        all_leads.extend(fetch_linkedin_leads())

    print(f"\n{Fore.CYAN}━━━ Total raw leads collected: {len(all_leads)} ━━━{Style.RESET_ALL}\n")
    return all_leads


def score_all_leads(raw_leads: list[dict]) -> list[dict]:
    """Score every lead and filter out too-old and skipped ones."""
    scored = []

    for lead in raw_leads:
        post_text = lead.get("post_text", "")
        post_date = lead.get("post_date")

        result = score_lead(post_text, post_date)

        # Skip disqualified and zero-score leads
        if result["disqualified"] or result["score"] == 0:
            continue

        # Skip leads older than LOOKBACK_DAYS
        if result["urgency"] == 0:
            continue

        scored.append({
            "priority":          result["priority"],
            "final_score":       result["score"],
            "raw_keyword_score": result["raw_score"],
            "urgency":           result["urgency"],
            "name":              lead.get("name", "Unknown"),
            "role":              lead.get("role", ""),
            "project":           lead.get("project", ""),
            "source":            lead.get("source", ""),
            "post_text":         lead.get("post_text", "")[:300],
            "keywords_matched":  " | ".join(result["keywords"][:5]),
            "profile_url":       lead.get("profile_url", ""),
            "post_url":          lead.get("post_url", ""),
            "post_date":         lead.get("post_date").strftime("%Y-%m-%d %H:%M") if lead.get("post_date") else "",
            "status":            "New",
            "outreach_message":  "",
            "notes":             "",
        })

    # Sort by final score descending
    scored.sort(key=lambda x: x["final_score"], reverse=True)
    return scored


def add_outreach_messages(leads: list[dict]) -> list[dict]:
    """Add personalized outreach hooks to HOT leads."""
    for lead in leads:
        if lead["priority"] == "🔥 HOT":
            lead["outreach_message"] = generate_outreach_hook(lead)
    return leads


def print_summary(leads: list[dict]):
    """Print a clean terminal summary table."""
    hot  = [l for l in leads if l["priority"] == "🔥 HOT"]
    warm = [l for l in leads if l["priority"] == "🟡 WARM"]
    cold = [l for l in leads if l["priority"] == "🧊 COLD"]

    print(f"\n{Fore.CYAN}━━━ SCORING SUMMARY ━━━{Style.RESET_ALL}")
    print(f"  {Fore.RED}🔥 HOT  (score ≥ {SCORE_HOT}):  {len(hot)} leads{Style.RESET_ALL}")
    print(f"  {Fore.YELLOW}🟡 WARM (score ≥ {SCORE_WARM}): {len(warm)} leads{Style.RESET_ALL}")
    print(f"  {Fore.BLUE}🧊 COLD:                {len(cold)} leads{Style.RESET_ALL}")
    print(f"  {'─'*40}")
    print(f"  Total qualified:        {len(leads)} leads\n")

    if hot:
        print(f"{Fore.RED}━━━ 🔥 TOP HOT LEADS (contact today) ━━━{Style.RESET_ALL}")
        table_data = [
            [
                l["final_score"],
                l["name"][:20],
                l["role"][:25],
                l["source"][:20],
                l["post_date"][:10],
                l["post_url"][:50],
            ]
            for l in hot[:10]
        ]
        print(tabulate(
            table_data,
            headers=["Score", "Name", "Role", "Source", "Date", "Post URL"],
            tablefmt="rounded_outline",
        ))
        print()


def save_to_csv(leads: list[dict]):
    """Save scored leads to CSV."""
    if not leads:
        print(f"{Fore.YELLOW}⚠️  No qualifying leads to save.{Style.RESET_ALL}")
        return

    df = pd.DataFrame(leads)
    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

    print(f"{Fore.GREEN}✅ Saved {len(leads)} leads → {OUTPUT_CSV}{Style.RESET_ALL}")
    print(f"   Open in Excel, Google Sheets, or Airtable import.\n")


def main():
    print_banner()

    # Step 1: Fetch
    raw_leads = fetch_all_leads()

    if not raw_leads:
        print(f"{Fore.RED}No leads fetched. Check your .env API keys and source settings in config.py{Style.RESET_ALL}")
        sys.exit(1)

    # Step 2: Score + filter
    print(f"{Fore.CYAN}━━━ Scoring and filtering leads ━━━{Style.RESET_ALL}")
    scored_leads = score_all_leads(raw_leads)

    # Step 3: Add outreach messages to HOT leads
    scored_leads = add_outreach_messages(scored_leads)

    # Step 4: Print summary
    print_summary(scored_leads)

    # Step 5: Save CSV
    save_to_csv(scored_leads)

    print(f"{Fore.CYAN}━━━ Done! Your outreach list is ready. ━━━{Style.RESET_ALL}")
    print(f"\nNext step: Open {OUTPUT_CSV} and start with every 🔥 HOT lead.\n")


if __name__ == "__main__":
    main()
