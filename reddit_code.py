import os, csv
import pandas as pd
import praw
from dotenv import dotenv_values

REQUIRED = ["title","score","upvote_ratio","num_comments","author","subreddit",
            "url","permalink","created_utc","is_self","selftext","flair","domain","search_query"]

def _to_row(p, q=None):
    try:
        author = p.author.name if p.author else "[deleted]"
    except Exception:
        author = "[deleted]"
    body = getattr(p,"selftext",None)
    if isinstance(body,str):
        body = body[:500]
    return {
        "title": getattr(p,"title",None),
        "score": getattr(p,"score",None),
        "upvote_ratio": getattr(p,"upvote_ratio",None),
        "num_comments": getattr(p,"num_comments",None),
        "author": author,
        "subreddit": str(getattr(p,"subreddit",None)) if getattr(p,"subreddit",None) else None,
        "url": getattr(p,"url",None),
        "permalink": f"https://www.reddit.com{getattr(p,'permalink','')}",
        "created_utc": int(getattr(p,"created_utc",0)) if getattr(p,"created_utc",None) else None,
        "is_self": getattr(p,"is_self",None),
        "selftext": body,
        "flair": getattr(p,"link_flair_text",None),
        "domain": getattr(p,"domain",None),
        "search_query": q,
    }

def main():
    cfg = dotenv_values(".env")
    reddit = praw.Reddit(
        client_id=cfg.get("REDDIT_CLIENT_ID"),
        client_secret=cfg.get("REDDIT_CLIENT_SECRET"),
        user_agent=cfg.get("REDDIT_USER_AGENT"),
        ratelimit_seconds=5,
    )
    reddit.read_only = True

    hot_subs = ["psychology","neuroscience","CognitiveScience"]
    search_subs = ["psychology","neuroscience","CognitiveScience"]
    terms = ["working memory","cognitive bias","neuroplasticity"]

    rows = []
    for s in hot_subs:
        rows += [_to_row(p) for p in reddit.subreddit(s).hot(limit=50)]
    scope = "+".join(search_subs)
    for t in terms:
        rows += [_to_row(p, q=t) for p in reddit.subreddit(scope).search(t, limit=100)]

    df = pd.DataFrame(rows)
    for c in REQUIRED:
        if c not in df.columns:
            df[c] = None
    df = df.drop_duplicates(subset=["permalink"])
    df = df[REQUIRED + [c for c in df.columns if c not in REQUIRED]]
    df.to_csv("reddit_data.csv", index=False)
    print(f"Wrote {len(df)} rows → reddit_data.csv")

if __name__ == "__main__":
    main()
