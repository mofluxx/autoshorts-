"""Kostenlose deutsche KI-Stimme (Microsoft Edge TTS) inkl. Wort-Zeitstempeln für Untertitel."""
import asyncio
import os

import edge_tts


async def _run(text: str, out_mp3: str, voice: str, rate: str):
    com = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    words = []
    with open(out_mp3, "wb") as f:
        async for chunk in com.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / 1e7  # 100-ns-Ticks -> Sekunden
                end = (chunk["offset"] + chunk["duration"]) / 1e7
                words.append((start, end, chunk["text"]))
    return words


def synthesize(text: str, out_mp3: str):
    voice = os.getenv("TTS_VOICE", "de-DE-ConradNeural")  # Alternativen: de-DE-KillianNeural, de-DE-KatjaNeural
    rate = os.getenv("TTS_RATE", "+8%")
    return asyncio.run(_run(text, out_mp3, voice, rate))
