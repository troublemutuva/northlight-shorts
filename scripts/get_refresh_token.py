"""Run ONCE on your own computer to get YT_REFRESH_TOKEN for the Northlight Brief channel.

1. Google Cloud Console -> new project -> enable "YouTube Data API v3".
2. OAuth consent screen: External, add yourself as test user, then click "Publish app"
   (in Testing mode refresh tokens expire after 7 days).
3. Credentials -> Create OAuth client ID -> Desktop app -> download JSON as client_secret.json here.
4. pip install google-auth-oauthlib && python scripts/get_refresh_token.py
5. In the browser, sign in and CHOOSE THE NORTHLIGHT BRIEF CHANNEL (not your personal one).
"""
from google_auth_oauthlib.flow import InstalledAppFlow

flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", ["https://www.googleapis.com/auth/youtube.upload"])
creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
print("\nAdd these as GitHub repository secrets:\n")
print("YT_CLIENT_ID     =", creds.client_id)
print("YT_CLIENT_SECRET =", creds.client_secret)
print("YT_REFRESH_TOKEN =", creds.refresh_token)
