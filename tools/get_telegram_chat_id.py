"""Findet deine Telegram-Chat-ID.

Vorher: deinem neuen Bot in Telegram „/start“ schreiben.
"""
import requests

token = input("TELEGRAM_BOT_TOKEN: ").strip()
updates = requests.get(f"https://api.telegram.org/bot{token}/getUpdates", timeout=30).json()
chats = {u["message"]["chat"]["id"] for u in updates.get("result", []) if "message" in u}
if not chats:
    raise SystemExit("Keine Nachricht gefunden – schreib dem Bot erst /start und starte das Skript neu.")
for c in chats:
    print("TELEGRAM_CHAT_ID =", c)
