# AutoShorts – tägliche KI-Fakten-Shorts aufs Handy

**Ablauf (täglich automatisch auf GitHub Actions):**
Claude schreibt Thema + Skript → Edge-TTS spricht es (deutsche KI-Stimme) → Pexels liefert Hochkant-Clips → ffmpeg schneidet 1080×1920 + große Untertitel → **Telegram schickt dir Video + Titel/Beschreibung/Hashtags zum Kopieren** → du postest selbst auf TikTok + YouTube.

## Setup (ca. 30 Min., kein PC-Python nötig)

1. **Repo:** neues *privates* GitHub-Repo, alle Dateien hochladen (Ordner `.github` prüfen!).
2. **Keys:**
   - `ANTHROPIC_API_KEY` – console.anthropic.com (5 $ Guthaben reichen monatelang)
   - `PEXELS_API_KEY` – pexels.com/api (kostenlos)
3. **Telegram-Bot:**
   - In Telegram `@BotFather` öffnen → `/newbot` → Name + Benutzername (muss auf `bot` enden) → Token kopieren = `TELEGRAM_BOT_TOKEN`
   - Deinem neuen Bot `/start` schreiben
   - Im Browser öffnen: `https://api.telegram.org/bot<TOKEN>/getUpdates` → bei `"chat":{"id":` steht die Zahl = `TELEGRAM_CHAT_ID`
4. **GitHub:** Settings → Secrets and variables → Actions → Secrets:
   `ANTHROPIC_API_KEY, PEXELS_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID`
   Settings → Actions → General → Workflow permissions → **Read and write**
5. **Test:** Actions → *Daily Short* → *Run workflow* → nach ca. 5 Min. ist das Video in Telegram.

## Täglich posten (1–2 Min.)
Video in Telegram öffnen → Teilen → TikTok / YouTube → Texte aus den Nachrichten kopieren → **KI-Kennzeichnung einschalten** → posten.

## Anpassen
| Was | Wo |
|---|---|
| Uhrzeit | `cron` in `.github/workflows/daily-short.yml` (UTC) |
| Kanalname / Nische | Variables `CHANNEL_NAME`, `CHANNEL_NICHE` |
| Stimme / Tempo | Env `TTS_VOICE` (`de-DE-KillianNeural`, `de-DE-KatjaNeural` …), `TTS_RATE` |
| Prompt / Länge | `pipeline/script_gen.py` |
| Untertitel-Look | `Style:`-Zeile in `pipeline/render.py` |

## Später optional: vollautomatischer Upload
`pipeline/youtube.py` + `pipeline/tiktok.py` sind noch drin. Sie laufen nur, wenn die Secrets `YT_*` bzw. `TIKTOK_*` gesetzt sind (Tokens über `tools/`). Dafür sind API-Audits bei Google und TikTok nötig.
