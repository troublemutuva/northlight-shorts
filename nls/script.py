"""Turn source articles into a Short script (JSON) with an LLM.

Providers: Gemini (free tier, default) or Anthropic. Set GEMINI_API_KEY or ANTHROPIC_API_KEY.
"""
import json
import os
import re
from datetime import datetime, timezone

import requests

SYSTEM = """You write scripts for Northlight Brief, a YouTube Shorts news channel: today's biggest stories in under 60 seconds.

Rules you must follow:
- Use ONLY facts stated in the provided source articles. Never invent names, numbers, quotes, dates or places.
- Every fact must appear in at least one source; facts about accused people must be attributed ("police say", "according to ...").
- Anyone charged or accused is "accused" / "charged"; say charges are allegations. Never call them guilty.
- Neutral tone. No opinions, no predictions, no political endorsement, no sensationalism beyond the facts.
- Do not quote articles word for word; write in your own words.
- Do not name or describe minors involved in crimes, victims of sexual crimes, or private people who have died unless officials named them AND it is essential. Never include graphic detail.
- If the story is mainly rumour, unconfirmed, about a minor, sexual violence, suicide, or medical misinformation, or the sources disagree on key facts, return {"skip": true, "reason": "..."}.

Output ONE JSON object, no markdown, with this shape:
{
 "skip": false,
 "topic_key": "short-lowercase-slug-of-the-story",
 "category": "US NEWS | WORLD | BUSINESS | TECH | SPORT | ENTERTAINMENT | SCIENCE",
 "breaking": true/false,               // true for crime, disasters, emergencies
 "date_label": "DEC 24, 2026",          // date the event happened, uppercase
 "hook": {
   "banner": "2-3 WORD BANNER",          // e.g. "POLICE CHASE", "MARKET CRASH"
   "lines": ["LINE ONE.", "BIG NUMBER/PHRASE", "LINE THREE."],  // each <= 16 characters, uppercase
   "narration": "One punchy sentence (<= 14 words) that matches the lines."
 },
 "scenes": [                            // 4 to 6 scenes
   {"type": "headline", "kicker": "PLACE OR CONTEXT", "big": "<= 10 chars", "sub": "<= 18 chars", "narration": "..."},
   {"type": "person",   "kicker": "WHO", "big": "Name or role (<= 18 chars)", "sub": "detail", "tag": "SHORT ACTION TAG", "narration": "..."},
   {"type": "number",   "kicker": "LABEL", "value": "90+", "unit": "MPH", "sub": "context", "narration": "..."},
   {"type": "cards",    "kicker": "TITLE", "items": [{"main": "<= 26 chars", "sub": "<= 32 chars"}], "narration": "..."},   // 2-4 items
   {"type": "list",     "kicker": "TITLE", "items": ["<= 28 chars", "..."], "note": "optional pill e.g. ALLEGATIONS — NOT CONVICTIONS", "narration": "..."}
 ],
 "outro_narration": "Follow Northlight Brief for the biggest stories, in sixty seconds.",
 "title": "YouTube title <= 70 chars, no hashtags, no clickbait lies",
 "description": "2-3 sentences summarising the story in your own words.",
 "hashtags": ["#Shorts", "#...", "#..."],
 "source_names": ["Outlet A", "Outlet B"]
}
Narration: plain spoken English, numbers written as digits, total narration (hook + scenes + outro) 95-135 words so the video is 40-55 seconds.
"""


def _user_prompt(trend, sources):
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    parts = [f"Today (UTC) is {today}. Trending search: {trend['query']}.", "Source articles:"]
    for i, s in enumerate(sources, 1):
        parts.append(f"\n[{i}] {s['source']} — {s['title']}\nURL: {s['url']}\n{s['text']}")
    return "\n".join(parts)


def _extract_json(text):
    text = text.strip()
    text = re.sub(r"^```(json)?|```$", "", text, flags=re.M).strip()
    start, end = text.find("{"), text.rfind("}")
    return json.loads(text[start:end + 1])


def call_llm(system, user):
    if os.getenv("ANTHROPIC_API_KEY"):
        r = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01",
                     "content-type": "application/json"},
            json={"model": os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5"), "max_tokens": 2500,
                  "system": system, "messages": [{"role": "user", "content": user}]},
            timeout=120)
        r.raise_for_status()
        return "".join(b.get("text", "") for b in r.json()["content"])
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("GEMINI_API_KEY secret is missing or empty")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        headers={"x-goog-api-key": key},
        json={"systemInstruction": {"parts": [{"text": system}]},
              "contents": [{"role": "user", "parts": [{"text": user}]}],
              "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4}},
        timeout=120)
    r.raise_for_status()
    return r.json()["candidates"][0]["content"]["parts"][0]["text"]


def validate(s):
    """Basic sanity checks; raises ValueError if the script is unusable."""
    if s.get("skip"):
        return s
    for k in ("hook", "scenes", "title", "description", "topic_key"):
        if k not in s:
            raise ValueError(f"missing {k}")
    if not 3 <= len(s["scenes"]) <= 7:
        raise ValueError("bad scene count")
    words = len(s["hook"]["narration"].split()) + len(s.get("outro_narration", "").split())
    words += sum(len(sc.get("narration", "").split()) for sc in s["scenes"])
    if not 70 <= words <= 170:
        raise ValueError(f"narration length {words} words")
    s["title"] = s["title"].replace("#", "")[:95]
    s.setdefault("outro_narration", "Follow Northlight Brief for the biggest stories, in sixty seconds.")
    return s


def write_script(trend, sources, retries=2):
    user = _user_prompt(trend, sources)
    last = None
    for _ in range(retries + 1):
        try:
            return validate(_extract_json(call_llm(SYSTEM, user)))
        except Exception as e:  # retry on bad JSON / validation
            last = e
            user += f"\n\nYour previous answer was rejected: {e}. Return valid JSON following every rule."
    raise RuntimeError(f"script generation failed: {last}")
