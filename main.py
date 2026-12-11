"""AutoShorts – erstellt täglich ein Fakten-Short und schickt es per Telegram aufs Handy.
(Automatischer Upload zu YouTube/TikTok optional, wenn die Tokens gesetzt sind.)

Lokal testen ohne Upload:  python main.py --no-upload
"""
import datetime as dt
import json
import os
import sys
import tempfile

from pipeline import broll, render, script_gen, telegram, tiktok, tts, youtube

USED = os.path.join(os.path.dirname(__file__), "data", "topics_used.json")


def main():
    no_upload = "--no-upload" in sys.argv
    os.makedirs("output", exist_ok=True)
    used = json.load(open(USED, encoding="utf-8"))

    data = script_gen.generate(used)
    print(f"Thema: {data['topic']}\nTitel: {data['title']}\n")

    stamp = dt.datetime.now().strftime("%Y-%m-%d_%H%M")
    out = os.path.join("output", f"short_{stamp}.mp4")
    with tempfile.TemporaryDirectory() as work:
        mp3 = os.path.join(work, "voice.mp3")
        words = tts.synthesize(data["script"], mp3)
        clips = broll.fetch(data["broll_keywords"], work)
        render.render(clips, mp3, words, work, out)
    json.dump(data, open(out.replace(".mp4", ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"Video fertig: {out}")

    used.append(data["topic"])
    json.dump(used, open(USED, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    if no_upload:
        return
    tags = " ".join(data["hashtags"])
    errors = []
    if os.getenv("TELEGRAM_BOT_TOKEN"):
        try:
            telegram.send(out, data)
            print("Telegram: Video + Texte gesendet")
        except Exception as e:  # noqa: BLE001
            errors.append(f"Telegram: {e}")
    # Optional: automatischer Upload, nur wenn die Tokens als Secrets gesetzt sind
    if os.getenv("YT_REFRESH_TOKEN"):
        try:
            vid = youtube.upload(out, data["title"], f"{data['description']}\n\n{tags}", data["hashtags"])
            print(f"YouTube: https://youtube.com/shorts/{vid}")
        except Exception as e:  # noqa: BLE001
            errors.append(f"YouTube: {e}")
    if os.getenv("TIKTOK_REFRESH_TOKEN"):
        try:
            pid = tiktok.upload(out, f"{data['title']} {tags}")
            print(f"TikTok: gesendet (publish_id {pid})")
        except Exception as e:  # noqa: BLE001
            errors.append(f"TikTok: {e}")
    if errors:
        print("\n".join(errors))
        sys.exit(1)


if __name__ == "__main__":
    main()
