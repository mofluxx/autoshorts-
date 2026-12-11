"""Schickt das fertige Video + Texte zum Kopieren an deinen Telegram-Bot."""
import os

import requests


def send(video: str, data: dict):
    url = f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}"
    chat = os.environ["TELEGRAM_CHAT_ID"]
    tags = " ".join(data["hashtags"])

    with open(video, "rb") as f:
        r = requests.post(f"{url}/sendVideo", timeout=300, files={"video": f},
                          data={"chat_id": chat, "supports_streaming": "true",
                                "caption": f"🎬 Neues Short: {data['title']}\n\nUnten die Texte zum Kopieren (lange drücken → Kopieren)."})
    r.raise_for_status()

    messages = [
        f"{data['title']} {tags}",                                  # TikTok-Caption
        f"{data['title']} #Shorts"[:100],                           # YouTube-Titel
        f"{data['description']}\n\n{tags}",                         # YouTube-Beschreibung
        "✅ Beim Posten: KI-Kennzeichnung einschalten\n"
        "• TikTok: Weitere Optionen → „KI-generierter Inhalt“\n"
        "• YouTube: „Veränderte oder synthetische Inhalte“ → Ja",
    ]
    labels = ["📱 TikTok-Caption:", "▶️ YouTube-Titel:", "▶️ YouTube-Beschreibung:", ""]
    for label, text in zip(labels, messages):
        if label:
            requests.post(f"{url}/sendMessage", json={"chat_id": chat, "text": label}, timeout=30)
        requests.post(f"{url}/sendMessage", json={"chat_id": chat, "text": text}, timeout=30).raise_for_status()
