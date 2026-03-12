# ─────────────────────────────────────────────────────────────────────────────
# config.py — Keyword signals and scoring rules
# Tweak these to match YOUR ideal customer profile
# ─────────────────────────────────────────────────────────────────────────────

# ── High-intent signals (3 points each) ──────────────────────────────────────
HIGH_INTENT_KEYWORDS = [
    "just launched",
    "just shipped",
    "we launched",
    "launching today",
    "launching soon",
    "just released",
    "went live",
    "live now",
    "mvp",
    "v1",
    "v0.1",
    "beta",
    "early access",
    "waitlist",
]

# ── Medium-intent signals (2 points each) ────────────────────────────────────
MEDIUM_INTENT_KEYWORDS = [
    "building",
    "building in public",
    "i built",
    "we built",
    "new product",
    "new feature",
    "side project",
    "looking for feedback",
    "feedback welcome",
    "demo",
    "prototype",
    "ship",
    "shipped",
    "product hunt",
    "show hn",
]

# ── Low-intent signals (1 point each) ────────────────────────────────────────
LOW_INTENT_KEYWORDS = [
    "startup",
    "founder",
    "bootstrapped",
    "indie hacker",
    "saas",
    "build in public",
    "solopreneur",
    "product",
    "hiring",
    "we're growing",
    "open source",
]

# ── Disqualifiers — skip leads containing these ──────────────────────────────
DISQUALIFY_KEYWORDS = [
    "hiring manager",
    "job posting",
    "apply now",
    "looking for a job",
    "open to work",
    "webinar",
    "conference",
    "sponsored",
    "advertisement",
]

# ── Scoring thresholds ────────────────────────────────────────────────────────
SCORE_HOT     = 6   # 🔥 Contact immediately
SCORE_WARM    = 3   # 🟡 Worth reviewing
SCORE_COLD    = 1   # 🧊 Low priority

# ── Sources to enable (set False to skip) ────────────────────────────────────
SOURCES = {
    "reddit":        True,
    "product_hunt":  True,
    "indiehackers":  True,
    "twitter":       True,   # Uses Nitter RSS — no API key needed
    "linkedin":      True,   # Reads from data/linkedin_export.csv
}

# ── Reddit subreddits to monitor ──────────────────────────────────────────────
REDDIT_SUBREDDITS = [
    "startups",
    "SideProject",
    "IMadeThis",
    "Entrepreneur",
    "indiehackers",
    "webdev",
    "SaaS",
    "ProductHunters",
]

REDDIT_POST_LIMIT = 50        # Posts to fetch per subreddit
REDDIT_MIN_SCORE  = 1         # Minimum Reddit upvote score to include

# ── Twitter/X Nitter search terms ────────────────────────────────────────────
TWITTER_QUERIES = [
    "just launched MVP",
    "just shipped product",
    "building in public launch",
    "beta launch feedback",
    "side project launched",
]

# ── How many days back to look ────────────────────────────────────────────────
LOOKBACK_DAYS = 7

# ── Output ────────────────────────────────────────────────────────────────────
OUTPUT_CSV = "output/leads.csv"
