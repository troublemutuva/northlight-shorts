"""Host finished videos as GitHub Release downloads, so phone alerts carry a link instead of a big attachment."""
import os

import requests

API = "https://api.github.com"
KEEP = int(os.getenv("KEEP_RELEASES", "30"))


def _h():
    return {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"}


def available():
    return bool(os.getenv("GITHUB_TOKEN") and os.getenv("GITHUB_REPOSITORY"))


def publish(path, tag, title):
    """Create a release `tag` with the video attached and return its download URL."""
    repo = os.environ["GITHUB_REPOSITORY"]
    r = requests.post(f"{API}/repos/{repo}/releases", headers=_h(), timeout=30,
                      json={"tag_name": tag, "name": title[:120], "body": "Auto-generated Short. Delete any time.",
                            "make_latest": "false"})
    r.raise_for_status()
    rel = r.json()
    name = os.path.basename(path)
    with open(path, "rb") as f:
        u = requests.post(f"https://uploads.github.com/repos/{repo}/releases/{rel['id']}/assets?name={name}",
                          headers={**_h(), "Content-Type": "video/mp4"}, data=f, timeout=300)
    u.raise_for_status()
    prune(repo)
    return u.json()["browser_download_url"]


def prune(repo):
    """Delete old auto releases (and their tags), keeping the newest KEEP."""
    try:
        rels = requests.get(f"{API}/repos/{repo}/releases?per_page=100", headers=_h(), timeout=30).json()
        auto = [x for x in rels if x["tag_name"].startswith("short-")]
        auto.sort(key=lambda x: x["created_at"], reverse=True)
        for x in auto[KEEP:]:
            requests.delete(f"{API}/repos/{repo}/releases/{x['id']}", headers=_h(), timeout=30)
            requests.delete(f"{API}/repos/{repo}/git/refs/tags/{x['tag_name']}", headers=_h(), timeout=30)
    except Exception as e:
        print("[delivery] prune failed:", e)
