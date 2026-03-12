# ─────────────────────────────────────────────────────────────────────────────
# scrapers/twitter_scraper.py
# Fetches Twitter/X results via Nitter RSS — no API key required
# Nitter is a privacy-friendly Twitter frontend with RSS support
# ─────────────────────────────────────────────────────────────────────────────

import feedparser
import requests
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from colorama import Fore, Style

from config import TWITTER_QUERIES


# Public Nitter instances — the script tries each one until one works
NITTER_INSTANCES = [
    "https://nitter.privacydev.net",
    "https://nitter.poast.org",
    "https://nitter.1d4.us",
    "https://nitter.cz",
]


def get_working_nitter() -> str | None:
    """Find a working Nitter instance."""
    for instance in NITTER_INSTANCES:
        try:
            r = requests.get(instance, timeout=5)
            if r.status_code == 200:
                return instance
        except Exception:
            continue
    return None


def fetch_twitter_leads() -> list[dict]:
    nitter_base = get_working_nitter()

    if not nitter_base:
        print(f"{Fore.YELLOW}⚠️  Twitter/X: All Nitter instances unreachable. Skipping.{Style.RESET_ALL}")
        print(f"   Tip: Try again later, or add TWITTER_BEARER_TOKEN to .env for official API.")
        return []

    leads = []

    for query in TWITTER_QUERIES:
        encoded_query = query.replace(" ", "+")
        rss_url = f"{nitter_base}/search/rss?q={encoded_query}&f=tweets"

        try:
            feed = feedparser.parse(rss_url)

            if not feed.entries:
                print(f"{Fore.YELLOW}⚠️  Twitter [{query}]: No results{Style.RESET_ALL}")
                continue

            for entry in feed.entries:
                post_date = None
                if hasattr(entry, "published"):
                    try:
                        post_date = parsedate_to_datetime(entry.published)
                        if post_date.tzinfo is None:
                            post_date = post_date.replace(tzinfo=timezone.utc)
                    except Exception:
                        post_date = datetime.now(timezone.utc)

                author = "Unknown"
                if hasattr(entry, "author"):
                    author = entry.author.replace("@", "")

                title   = getattr(entry, "title",   "")
                summary = getattr(entry, "summary", "")
                link    = getattr(entry, "link",    "")

                # Convert nitter link back to twitter.com link
                post_url = link.replace(nitter_base, "https://twitter.com")

                full_text = f"{title} {summary}"

                leads.append({
                    "name":        author,
                    "project":     title[:80],
                    "role":        "Twitter User",
                    "post_text":   full_text[:500],
                    "source":      "Twitter/X",
                    "profile_url": f"https://twitter.com/{author}",
                    "post_url":    post_url,
                    "post_date":   post_date,
                })

            print(f"{Fore.GREEN}✅ Twitter [{query}]: {len(feed.entries)} tweets fetched{Style.RESET_ALL}")

        except Exception as e:
            print(f"{Fore.RED}❌ Twitter [{query}]: {e}{Style.RESET_ALL}")

    return leads
