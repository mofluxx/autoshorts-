"""Lädt passende Hochkant-Stockvideos von Pexels (kostenlos, kommerziell nutzbar)."""
import os

import requests

API = "https://api.pexels.com/videos/search"


def _best_file(video: dict):
    files = [f for f in video["video_files"]
             if f.get("width") and f.get("height") and f["height"] > f["width"] and f["height"] >= 1280]
    if not files:
        return None
    return min(files, key=lambda f: abs(f["height"] - 1920))["link"]


def fetch(keywords: list[str], workdir: str) -> list[str]:
    headers = {"Authorization": os.environ["PEXELS_API_KEY"]}
    used_ids, paths = set(), []
    for i, kw in enumerate(keywords):
        r = requests.get(API, headers=headers, timeout=30,
                         params={"query": kw, "orientation": "portrait", "per_page": 15, "size": "medium"})
        r.raise_for_status()
        for video in r.json().get("videos", []):
            if video["id"] in used_ids or video.get("duration", 0) < 4:
                continue
            link = _best_file(video)
            if not link:
                continue
            path = os.path.join(workdir, f"clip_{i}.mp4")
            with requests.get(link, stream=True, timeout=120) as dl:
                dl.raise_for_status()
                with open(path, "wb") as f:
                    for part in dl.iter_content(1 << 20):
                        f.write(part)
            used_ids.add(video["id"])
            paths.append(path)
            break
    if len(paths) < 3:
        raise RuntimeError(f"Zu wenige Clips gefunden ({len(paths)}) für: {keywords}")
    return paths
