# ─────────────────────────────────────────────────────────────────────────────
# scrapers/linkedin_scraper.py
# LinkedIn cannot be scraped directly — this reads from a PhantomBuster CSV export.
#
# HOW TO GET THE CSV:
# 1. Go to PhantomBuster.com (free trial)
# 2. Use "LinkedIn Post Scraper" or "LinkedIn Search Export" phantom
# 3. Search for: "MVP" OR "just launched" OR "building in public"
# 4. Download the CSV and save it to: data/linkedin_export.csv
#
# Required CSV columns (PhantomBuster default export includes all of these):
# name, headline, postText (or message), profileUrl, timestamp (or date)
# ─────────────────────────────────────────────────────────────────────────────

import os
import csv
from datetime import datetime, timezone
from colorama import Fore, Style


LINKEDIN_CSV_PATH = "data/linkedin_export.csv"

# Column name aliases — PhantomBuster uses different names depending on phantom type
COLUMN_ALIASES = {
    "name":        ["name", "fullName", "firstName", "author"],
    "headline":    ["headline", "title", "jobTitle", "occupation"],
    "post_text":   ["postText", "message", "text", "content", "description"],
    "profile_url": ["profileUrl", "linkedinUrl", "url", "profileLink"],
    "post_date":   ["timestamp", "date", "publishedAt", "postedAt", "postDate"],
    "post_url":    ["postUrl", "postLink", "link"],
}


def resolve_column(headers: list, field: str) -> str | None:
    """Find which header column matches a field alias."""
    aliases = COLUMN_ALIASES.get(field, [field])
    for alias in aliases:
        for header in headers:
            if header.strip().lower() == alias.lower():
                return header
    return None


def parse_date(date_str: str) -> datetime:
    formats = [
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%m/%d/%Y",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return datetime.now(timezone.utc)


def fetch_linkedin_leads() -> list[dict]:
    if not os.path.exists(LINKEDIN_CSV_PATH):
        print(f"{Fore.YELLOW}⚠️  LinkedIn: No CSV found at {LINKEDIN_CSV_PATH}")
        print(f"   Export from PhantomBuster and place the CSV there.{Style.RESET_ALL}")
        return []

    leads = []

    try:
        with open(LINKEDIN_CSV_PATH, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames or []

            # Resolve column mappings
            col = {field: resolve_column(headers, field) for field in COLUMN_ALIASES}

            for row in reader:
                name        = row.get(col["name"],        "Unknown") if col["name"]        else "Unknown"
                headline    = row.get(col["headline"],    "")        if col["headline"]    else ""
                post_text   = row.get(col["post_text"],   "")        if col["post_text"]   else ""
                profile_url = row.get(col["profile_url"], "")        if col["profile_url"] else ""
                post_url    = row.get(col["post_url"],    "")        if col["post_url"]    else ""
                date_str    = row.get(col["post_date"],   "")        if col["post_date"]   else ""

                post_date = parse_date(date_str) if date_str else datetime.now(timezone.utc)

                leads.append({
                    "name":        name.strip(),
                    "project":     post_text[:80] if post_text else "LinkedIn Lead",
                    "role":        headline.strip(),
                    "post_text":   post_text[:500],
                    "source":      "LinkedIn (PhantomBuster)",
                    "profile_url": profile_url.strip(),
                    "post_url":    post_url.strip(),
                    "post_date":   post_date,
                })

        print(f"{Fore.GREEN}✅ LinkedIn CSV: loaded {len(leads)} leads{Style.RESET_ALL}")

    except Exception as e:
        print(f"{Fore.RED}❌ LinkedIn CSV: {e}{Style.RESET_ALL}")

    return leads
