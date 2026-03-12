# ─────────────────────────────────────────────────────────────────────────────
# scrapers/reddit_scraper.py
# Fetches recent posts from target subreddits using PRAW (free Reddit API)
# Get your free API keys at: https://www.reddit.com/prefs/apps
# ─────────────────────────────────────────────────────────────────────────────

import os
import praw
from datetime import datetime, timezone
from colorama import Fore, Style

from config import REDDIT_SUBREDDITS, REDDIT_POST_LIMIT, REDDIT_MIN_SCORE


def fetch_reddit_leads() -> list[dict]:
    client_id     = os.getenv("REDDIT_CLIENT_ID")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET")
    user_agent    = os.getenv("REDDIT_USER_AGENT", "LeadFinder/1.0")

    if not client_id or not client_secret:
        print(f"{Fore.YELLOW}⚠️  Reddit: Skipped — REDDIT_CLIENT_ID / SECRET not set in .env{Style.RESET_ALL}")
        return []

    try:
        reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent,
        )
    except Exception as e:
        print(f"{Fore.RED}❌ Reddit: Connection failed — {e}{Style.RESET_ALL}")
        return []

    leads = []

    for sub_name in REDDIT_SUBREDDITS:
        try:
            subreddit = reddit.subreddit(sub_name)
            posts = subreddit.new(limit=REDDIT_POST_LIMIT)

            for post in posts:
                if post.score < REDDIT_MIN_SCORE and post.score != 0:
                    continue

                post_date = datetime.fromtimestamp(post.created_utc, tz=timezone.utc)
                full_text = f"{post.title} {post.selftext}"

                leads.append({
                    "name":        post.author.name if post.author else "Unknown",
                    "project":     post.title[:80],
                    "role":        "Reddit User",
                    "post_text":   full_text[:500],
                    "source":      f"Reddit r/{sub_name}",
                    "profile_url": f"https://reddit.com/user/{post.author.name}" if post.author else "",
                    "post_url":    f"https://reddit.com{post.permalink}",
                    "post_date":   post_date,
                })

            print(f"{Fore.GREEN}✅ Reddit r/{sub_name}: fetched {len(leads)} leads so far{Style.RESET_ALL}")

        except Exception as e:
            print(f"{Fore.RED}❌ Reddit r/{sub_name}: {e}{Style.RESET_ALL}")

    return leads
