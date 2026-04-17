#!/usr/bin/env python3
"""Scrape Reddit subreddit top posts and comments to markdown files."""

import asyncio
import html
import re
from datetime import datetime, timezone
from pathlib import Path

import click
import httpx

REDDIT_BASE = "https://www.reddit.com"
USER_AGENT = "code2cast-scraper/1.0 (reddit markdown scraper)"
MAX_CONCURRENT = 3  # Reddit is stricter on rate limits
MAX_RETRIES = 3


async def fetch_json(
    client: httpx.AsyncClient, sem: asyncio.Semaphore, url: str, params: dict = None
) -> dict | None:
    """Fetch JSON from Reddit with retries and rate-limit handling."""
    for attempt in range(MAX_RETRIES):
        try:
            # Clear cookies before each request — Reddit sets tracking cookies
            # that trigger anti-bot 403s on subsequent requests.
            client.cookies.clear()
            async with sem:
                resp = await client.get(url, params=params)
            if resp.status_code == 429:
                wait = float(resp.headers.get("Retry-After", 5))
                click.echo(f"  Rate limited, waiting {wait}s...")
                await asyncio.sleep(wait)
                continue
            if resp.status_code == 200:
                return resp.json()
            return None
        except httpx.HTTPError:
            if attempt == MAX_RETRIES - 1:
                return None
            await asyncio.sleep(1.0 * (attempt + 1))
    return None


async def fetch_top_posts(
    client: httpx.AsyncClient,
    sem: asyncio.Semaphore,
    subreddit: str,
    time_filter: str,
    limit: int,
) -> list[dict]:
    """Fetch top posts from a subreddit."""
    url = f"{REDDIT_BASE}/r/{subreddit}/top.json"
    posts = []
    after = None

    while len(posts) < limit:
        batch = min(limit - len(posts), 100)
        params = {"t": time_filter, "limit": batch, "raw_json": 1}
        if after:
            params["after"] = after

        data = await fetch_json(client, sem, url, params)
        if not data or "data" not in data:
            break

        children = data["data"].get("children", [])
        if not children:
            break

        posts.extend(children)
        after = data["data"].get("after")
        if not after:
            break

    return posts[:limit]


def parse_comment(thing: dict, depth: int = 0, max_depth: int = 3) -> list[dict]:
    """Recursively parse a comment tree from Reddit's JSON structure."""
    if thing.get("kind") != "t1":
        return []

    data = thing["data"]
    if data.get("body") in (None, "[deleted]", "[removed]"):
        return []

    replies = []
    if depth < max_depth and data.get("replies") and isinstance(data["replies"], dict):
        reply_children = data["replies"].get("data", {}).get("children", [])
        for child in reply_children:
            replies.extend(parse_comment(child, depth + 1, max_depth))

    return [
        {
            "author": data.get("author", "[deleted]"),
            "body": data.get("body", ""),
            "score": data.get("score", 0),
            "replies": replies,
        }
    ]


async def fetch_post_comments(
    client: httpx.AsyncClient,
    sem: asyncio.Semaphore,
    subreddit: str,
    post_id: str,
    max_root: int = 15,
) -> list[dict]:
    """Fetch comments for a post."""
    url = f"{REDDIT_BASE}/r/{subreddit}/comments/{post_id}.json"
    data = await fetch_json(client, sem, url, {"limit": max_root, "depth": 4, "raw_json": 1})
    if not data or not isinstance(data, list) or len(data) < 2:
        return []

    comments = []
    children = data[1].get("data", {}).get("children", [])
    for child in children[:max_root]:
        comments.extend(parse_comment(child))

    return comments


def format_comment(comment: dict, depth: int = 0) -> str:
    """Format a comment and its replies as markdown."""
    author = comment["author"]
    body = comment["body"].strip()
    score = comment["score"]
    lines = []

    if depth == 0:
        lines.append(f"### {author} ({score} pts)")
        lines.append("")
        lines.append(body)
    else:
        blockquote = "> " * depth
        for line in f"**{author}** ({score} pts): {body}".split("\n"):
            lines.append(f"{blockquote}{line}")

    lines.append("")

    for reply in comment.get("replies", []):
        lines.append(format_comment(reply, depth + 1))

    return "\n".join(lines)


def slugify(title: str) -> str:
    """Convert a title to a filesystem-safe slug."""
    slug = re.sub(r"[^\w\s-]", "", title.lower())
    slug = re.sub(r"[\s_]+", "-", slug)
    return slug[:80].strip("-")


def post_type_label(post: dict) -> str:
    """Determine the post type from its data."""
    data = post["data"]
    if data.get("is_video"):
        return "video"
    if data.get("is_gallery"):
        return "gallery"
    hint = data.get("post_hint", "")
    if hint == "image":
        return "image"
    if hint in ("hosted:video", "rich:video"):
        return "video"
    if data.get("is_self"):
        return "text"
    return "link"


def post_to_markdown(post: dict, comments: list[dict]) -> str:
    """Convert a Reddit post + comments to a markdown document."""
    data = post["data"]
    title = data.get("title", "Untitled")
    author = data.get("author", "[deleted]")
    score = data.get("score", 0)
    num_comments = data.get("num_comments", 0)
    subreddit = data.get("subreddit", "unknown")
    permalink = f"https://www.reddit.com{data.get('permalink', '')}"
    created = datetime.fromtimestamp(data.get("created_utc", 0), tz=timezone.utc)
    time_str = created.strftime("%Y-%m-%d %H:%M UTC")
    post_type = post_type_label(post)
    url = data.get("url", "")

    lines = [
        f"# {title}",
        "",
        f"- **Subreddit**: r/{subreddit}",
        f"- **Reddit**: {permalink}",
        f"- **Score**: {score} points",
        f"- **By**: u/{author}",
        f"- **Date**: {time_str}",
        f"- **Comments**: {num_comments}",
        f"- **Type**: {post_type}",
    ]

    # Add URL for non-self posts
    if not data.get("is_self") and url:
        lines.append(f"- **Link**: {url}")

    # Add media URLs
    if post_type == "image" and url:
        lines.append(f"- **Image**: {url}")
    elif post_type == "video":
        media = data.get("media", {})
        if media and "reddit_video" in media:
            lines.append(f"- **Video**: {media['reddit_video'].get('fallback_url', '')}")
    elif post_type == "gallery":
        gallery = data.get("gallery_data", {}).get("items", [])
        media_meta = data.get("media_metadata", {})
        for item in gallery[:10]:  # Cap at 10 images
            mid = item.get("media_id", "")
            if mid in media_meta:
                src = media_meta[mid].get("s", {}).get("u", "")
                if src:
                    lines.append(f"- **Gallery image**: {html.unescape(src)}")

    lines.append("")

    # Self text
    selftext = data.get("selftext", "")
    if selftext:
        lines.extend(["---", "", selftext, ""])

    # Comments
    lines.extend(["---", "", "## Comments", ""])

    for comment in comments:
        lines.append(format_comment(comment))
        lines.append("---\n")

    if not comments:
        lines.append("*No comments yet.*\n")

    return "\n".join(lines)


async def run(
    subreddit: str,
    limit: int,
    time_filter: str,
    output_dir: Path,
    date: str | None = None,
):
    day = date or datetime.now(tz=timezone.utc).strftime("%Y-%m-%d")
    dest = output_dir / "posts" / day / subreddit
    dest.mkdir(parents=True, exist_ok=True)

    sem = asyncio.Semaphore(MAX_CONCURRENT)
    headers = {"User-Agent": USER_AGENT}

    async with httpx.AsyncClient(
        timeout=30, headers=headers, follow_redirects=True
    ) as client:
        click.echo(f"Fetching top posts from r/{subreddit} (t={time_filter}, limit {limit})...")
        posts = await fetch_top_posts(client, sem, subreddit, time_filter, limit)
        click.echo(f"Found {len(posts)} posts. Fetching comments...")

        for i, post in enumerate(posts, 1):
            title = post["data"].get("title", "Untitled")
            post_id = post["data"]["id"]
            click.echo(f"  [{i}/{len(posts)}] {title[:70]}")

            comments = await fetch_post_comments(client, sem, subreddit, post_id)
            md = post_to_markdown(post, comments)

            filename = f"{slugify(title)}.md"
            (dest / filename).write_text(md, encoding="utf-8")

            # Delay between posts to respect rate limits
            if i < len(posts):
                await asyncio.sleep(2.0)

    click.echo(f"\nDone! {len(posts)} files saved to {dest}")


@click.command()
@click.argument("subreddit")
@click.option("--limit", "-n", default=25, help="Number of posts to fetch")
@click.option(
    "--time",
    "-t",
    "time_filter",
    default="day",
    type=click.Choice(["hour", "day", "week", "month", "year", "all"]),
    help="Time filter for top posts",
)
@click.option(
    "--output",
    "-o",
    default=".",
    help="Output base directory",
    type=click.Path(path_type=Path),
)
@click.option(
    "--date",
    "-d",
    default=None,
    help="Override the date folder name (YYYY-MM-DD). Defaults to today.",
)
def main(subreddit, limit, time_filter, output, date):
    """Scrape top posts and comments from a Reddit subreddit to markdown.

    \b
    Examples:
        python scrape.py programming             # Top 25 posts today from r/programming
        python scrape.py python -n 10            # Top 10 from r/python
        python scrape.py machinelearning -t week  # Top of the week
        python scrape.py LocalLLaMA -d 2026-04-15 # Save under a specific date folder
    """
    asyncio.run(run(subreddit, limit, time_filter, output, date))


if __name__ == "__main__":
    main()
