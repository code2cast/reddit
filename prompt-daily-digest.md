# r/microsaas Daily Digest — System Prompt

This is the system prompt used with `code2cast --system-prompt` to generate daily r/microsaas digest podcast episodes.

## Usage

```bash
code2cast generate \
  --system-prompt "$(cat .code2cast/reddit-digest-prompt.txt)" \
  --instructions "Focus on top posts by score and comment count"
```

## Config

The `.code2cast/config.json` uses three cast members:

| Name       | Role     | Purpose                                      |
|------------|----------|----------------------------------------------|
| Alex       | host     | Drives the narrative, introduces posts        |
| Sam        | guest    | Witty commentary, hot takes on SaaS strategy  |
| Commenter  | narrator | Reads actual Reddit comments verbatim         |

## Prompt

See `.code2cast/reddit-digest-prompt.txt` for the full system prompt.

## Daily workflow

### 1. Scrape today's top posts

```bash
python scrape.py microsaas -n 10
```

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
code2cast publish --episode N --podcast microsaas-daily --org reddit
```
