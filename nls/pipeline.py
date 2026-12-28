"""Northlight Brief: trending story -> script -> voice + video -> YouTube (private) -> phone alert.

Usage:
  python -m nls.pipeline                 # full run (needs API keys)
  python -m nls.pipeline --sample samples/tennessee_chase.json --no-upload   # offline test
"""
import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone

from . import notify, render, script as scriptmod, trends

STATE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "state", "posted.json")


def load_state():
    try:
        with open(STATE) as f:
            return json.load(f)
    except FileNotFoundError:
        return {"posted": []}


def save_state(st):
    cutoff = (datetime.now(timezone.utc) - timedelta(days=10)).isoformat()
    st["posted"] = [p for p in st["posted"] if p["at"] >= cutoff][-200:]
    with open(STATE, "w") as f:
        json.dump(st, f, indent=1)


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def already_done(st, query, topic_key=None):
    q = set(norm(query).split())
    for p in st["posted"]:
        if topic_key and p.get("topic_key") == topic_key:
            return True
        pq = set(norm(p["query"]).split())
        if q and pq and len(q & pq) / len(q | pq) >= 0.6:
            return True
    return False


BAD_QUERY = re.compile(r"near me|weather|lottery|powerball|mega millions|login|sign in|horoscope|obituar", re.I)


def usable(q):
    return q.isascii() and len(q) >= 3 and not BAD_QUERY.search(q)


def pick_story(st, geo):
    llm_errors = 0
    if not (os.getenv("GEMINI_API_KEY", "").strip() or os.getenv("ANTHROPIC_API_KEY", "").strip()):
        raise RuntimeError("No LLM key: add the GEMINI_API_KEY repository secret")
    for tr in trends.google_trends(geo=geo, limit=30):
        if not usable(tr["query"]) or already_done(st, tr["query"]):
            continue
        print(f"[trend] {tr['query']} (~{tr['traffic']})")
        sources = trends.gather_sources(tr)
        if not sources:
            print("  skip: fewer than 2 readable sources"); continue
        try:
            sc = scriptmod.write_script(tr, sources)
        except Exception as e:
            print("  skip: script error", e); llm_errors += 1
            if llm_errors >= 2:
                raise RuntimeError(f"LLM keeps failing: {e}")
            continue
        if sc.get("skip"):
            print("  skip:", sc.get("reason")); continue
        if already_done(st, tr["query"], sc.get("topic_key")):
            continue
        sc["_query"] = tr["query"]
        sc["_urls"] = [s["url"] for s in sources]
        return sc
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", help="use a script JSON instead of fetching trends")
    ap.add_argument("--no-upload", action="store_true")
    ap.add_argument("--geo", default=os.getenv("TRENDS_GEO", "US"))
    ap.add_argument("--out", default="out")
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    if not a.no_upload and not os.getenv("NTFY_TOPIC", "").strip() and os.getenv("PUBLISH_MODE", "phone") != "api":
        raise RuntimeError("NTFY_TOPIC secret is missing, so the video could not be sent to your phone")
    st = load_state()
    if a.sample:
        with open(a.sample) as f:
            sc = json.load(f)
        sc.setdefault("_query", sc.get("topic_key", "sample"))
    else:
        sc = pick_story(st, a.geo)
        if not sc:
            notify.push("Northlight Brief", "No safe trending story found this run.")
            print("no story"); return 0

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M")
    mp4 = os.path.join(a.out, f"short_{stamp}.mp4")
    with open(os.path.join(a.out, f"script_{stamp}.json"), "w") as f:
        json.dump(sc, f, indent=1)
    t0 = time.time()
    dur = render.render(sc, os.path.join(a.out, "work"), mp4)
    print(f"[render] {mp4} {dur:.1f}s video in {time.time() - t0:.0f}s")
    if dur > 59.5:
        print("warning: longer than 60 s, YouTube may not treat it as a Short")

    if a.no_upload:
        return 0
    mode = os.getenv("PUBLISH_MODE", "phone")
    entry = {"at": datetime.now(timezone.utc).isoformat(), "query": sc["_query"],
             "topic_key": sc.get("topic_key"), "title": sc["title"]}
    if mode == "api":
        from .upload import upload
        vid = upload(mp4, sc)
        entry["video_id"] = vid
        notify.push("New Short ready to review", f"{sc['title']}\nCheck the facts, then set it to Public.",
                    f"https://studio.youtube.com/video/{vid}/edit", "high")
        print(f"[upload] https://youtube.com/shorts/{vid}")
    else:
        # phone mode: send the video + ready-to-paste text; you post it in the YouTube app.
        text = (f"TITLE:\n{sc['title']}\n\nDESCRIPTION:\n{sc['description']}\n\nSources: "
                + ", ".join(sc.get("source_names", [])) + "\n\n" + " ".join(sc.get("hashtags", ["#Shorts"]))
                + "\n\nAudience: Not made for kids. Check facts: " + " ".join(sc.get("_urls", [])[:3]))
        notify.push("New Short ready: " + sc["title"][:60], text, priority="high")
        notify.send_video(mp4, f"northlight_{stamp}.mp4", "Northlight video file")
        print("[phone] sent to ntfy")
    st["posted"].append(entry)
    save_state(st)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        notify.push("Northlight Brief run failed", str(e)[:300], priority="high")
        raise
