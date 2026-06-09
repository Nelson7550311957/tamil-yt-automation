"""
Run this ONCE on your local PC to authenticate with YouTube.
It will create token.json which GitHub Actions will use.

Steps:
1. Go to https://console.cloud.google.com
2. Create a project → Enable YouTube Data API v3
3. Create OAuth 2.0 credentials → Desktop App
4. Download as client_secrets.json → put in this folder
5. Run: python authenticate.py
6. A browser window opens → login to your Google account → Allow
7. token.json is created → upload it as a GitHub Secret
"""

import os
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def authenticate():
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "client_secrets.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as f:
            f.write(creds.to_json())

    print("✅ Authentication successful! token.json created.")
    print("📋 Next: Copy the contents of token.json as a GitHub Secret named YOUTUBE_TOKEN")

if __name__ == "__main__":
    authenticate()
