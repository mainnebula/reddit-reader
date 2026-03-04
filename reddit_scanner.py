#!/usr/bin/env python3
"""Reddit post scanner.

Scans target subreddits for posts matching configured keywords and generates
a report with links for easy browsing. All Reddit interaction is READ-ONLY.
"""

import json
import sys
import time
from datetime import datetime
from pathlib import Path

import praw

# --- Configuration ---

CONFIG_PATH = Path(__file__).parent / "config.json"
OUTPUT_DIR = Path(__file__).parent / "reports"


def load_config(path: Path = CONFIG_PATH) -> dict:
    """Load configuration from JSON file."""
    with open(path) as f:
        return json.load(f)


def get_reddit_client(config: dict) -> praw.Reddit:
    """Create authenticated Reddit client (read-only)."""
    return praw.Reddit(
        client_id=config["reddit"]["client_id"],
        client_secret=config["reddit"]["client_secret"],
        username=config["reddit"]["username"],
        password=config["reddit"]["password"],
        user_agent=config["reddit"].get("user_agent", "reddit-scanner/1.0"),
    )


# --- Fetch posts ---

def fetch_posts(reddit: praw.Reddit, subreddits: list[str], limit: int = 50) -> list[dict]:
    """Fetch recent posts from target subreddits."""
    posts = []
    for sub_name in subreddits:
        try:
            subreddit = reddit.subreddit(sub_name)
            for post in subreddit.new(limit=limit):
                posts.append({
                    "id": post.id,
                    "subreddit": sub_name,
                    "title": post.title,
                    "selftext": post.selftext[:2000] if post.selftext else "",
                    "url": f"https://reddit.com{post.permalink}",
                    "score": post.score,
                    "num_comments": post.num_comments,
                    "created_utc": post.created_utc,
                    "author": str(post.author) if post.author else "[deleted]",
                })
        except Exception as e:
            print(f"  Warning: failed to fetch r/{sub_name}: {e}")
    print(f"  Fetched {len(posts)} posts from {len(subreddits)} subreddits")
    return posts


# --- Filter by keywords ---

def filter_posts(posts: list[dict], keywords: list[str]) -> list[dict]:
    """Filter posts that match any of the configured keywords."""
    relevant = []
    keywords_lower = [k.lower() for k in keywords]
    for post in posts:
        text = f"{post['title']} {post['selftext']}".lower()
        matched = [k for k in keywords_lower if k in text]
        if matched:
            post["matched_keywords"] = matched
            relevant.append(post)
    print(f"  {len(relevant)}/{len(posts)} posts matched keywords")
    return relevant


# --- Generate report ---

def generate_report(posts: list[dict], output_dir: Path) -> Path:
    """Generate a markdown report with links to relevant posts."""
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    report_path = output_dir / f"reddit_scan_{timestamp}.md"

    # Sort by score descending
    posts.sort(key=lambda p: p["score"], reverse=True)

    lines = [
        f"# Reddit Scan Report — {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"\n**{len(posts)} posts** to review\n",
        "---\n",
    ]

    for i, post in enumerate(posts, 1):
        age_hours = (time.time() - post["created_utc"]) / 3600
        keywords_str = ", ".join(post.get("matched_keywords", []))
        lines.extend([
            f"## {i}. [{post['title']}]({post['url']})",
            f"**r/{post['subreddit']}** | {post['score']} pts | "
            f"{post['num_comments']} comments | {age_hours:.0f}h ago",
            f"\n*Matched: {keywords_str}*\n",
        ])
        if post["selftext"]:
            preview = post["selftext"][:300].replace("\n", "\n> ")
            lines.append(f"> {preview}\n")
        lines.append("---\n")

    report_path.write_text("\n".join(lines))
    return report_path


# --- Main ---

def main():
    config = load_config()

    subreddits = config["subreddits"]
    keywords = config["keywords"]
    fetch_limit = config.get("fetch_limit", 50)

    print(f"Reddit Scanner — {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"Subreddits: {', '.join(subreddits)}")
    print(f"Keywords:   {', '.join(keywords)}")
    print()

    # Fetch
    print("[1/3] Fetching posts...")
    reddit = get_reddit_client(config)
    posts = fetch_posts(reddit, subreddits, limit=fetch_limit)

    if not posts:
        print("No posts found. Exiting.")
        sys.exit(0)

    # Filter
    print("\n[2/3] Filtering by keywords...")
    relevant = filter_posts(posts, keywords)

    if not relevant:
        print("No relevant posts found. Exiting.")
        sys.exit(0)

    # Report
    print("\n[3/3] Generating report...")
    report_path = generate_report(relevant, OUTPUT_DIR)
    print(f"\nDone! Report saved to: {report_path}")


if __name__ == "__main__":
    main()
