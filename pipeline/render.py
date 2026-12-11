"""Schneidet Clips auf 1080x1920, legt Stimme drunter und brennt große Untertitel ein (ffmpeg)."""
import os
import subprocess


def _run(cmd, cwd=None):
    subprocess.run(cmd, cwd=cwd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def duration(path: str) -> float:
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "default=nw=1:nk=1", path])
    return float(out)


def _ts(sec: float) -> str:
    h, rem = divmod(max(sec, 0), 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def write_ass(words, path: str, total: float, per_line: int = 3):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,DejaVu Sans,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,7,3,2,60,60,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    groups = [words[i:i + per_line] for i in range(0, len(words), per_line)]
    lines = []
    for gi, g in enumerate(groups):
        start = g[0][0]
        end = groups[gi + 1][0][0] if gi + 1 < len(groups) else min(g[-1][1] + 0.4, total)
        text = " ".join(w[2] for w in g).upper().replace("{", "").replace("}", "")
        lines.append(f"Dialogue: 0,{_ts(start)},{_ts(end)},Main,,0,0,0,,{{\\fad(60,0)}}{text}")
    with open(path, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(lines) + "\n")


def render(clips: list[str], voice_mp3: str, words, workdir: str, out_path: str):
    total = duration(voice_mp3) + 0.3
    seg = total / len(clips)
    vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,format=yuv420p"
    parts = []
    for i, clip in enumerate(clips):
        part = os.path.join(workdir, f"part_{i}.mp4")
        _run(["ffmpeg", "-y", "-stream_loop", "-1", "-i", clip, "-t", f"{seg:.3f}", "-vf", vf, "-an",
              "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", part])
        parts.append(part)
    with open(os.path.join(workdir, "list.txt"), "w") as f:
        f.writelines(f"file '{os.path.basename(p)}'\n" for p in parts)
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "video.mp4"], cwd=workdir)

    write_ass(words, os.path.join(workdir, "subs.ass"), total)
    _run(["ffmpeg", "-y", "-i", "video.mp4", "-i", os.path.abspath(voice_mp3), "-vf", "ass=subs.ass",
          "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
          "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.3f}", "-movflags", "+faststart",
          os.path.abspath(out_path)], cwd=workdir)
    return out_path
