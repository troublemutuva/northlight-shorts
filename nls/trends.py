"""Find trending stories and gather source articles for them."""
import re
import xml.etree.ElementTree as ET
from urllib.parse import quote_plus

import requests

UA = {"User-Agent": "Mozilla/5.0 (NorthlightBrief bot; +https://www.youtube.com/@NorthlightBrief)"}
HT = "{https://trends.google.com/trending/rss}"


def google_trends(geo="US", limit=20):
    """Trending searches from Google Trends RSS, each with the news items Google attached."""
    r = requests.get(f"https://trends.google.com/trending/rss?geo={geo}", headers=UA, timeout=30)
    r.raise_for_status()
    root = ET.fromstring(r.content)
    out = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        traffic = (item.findtext(f"{HT}approx_traffic") or "0").replace("+", "").replace(",", "")
        news = []
        for n in item.findall(f"{HT}news_item"):
            news.append({
                "title": (n.findtext(f"{HT}news_item_title") or "").strip(),
                "url": (n.findtext(f"{HT}news_item_url") or "").strip(),
                "source": (n.findtext(f"{HT}news_item_source") or "").strip(),
            })
        try:
            traffic_n = int(re.sub(r"\D", "", traffic) or 0)
        except ValueError:
            traffic_n = 0
        out.append({"query": title, "traffic": traffic_n, "news": news})
    out.sort(key=lambda x: -x["traffic"])
    return out[:limit]


def google_news(query, limit=8):
    """Recent headlines for a query from Google News RSS (used to find more sources)."""
    url = f"https://news.google.com/rss/search?q={quote_plus(query)}+when:1d&hl=en-US&gl=US&ceid=US:en"
    r = requests.get(url, headers=UA, timeout=30)
    r.raise_for_status()
    root = ET.fromstring(r.content)
    out = []
    for item in list(root.iter("item"))[:limit]:
        src = item.find("source")
        out.append({
            "title": (item.findtext("title") or "").strip(),
            "url": (item.findtext("link") or "").strip(),
            "source": (src.text if src is not None else "").strip(),
        })
    return out


def fetch_text(url, max_chars=6000):
    """Download an article and extract its main text. Returns '' on failure."""
    try:
        import trafilatura
        r = requests.get(url, headers=UA, timeout=25, allow_redirects=True)
        if r.status_code != 200:
            return ""
        txt = trafilatura.extract(r.text, include_comments=False, include_tables=False) or ""
        return txt[:max_chars]
    except Exception:
        return ""


def gather_sources(trend, need=2, max_try=6):
    """Collect article texts from at least `need` different outlets, or return None."""
    candidates = list(trend["news"])
    try:
        candidates += google_news(trend["query"])
    except Exception:
        pass
    seen_src, sources = set(), []
    for c in candidates[: max_try + len(trend["news"])]:
        src = c["source"].lower()
        if not c["url"] or src in seen_src:
            continue
        text = fetch_text(c["url"])
        if len(text) < 600:
            continue
        seen_src.add(src)
        sources.append({**c, "text": text})
        if len(sources) >= 3:
            break
    return sources if len(sources) >= need else None
