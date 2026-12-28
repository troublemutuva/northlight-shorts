"""Turn source articles into a Short script (JSON) with an LLM.

Providers: Gemini (free tier, default) or Anthropic. Set GEMINI_API_KEY or ANTHROPIC_API_KEY.
"""
import json
import os
import re
import time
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


_model_cache = {}


def _version(name):
    m = re.search(r"gemini-(\d+(?:\.\d+)?)", name)
    return float(m.group(1)) if m else 0.0


def gemini_models(key):
    """GEMINI_MODEL first if set, then this key's 'flash' models, newest stable first."""
    if "names" in _model_cache:
        return _model_cache["names"]
    r = requests.get("https://generativelanguage.googleapis.com/v1beta/models?pageSize=1000",
                     headers={"x-goog-api-key": key}, timeout=30)
    r.raise_for_status()
    names = [m["name"].split("/", 1)[1] for m in r.json().get("models", [])
             if "generateContent" in m.get("supportedGenerationMethods", [])]
    flash = [n for n in names if n.startswith("gemini-") and "flash" in n
             and not any(x in n for x in ("image", "tts", "audio", "live", "thinking", "exp"))]
    if not flash:
        raise RuntimeError(f"No Gemini flash model available to this key: {names[:10]}")
    # prefer stable (no 'preview'), then highest version, then shortest name (the alias)
    # full Flash models first (better writing), Lite last (bigger free quota); stable before preview
    flash.sort(key=lambda n: ("lite" in n, "preview" in n, -_version(n), len(n)))
    flash = [n for n in flash if "lite" not in n][:3] + [n for n in flash if "lite" in n][:2]
    if os.getenv("GEMINI_MODEL"):
        flash.insert(0, os.environ["GEMINI_MODEL"])
    _model_cache["names"] = flash
    print(f"[llm] models: {flash}")
    return _model_cache["names"]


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
    last = None
    for model in gemini_models(key):
        for wait in (0, 10, 30):  # back off on "busy" errors, then try the next model
            time.sleep(wait)
            try:
                r = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                    headers={"x-goog-api-key": key},
                    json={"systemInstruction": {"parts": [{"text": system}]},
                          "contents": [{"role": "user", "parts": [{"text": user}]}],
                          "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4}},
                    timeout=90)
            except requests.RequestException as e:  # timeout / connection drop: model is overloaded
                last = f"Gemini {model} network error: {e}"
                print("[llm]", last[:160])
                break
            if r.ok:
                try:
                    return r.json()["candidates"][0]["content"]["parts"][0]["text"]
                except (KeyError, IndexError, ValueError):
                    last = f"Gemini {model} returned no text: {r.text[:150]}"
                    break
            last = f"Gemini {model} HTTP {r.status_code}: {r.text[:200]}"
            print("[llm]", last.replace("\n", " ")[:160])
            if r.status_code == 429 and "quota" in r.text.lower():
                break  # daily/minute quota used up for this model: next model
            if r.status_code not in (429, 500, 502, 503, 504):
                break  # not a temporary error: try the next model
    raise RuntimeError(last)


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
        text = call_llm(SYSTEM, user)  # API errors are already retried inside; let them propagate
        try:
            return validate(_extract_json(text))
        except Exception as e:  # retry only on bad JSON / validation
            last = e
            user += f"\n\nYour previous answer was rejected: {e}. Return valid JSON following every rule."
    raise RuntimeError(f"script generation failed: {last}")
