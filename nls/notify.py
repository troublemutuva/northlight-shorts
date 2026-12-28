"""Phone push notifications through ntfy.sh (free, no account: install the ntfy app and subscribe to your topic)."""
import os

import requests


def push(title, message, url=None, priority="default"):
    topic = os.getenv("NTFY_TOPIC")
    if not topic:
        print(f"[notify] {title}: {message} {url or ''}")
        return
    headers = {"Title": title.encode("utf-8"), "Priority": priority, "Tags": "tv"}
    if url:
        headers["Click"] = url
        headers["Actions"] = f"view, Open in Studio, {url}"
    try:
        requests.post(f"https://ntfy.sh/{topic}", data=message.encode("utf-8"), headers=headers, timeout=20)
    except Exception as e:
        print("[notify] failed:", e)


def push_file(path, filename, title="Northlight Brief"):
    """Send a file (up to 15 MB on ntfy.sh) as a push attachment you can download on your phone."""
    topic = os.getenv("NTFY_TOPIC")
    if not topic:
        print(f"[notify] file ready: {path}")
        return
    with open(path, "rb") as f:
        r = requests.put(f"https://ntfy.sh/{topic}", data=f,
                         headers={"Filename": filename, "Title": title.encode("ascii", "ignore").decode() or "Northlight Brief",
                                  "Tags": "movie_camera"}, timeout=120)
    if not r.ok:
        raise RuntimeError(f"ntfy rejected the video ({r.status_code}): {r.text[:150]}")


def send_video(path, filename, title):
    """Prefer a GitHub Release link (no size limit); fall back to an ntfy attachment."""
    from . import delivery
    if delivery.available():
        tag = "short-" + os.path.splitext(filename)[0].replace("_", "-")
        url = delivery.publish(path, tag, title)
        topic = os.getenv("NTFY_TOPIC")
        if topic:
            requests.post(f"https://ntfy.sh/{topic}", data=f"Tap to download: {filename}".encode(),
                          headers={"Title": title.encode("ascii", "ignore").decode() or "Video file",
                                   "Attach": url, "Filename": filename, "Click": url, "Tags": "movie_camera"},
                          timeout=30).raise_for_status()
        print("[video]", url)
        return url
    push_file(path, filename, title)
