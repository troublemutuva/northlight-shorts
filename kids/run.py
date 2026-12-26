"""Kiddie-Nursery Rhymes: make one toddler Short per run (format rotates through the day) and deliver it.

  python -m kids.run                 # pick format by time slot, deliver (phone or api mode)
  python -m kids.run --format count --no-upload
"""
import argparse
import json
import os
import random
import sys
from datetime import datetime, timedelta, timezone

from nls import notify
from . import shorts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "state", "kids_posted.json")
ROTATION = ["animals", "count", "colors"]

HASHTAGS = {"animals": ["#Shorts", "#AnimalSounds", "#Toddlers", "#KidsLearning", "#Preschool"],
            "count": ["#Shorts", "#Counting", "#LearnNumbers", "#Toddlers", "#KidsLearning"],
            "colors": ["#Shorts", "#LearnColors", "#Toddlers", "#KidsLearning", "#Preschool"]}
BLURB = {"animals": "Can your little one guess which animal is hiding? Watch the shadow, count 3-2-1, and hear what each animal says!",
         "count": "Count along with us! A gentle counting game for toddlers and preschoolers learning their numbers.",
         "colors": "What colour is it? A bright, simple colours game for toddlers and preschoolers."}


def load():
    try:
        return json.load(open(STATE))
    except FileNotFoundError:
        return {"posted": []}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--format", choices=ROTATION)
    ap.add_argument("--no-upload", action="store_true")
    ap.add_argument("--out", default="out")
    a = ap.parse_args()
    now = datetime.now(timezone.utc)
    fmt = a.format or ROTATION[min(2, now.hour // 8)]  # ~03 UTC animals, ~09 count, ~15 colors
    st = load()
    recent = {p["key"] for p in st["posted"]}
    os.makedirs(a.out, exist_ok=True)
    mp4 = os.path.join(a.out, f"kids_{fmt}_{now:%Y%m%d_%H%M}.mp4")
    for attempt in range(12):  # avoid repeating the same item set
        seed = random.randrange(10**9)
        segs, meta = shorts.plan(fmt, random.Random(seed))
        if meta["key"] not in recent:
            break
    meta = shorts.render(fmt, mp4, os.path.join(a.out, "kwork"), seed=seed)
    print(f"[kids] {mp4} {meta['duration']:.1f}s  {meta['title']}")
    if a.no_upload:
        return 0
    desc = (BLURB[fmt] + "\n\nNew toddler Shorts every day on Kiddie-Nursery Rhymes. Subscribe for more fun!\n\n"
            + " ".join(HASHTAGS[fmt]))
    if os.getenv("KIDS_PUBLISH_MODE", os.getenv("PUBLISH_MODE", "phone")) == "api":
        from nls.upload import upload_video
        vid = upload_video(mp4, meta["title"], desc, [h.lstrip("#") for h in HASHTAGS[fmt]], "27", True, "KIDS_YT_")
        notify.push("Kiddie Short ready to review", meta["title"], f"https://studio.youtube.com/video/{vid}/edit", "high")
    else:
        notify.push("Kiddie Short ready: " + meta["title"][:50],
                    f"TITLE:\n{meta['title']}\n\nDESCRIPTION:\n{desc}\n\nAudience: YES, made for kids.", priority="high")
        notify.push_file(mp4, os.path.basename(mp4), "Kiddie video file")
    cutoff = (now - timedelta(days=14)).isoformat()
    st["posted"] = [p for p in st["posted"] if p["at"] >= cutoff] + [{"at": now.isoformat(), "key": meta["key"], "title": meta["title"]}]
    json.dump(st, open(STATE, "w"), indent=1)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        notify.push("Kiddie Short run failed", str(e)[:300], priority="high")
        raise
