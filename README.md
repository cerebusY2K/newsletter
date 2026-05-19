# Mobile Dev Daily Newsfeed → Microsoft Teams

Posts a daily digest of recent mobile development articles to a Microsoft Teams channel using GitHub Actions.

## How it works

1. **Scheduled workflow** (`.github/workflows/daily-newsfeed.yml`) runs on a cron schedule.
2. **Python script** (`scripts/post_newsfeed.py`) reads RSS feeds from `feeds.yaml`, filters by age, and picks the newest items.
3. **Power Automate** posts an Adaptive Card to your Teams channel.

## Deploy to GitHub Actions (daily 9 AM)

### 1. Power Automate flow

- **Trigger:** When a HTTP request is received (sample: Adaptive Card with `"type": "AdaptiveCard"`)
- **Action:** Post adaptive card in a chat or channel
- **Adaptive Card field:** `triggerBody()`
- Copy the HTTP POST URL from the trigger

### 2. Create GitHub repo and push

```bash
cd /Users/pranjalvyas/Documents/Experimental/newsfeed
git init
git add .
git commit -m "Add daily mobile dev newsfeed for Teams"
gh repo create newsfeed --private --source=. --push
```

Or create a repo on github.com, then:

```bash
git remote add origin https://github.com/YOUR_USER/newsfeed.git
git push -u origin main
```

### 3. Add secret

```bash
gh secret set TEAMS_WEBHOOK_URL --body 'YOUR_POWER_AUTOMATE_WEBHOOK_URL'
```

Or: repo **Settings** → **Secrets and variables** → **Actions** → `TEAMS_WEBHOOK_URL`

Never commit the webhook URL (`.env` is gitignored).

### 4. Test the workflow

**Actions** → **Daily mobile dev newsfeed** → **Run workflow**

Scheduled runs use the **default branch** only. Current schedule: **9:00 AM IST** (`30 3 * * *` UTC).

### Change timezone

Edit `cron` in `.github/workflows/daily-newsfeed.yml`:

| Local time | Cron |
|------------|------|
| 9:00 IST | `30 3 * * *` |
| 9:00 UTC | `0 9 * * *` |
| 9:00 US Eastern (EST) | `0 14 * * *` |
| 9:00 US Pacific (PST) | `0 17 * * *` |

## Customize feeds

Edit `feeds.yaml`:

- `feeds` — RSS/Atom URLs and display names
- `max_articles` — items per daily post
- `max_age_days` — skip older articles

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export TEAMS_WEBHOOK_URL="https://..."
python scripts/post_newsfeed.py
```

## Notes

- Scheduled workflows only run on the **default branch** and may be delayed by a few minutes during high GitHub load.
- Private repos get sufficient Actions minutes on free plans; check your org limits for heavy use.
- Reddit RSS may rate-limit; if a feed fails, check Actions logs and consider replacing it.
