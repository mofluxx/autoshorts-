"""Einmalig ausführen: holt den TikTok-Refresh-Token.

Vorher im TikTok-Developer-Portal: App anlegen, Login Kit + Content Posting API hinzufügen,
Scopes user.info.basic, video.publish, video.upload, Redirect-URI eintragen (z. B. deine GitHub-Pages-Seite).
"""
import secrets
import urllib.parse

import requests

key = input("TIKTOK_CLIENT_KEY: ").strip()
secret = input("TIKTOK_CLIENT_SECRET: ").strip()
redirect = input("Redirect-URI (genau wie im Portal): ").strip()

state = secrets.token_hex(8)
url = "https://www.tiktok.com/v2/auth/authorize/?" + urllib.parse.urlencode({
    "client_key": key, "scope": "user.info.basic,video.publish,video.upload",
    "response_type": "code", "redirect_uri": redirect, "state": state})
print("\n1) Diesen Link öffnen und erlauben:\n", url)
back = input("\n2) Komplette Adresse nach der Weiterleitung hier einfügen: ").strip()
code = urllib.parse.parse_qs(urllib.parse.urlparse(back).query)["code"][0]

r = requests.post("https://open.tiktokapis.com/v2/oauth/token/",
                  headers={"Content-Type": "application/x-www-form-urlencoded"},
                  data={"client_key": key, "client_secret": secret, "code": code,
                        "grant_type": "authorization_code", "redirect_uri": redirect}).json()
if "refresh_token" not in r:
    raise SystemExit(f"Fehler: {r}")
print("\nAls GitHub-Secrets eintragen:")
print("TIKTOK_CLIENT_KEY    =", key)
print("TIKTOK_CLIENT_SECRET =", secret)
print("TIKTOK_REFRESH_TOKEN =", r["refresh_token"])
print(f"(gültig ca. {r.get('refresh_expires_in', 0) // 86400} Tage)")
