"""Upload zu TikTok über die Content Posting API.

TIKTOK_MODE=direct -> direkt veröffentlichen (vor dem App-Audit nur privat / SELF_ONLY)
TIKTOK_MODE=inbox  -> landet als Entwurf in deiner TikTok-App, du tippst nur noch auf Posten
"""
import os

import requests

API = "https://open.tiktokapis.com/v2"


def _access_token() -> str:
    r = requests.post(f"{API}/oauth/token/", timeout=30,
                      headers={"Content-Type": "application/x-www-form-urlencoded"},
                      data={"client_key": os.environ["TIKTOK_CLIENT_KEY"],
                            "client_secret": os.environ["TIKTOK_CLIENT_SECRET"],
                            "grant_type": "refresh_token",
                            "refresh_token": os.environ["TIKTOK_REFRESH_TOKEN"]})
    j = r.json()
    if "access_token" not in j:
        raise RuntimeError(f"TikTok-Token-Fehler: {j}")
    if j.get("refresh_token") and j["refresh_token"] != os.environ["TIKTOK_REFRESH_TOKEN"]:
        print("::warning::TikTok hat einen NEUEN Refresh-Token ausgegeben – Secret TIKTOK_REFRESH_TOKEN aktualisieren!")
    return j["access_token"]


def upload(path: str, caption: str) -> str:
    size = os.path.getsize(path)
    if size > 64 * 1024 * 1024:
        raise RuntimeError("Video > 64 MB – CRF in render.py erhöhen.")
    h = {"Authorization": f"Bearer {_access_token()}", "Content-Type": "application/json; charset=UTF-8"}
    source = {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": size, "total_chunk_count": 1}

    if os.getenv("TIKTOK_MODE", "direct") == "inbox":
        url, body = f"{API}/post/publish/inbox/video/init/", {"source_info": source}
    else:
        info = requests.post(f"{API}/post/publish/creator_info/query/", headers=h, timeout=30).json()
        options = info.get("data", {}).get("privacy_level_options", ["SELF_ONLY"])
        wanted = os.getenv("TIKTOK_PRIVACY", "PUBLIC_TO_EVERYONE")
        url = f"{API}/post/publish/video/init/"
        body = {"post_info": {"title": caption[:2200],
                              "privacy_level": wanted if wanted in options else "SELF_ONLY",
                              "disable_comment": False, "disable_duet": False, "disable_stitch": False,
                              "is_aigc": True},  # KI-Label
                "source_info": source}

    r = requests.post(url, headers=h, json=body, timeout=30).json()
    if r.get("error", {}).get("code") != "ok":
        raise RuntimeError(f"TikTok-Init-Fehler: {r}")
    with open(path, "rb") as f:
        put = requests.put(r["data"]["upload_url"], data=f.read(), timeout=300,
                           headers={"Content-Type": "video/mp4", "Content-Length": str(size),
                                    "Content-Range": f"bytes 0-{size - 1}/{size}"})
    put.raise_for_status()
    return r["data"]["publish_id"]
