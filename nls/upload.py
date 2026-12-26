"""Upload a Short to YouTube with the Data API v3 (OAuth refresh token)."""
import os

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def youtube(prefix="YT_"):
    creds = Credentials(
        token=None,
        refresh_token=os.environ[prefix + "REFRESH_TOKEN"],
        client_id=os.environ.get(prefix + "CLIENT_ID") or os.environ["YT_CLIENT_ID"],
        client_secret=os.environ.get(prefix + "CLIENT_SECRET") or os.environ["YT_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=SCOPES,
    )
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def upload_video(path, title, description, tags, category, made_for_kids, prefix="YT_", privacy=None):
    body = {
        "snippet": {"title": title[:100], "description": description[:4900], "tags": tags[:12],
                    "categoryId": category, "defaultLanguage": "en", "defaultAudioLanguage": "en"},
        "status": {"privacyStatus": privacy or os.getenv("YT_PRIVACY", "private"),
                   "selfDeclaredMadeForKids": made_for_kids, "containsSyntheticMedia": False},
    }
    req = youtube(prefix).videos().insert(part="snippet,status", body=body,
                                          media_body=MediaFileUpload(path, mimetype="video/mp4", resumable=True, chunksize=4 * 1024 * 1024))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    return resp["id"]


def upload(path, script, privacy=None):
    tags = [h.lstrip("#") for h in script.get("hashtags", [])][:12]
    desc = (script["description"].strip()
            + "\n\nSources: " + ", ".join(script.get("source_names", []))
            + ". Anyone accused of a crime is presumed innocent until proven guilty."
            + "\n\nSubscribe to Northlight Brief for today's biggest stories in 60 seconds."
            + "\n\n" + " ".join(script.get("hashtags", ["#Shorts"])))
    return upload_video(path, script["title"], desc, tags, "25", False, "YT_", privacy)
