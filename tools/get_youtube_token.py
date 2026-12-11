"""Einmalig auf deinem PC ausführen: holt den YouTube-Refresh-Token.

1. client_secret.json (OAuth-Client, Typ "Desktop-App") in diesen Ordner legen
2. python tools/get_youtube_token.py
3. Im Browser mit dem Google-Konto des Kanals anmelden
"""
import json

from google_auth_oauthlib.flow import InstalledAppFlow

flow = InstalledAppFlow.from_client_secrets_file(
    "client_secret.json", scopes=["https://www.googleapis.com/auth/youtube.upload"])
creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
cfg = json.load(open("client_secret.json"))["installed"]
print("\nAls GitHub-Secrets eintragen:")
print("YT_CLIENT_ID     =", cfg["client_id"])
print("YT_CLIENT_SECRET =", cfg["client_secret"])
print("YT_REFRESH_TOKEN =", creds.refresh_token)
