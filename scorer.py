# ─────────────────────────────────────────────────────────────────────────────
# scorer.py — Keyword matching and lead scoring logic
# ─────────────────────────────────────────────────────────────────────────────

from datetime import datetime, timezone
from config import (
    HIGH_INTENT_KEYWORDS,
    MEDIUM_INTENT_KEYWORDS,
    LOW_INTENT_KEYWORDS,
    DISQUALIFY_KEYWORDS,
    SCORE_HOT,
    SCORE_WARM,
    LOOKBACK_DAYS,
)


def normalize(text: str) -> str:
    return text.lower().strip()


def score_lead(text: str, post_date: datetime = None) -> dict:
    """
    Score a lead based on keyword presence and recency.
    Returns a dict with score, matched keywords, urgency, and priority label.
    """
    if not text:
        return {"score": 0, "keywords": [], "urgency": 1, "priority": "❌ Skip", "disqualified": False}

    normalized = normalize(text)

    # ── Disqualification check ────────────────────────────────────────────────
    for dq in DISQUALIFY_KEYWORDS:
        if dq in normalized:
            return {
                "score": 0,
                "keywords": [f"DISQUALIFIED: {dq}"],
                "urgency": 1,
                "priority": "❌ Skip",
                "disqualified": True,
            }

    # ── Keyword scoring ───────────────────────────────────────────────────────
    matched = []
    score = 0

    for kw in HIGH_INTENT_KEYWORDS:
        if kw in normalized:
            matched.append(f"+3 [{kw}]")
            score += 3

    for kw in MEDIUM_INTENT_KEYWORDS:
        if kw in normalized:
            matched.append(f"+2 [{kw}]")
            score += 2

    for kw in LOW_INTENT_KEYWORDS:
        if kw in normalized:
            matched.append(f"+1 [{kw}]")
            score += 1

    # ── Urgency multiplier based on post recency ──────────────────────────────
    urgency = calculate_urgency(post_date)

    final_score = score * urgency

    # ── Priority label ────────────────────────────────────────────────────────
    if final_score >= SCORE_HOT:
        priority = "🔥 HOT"
    elif final_score >= SCORE_WARM:
        priority = "🟡 WARM"
    elif final_score >= 1:
        priority = "🧊 COLD"
    else:
        priority = "❌ Skip"

    return {
        "score": final_score,
        "raw_score": score,
        "keywords": matched,
        "urgency": urgency,
        "priority": priority,
        "disqualified": False,
    }


def calculate_urgency(post_date: datetime) -> int:
    """
    Urgency multiplier:
    3 = posted within 48 hours
    2 = posted within 3–5 days
    1 = posted within LOOKBACK_DAYS
    0 = too old (will be filtered out)
    """
    if post_date is None:
        return 1  # Default if no date available

    # Make timezone-aware if needed
    if post_date.tzinfo is None:
        post_date = post_date.replace(tzinfo=timezone.utc)

    now = datetime.now(timezone.utc)
    age_hours = (now - post_date).total_seconds() / 3600

    if age_hours <= 48:
        return 3
    elif age_hours <= 120:  # 5 days
        return 2
    elif age_hours <= LOOKBACK_DAYS * 24:
        return 1
    else:
        return 0  # Too old


def generate_outreach_hook(lead: dict) -> str:
    """
    Generate a personalized outreach message opener based on the lead's signals.
    """
    name = lead.get("name", "there")
    first_name = name.split()[0] if name and name != "Unknown" else "there"
    project = lead.get("project", "your project")
    source = lead.get("source", "")
    keywords = lead.get("keywords_matched", "")

    # Pick message hook based on strongest keyword signal
    if "just launched" in keywords or "just shipped" in keywords:
        hook = f"Congrats on the launch of {project}!"
    elif "mvp" in keywords.lower() or "beta" in keywords.lower():
        hook = f"Saw you're in beta with {project} — exciting stage!"
    elif "feedback" in keywords.lower():
        hook = f"Noticed you're looking for feedback on {project}."
    elif "building in public" in keywords.lower():
        hook = f"Following your build journey on {project}."
    else:
        hook = f"Came across your work on {project}."

    message = (
        f"Hey {first_name} — {hook}\n\n"
        f"I run a 72-hour Demo Sprint service — I build polished, "
        f"high-converting demo flows for founders who are at exactly your stage: "
        f"launched or about to launch, needing to show the product clearly to "
        f"investors, users, or early customers.\n\n"
        f"Would a quick demo sprint be useful right now? Happy to share examples."
    )
    return message
