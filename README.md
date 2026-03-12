# 🚀 Lead Finder MVP — Demo Sprint Outreach System

A Python script that automatically finds founders and builders who are actively launching products — your ideal prospects for the **$249 Demo Sprint Service**.

---

## ⚡ Quick Start (15 minutes)

### 1. Clone / download this folder, then install dependencies

```bash
cd lead_finder
pip install -r requirements.txt
```

### 2. Set up your API keys

```bash
cp .env.example .env
# Then open .env and fill in your keys (see "API Keys" section below)
```

### 3. Run the script

```bash
python main.py
```

### 4. Open your leads

Results are saved to `output/leads.csv` — open in Excel, Google Sheets, or import to Airtable.

---

## 🔑 API Keys Setup

### Reddit (Free — 5 minutes)
1. Go to https://www.reddit.com/prefs/apps
2. Click "Create App" → choose "script"
3. Copy `client_id` (under the app name) and `client_secret`
4. Paste into `.env`

### Product Hunt (Free — 5 minutes)
1. Go to https://www.producthunt.com/v2/oauth/applications
2. Create a new application
3. Copy the API key → paste into `.env`

### Twitter/X (No key needed by default)
- The script uses **Nitter RSS** (free, no account required)
- If Nitter is unreliable, optionally add a paid `TWITTER_BEARER_TOKEN` to `.env`

### LinkedIn (Manual export)
- LinkedIn blocks automated scraping
- Use **PhantomBuster** (free trial) to scrape LinkedIn posts
- Export as CSV → save to `data/linkedin_export.csv`
- PhantomBuster phantom to use: "LinkedIn Post Scraper"

---

## 📁 Project Structure

```
lead_finder/
├── main.py                      # Run this
├── config.py                    # Tweak keywords and scoring here
├── scorer.py                    # Scoring logic
├── scrapers/
│   ├── reddit_scraper.py        # Reddit via PRAW
│   ├── producthunt_scraper.py   # Product Hunt GraphQL API
│   ├── indiehackers_scraper.py  # IndieHackers RSS
│   ├── twitter_scraper.py       # Twitter via Nitter RSS
│   └── linkedin_scraper.py      # LinkedIn via CSV import
├── data/
│   └── linkedin_export.csv      # Place PhantomBuster export here
├── output/
│   └── leads.csv                # Generated output — import to Airtable
├── requirements.txt
└── .env.example
```

---

## 📊 Output CSV Columns

| Column | Description |
|---|---|
| `priority` | 🔥 HOT / 🟡 WARM / 🧊 COLD |
| `final_score` | Keyword score × urgency multiplier |
| `name` | Lead's name |
| `role` | Job title / headline |
| `project` | What they're building |
| `source` | Where the lead came from |
| `post_text` | The signal post that triggered the lead |
| `keywords_matched` | Which keywords scored points |
| `post_date` | When the post was published |
| `profile_url` | Direct link to their profile |
| `post_url` | Link to the specific post |
| `outreach_message` | Pre-written message for HOT leads |
| `status` | New / Reviewed / Contacted / Replied / Closed |

---

## 🎯 Scoring Logic

**Final Score = Keyword Score × Urgency Multiplier**

| Priority | Threshold |
|---|---|
| 🔥 HOT | Final Score ≥ 6 |
| 🟡 WARM | Final Score ≥ 3 |
| 🧊 COLD | Final Score ≥ 1 |

**Urgency multiplier:**
- 3× = posted within 48 hours
- 2× = posted within 5 days
- 1× = posted within 7 days

---

## ⚙️ Customization

All configuration lives in `config.py`:
- Add/remove keywords from `HIGH_INTENT_KEYWORDS`, `MEDIUM_INTENT_KEYWORDS`, `LOW_INTENT_KEYWORDS`
- Adjust score thresholds (`SCORE_HOT`, `SCORE_WARM`)
- Toggle sources on/off in `SOURCES` dict
- Add subreddits to `REDDIT_SUBREDDITS`
- Change lookback window with `LOOKBACK_DAYS`

---

## 🔄 Daily Workflow

1. Run `python main.py` each morning (takes ~2 minutes)
2. Open `output/leads.csv`
3. Sort by `final_score` descending
4. Contact every 🔥 HOT lead using the pre-written `outreach_message`
5. Update `status` column as you work through them
6. Aim for 15–20 outreach messages per day

---

## 💬 Sample Outreach Message

The script auto-generates this for HOT leads in the `outreach_message` column:

> Hey [Name] — Congrats on the launch of [Project]!
>
> I run a 72-hour Demo Sprint service — I build polished, high-converting demo flows for founders who are at exactly your stage: launched or about to launch, needing to show the product clearly to investors, users, or early customers.
>
> Would a quick demo sprint be useful right now? Happy to share examples.

---

## 🐛 Troubleshooting

**"No leads fetched"** → Check `.env` keys are set correctly. At minimum Reddit + IndieHackers work without paid keys.

**"Nitter unreachable"** → Nitter public instances go down sometimes. The script tries 4 instances automatically. Try again later.

**Product Hunt 401 error** → Your API key is invalid. Regenerate at producthunt.com

**LinkedIn CSV not loading** → Check the file is at `data/linkedin_export.csv` and has a header row with recognizable column names.
