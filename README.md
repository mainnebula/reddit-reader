# Reddit Scanner

Personal tool that scans Reddit for posts matching keywords I'm interested in and generates a report with links.

## What it does

1. **Fetches** recent posts from configured subreddits via the Reddit API (PRAW)
2. **Filters** posts by keyword matching
3. **Outputs** a markdown report with links, scores, and post previews

## What it does NOT do

- Does not post, comment, vote, or send messages on Reddit
- Does not modify any Reddit content
- All Reddit API usage is read-only

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Copy the example config and fill in your Reddit API credentials:
   ```bash
   cp config.example.json config.json
   ```

3. Run:
   ```bash
   python reddit_scanner.py
   ```

## Configuration

See `config.example.json`:

- `reddit` — API credentials (from https://www.reddit.com/prefs/apps)
- `subreddits` — List of subreddits to scan
- `keywords` — Terms to filter posts by
- `fetch_limit` — Max posts per subreddit (default: 50)

## Cron example

```cron
0 7 * * * cd /path/to/reddit-scanner && python reddit_scanner.py
```

## License

MIT
