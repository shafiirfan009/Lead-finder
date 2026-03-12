# ─────────────────────────────────────────────────────────────────────────────
# scrapers/indiehackers_scraper.py
# Fetches IndieHackers milestone and product posts via RSS (no API key needed)
# ─────────────────────────────────────────────────────────────────────────────

import feedparser
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from colorama import Fore, Style


IH_FEEDS = [
    {
        "url":   "https://www.indiehackers.com/feed.rss",
        "label": "IndieHackers Main Feed",
    },
    {
        "url":   "https://www.indiehackers.com/products?tab=launched&sorting=newest",
        "label": "IndieHackers Products",
    },
]


def fetch_indiehackers_leads() -> list[dict]:
    leads = []

    for feed_info in IH_FEEDS:
        try:
            feed = feedparser.parse(feed_info["url"])

            if feed.bozo and not feed.entries:
                print(f"{Fore.YELLOW}⚠️  IndieHackers: Feed parse issue for {feed_info['label']}{Style.RESET_ALL}")
                continue

            for entry in feed.entries:
                # Parse date
                post_date = None
                if hasattr(entry, "published"):
                    try:
                        post_date = parsedate_to_datetime(entry.published)
                        if post_date.tzinfo is None:
                            post_date = post_date.replace(tzinfo=timezone.utc)
                    except Exception:
                        post_date = datetime.now(timezone.utc)

                # Extract author
                author = "Unknown"
                if hasattr(entry, "author"):
                    author = entry.author
                elif hasattr(entry, "author_detail"):
                    author = entry.author_detail.get("name", "Unknown")

                title   = getattr(entry, "title",   "")
                summary = getattr(entry, "summary", "")
                link    = getattr(entry, "link",    "")

                full_text = f"{title} {summary}"

                leads.append({
                    "name":        author,
                    "project":     title[:80],
                    "role":        "Indie Hacker",
                    "post_text":   full_text[:500],
                    "source":      feed_info["label"],
                    "profile_url": "",
                    "post_url":    link,
                    "post_date":   post_date,
                })

            print(f"{Fore.GREEN}✅ {feed_info['label']}: fetched {len(feed.entries)} posts{Style.RESET_ALL}")

        except Exception as e:
            print(f"{Fore.RED}❌ IndieHackers ({feed_info['label']}): {e}{Style.RESET_ALL}")

    return leads
