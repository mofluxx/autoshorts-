"""Erzeugt Thema + Skript + Metadaten mit der Claude API."""
import json
import os
import re

from anthropic import Anthropic

PROMPT = """Du schreibst Skripte für deutsche YouTube-Shorts und TikToks.
Kanal: "{channel}" – Nische: {niche}

Diese Themen gab es schon (NICHT wiederholen, auch nicht ähnlich):
{used}

Erstelle EIN neues Video. Regeln:
- Nur gut belegte, überprüfbare Fakten. Keine Themen zu Gesundheit, Politik, Religion, Kriegen oder aktuellen News.
- Erster Satz = Hook (max. 10 Wörter), der sofort neugierig macht.
- 110 bis 140 Wörter gesamt (ca. 45 Sekunden), kurze Sätze, gesprochene Sprache, keine Emojis.
- Letzter Satz: kurze Frage an die Zuschauer.

Antworte NUR mit gültigem JSON in genau diesem Format:
{{
  "topic": "kurzes Stichwort zum Thema",
  "title": "Videotitel, max. 70 Zeichen, neugierig machend",
  "script": "der komplette Sprechtext",
  "broll_keywords": ["6 englische Suchbegriffe für Stockvideos, in der Reihenfolge des Skripts"],
  "description": "2 Sätze Beschreibung + 'Quelle: ...'",
  "hashtags": ["#fakten", "#wissen", "3 bis 5 passende weitere"]
}}"""


def generate(used_topics: list[str]) -> dict:
    client = Anthropic()  # liest ANTHROPIC_API_KEY
    prompt = PROMPT.format(
        channel=os.getenv("CHANNEL_NAME", "Fakten in 45 Sekunden"),
        niche=os.getenv("CHANNEL_NICHE", "verblüffende Fakten über Natur, Technik, Weltall, Tiere und Alltag"),
        used="\n".join(f"- {t}" for t in used_topics[-200:]) or "- (noch keine)",
    )
    msg = client.messages.create(
        model=os.getenv("SCRIPT_MODEL", "claude-haiku-5-5"),
        max_tokens=1200,
        messages=[{"role": "user", "content": prompt}],
    )
    text = msg.content[0].text
    data = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
    for key in ("topic", "title", "script", "broll_keywords", "description", "hashtags"):
        if key not in data:
            raise ValueError(f"Feld '{key}' fehlt in der KI-Antwort")
    return data
