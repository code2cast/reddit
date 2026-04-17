# r/microsaas Daily Digest

[![code2cast](https://code2cast.com/api/badge/org/reddit/podcasts/microsaas-daily?show=episodes)](https://code2cast.com/org/reddit/podcasts/microsaas-daily)

Scrapes the top posts and comments from [r/microsaas](https://www.reddit.com/r/microsaas/) and turns them into daily podcast episodes using [`code2cast`](https://code2cast.com).

**Listen:** [code2cast.com/org/reddit/podcasts/microsaas-daily](https://code2cast.com/org/reddit/podcasts/microsaas-daily)

## Prerequisites

```bash
pip install httpx click
npm install -g code2cast
```

## Daily workflow

### 1. Scrape today's top posts

```bash
python scrape.py microsaas -n 10
```

This fetches the top 10 posts and their comment threads, saving each as a markdown file under `posts/YYYY-MM-DD/microsaas/`.

### 2. Update the config include path

Edit `.code2cast/config.json` and set the `include` glob to today's date:

```json
{
  "include": ["posts/2026-04-17/microsaas/*.md"]
}
```

### 3. Generate the podcast script

```bash
code2cast generate \
  --system-prompt "$(cat .code2cast/reddit-digest-prompt.txt)"
```

### 4. Voice the episode

```bash
code2cast voice --episode N
```

### 5. Publish

```bash
code2cast publish --episode N --podcast microsaas-daily
```

## Scraper options

```
python scrape.py microsaas                    # Top 25 posts today
python scrape.py microsaas -n 10              # Top 10 posts today
python scrape.py microsaas -t week            # Top of the week
python scrape.py programming -n 5             # Any subreddit works
python scrape.py LocalLLaMA -d 2026-04-15     # Save under a specific date folder
```

## Cast

| Name       | Role     | Voice                                         |
|------------|----------|-----------------------------------------------|
| Alex       | host     | Drives the narrative, introduces posts         |
| Sam        | guest    | Witty commentary, hot takes on SaaS strategy   |
| Commenter  | narrator | Reads actual Reddit comments verbatim          |

## Project structure

```
scrape.py                                # Reddit scraper
posts/
  2026-04-17/microsaas/*.md              # Scraped posts + comments
.code2cast/
  config.json                            # code2cast project config
  reddit-digest-prompt.txt               # System prompt for generation
  podcasts/microsaas-daily/              # Generated episodes
prompt-daily-digest.md                   # Full prompt documentation
```
