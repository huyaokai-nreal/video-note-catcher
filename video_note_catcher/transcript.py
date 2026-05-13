from __future__ import annotations

import json
import os
import re
from pathlib import Path

from .models import Transcript

_TIME_RE = re.compile(r"^\d{1,2}:\d{2}:\d{2}[,.]\d{3}\s+-->\s+")
_TAG_RE = re.compile(r"<[^>]+>")


def parse_subtitle_file(path: Path) -> Transcript:
    suffix = path.suffix.lower()
    if suffix == ".json3":
        return _parse_json3(path)
    return _parse_text_subtitle(path)


def _parse_text_subtitle(path: Path) -> Transcript:
    lines: list[str] = []
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.upper() == "WEBVTT" or line.isdigit() or _TIME_RE.match(line):
            continue
        line = _TAG_RE.sub("", line).strip()
        if line:
            lines.append(line)
    return Transcript(text="\n".join(_dedupe_adjacent(lines)), source=str(path), language=_guess_language_from_name(path.name))


def _parse_json3(path: Path) -> Transcript:
    data = json.loads(path.read_text(encoding="utf-8"))
    lines: list[str] = []
    for event in data.get("events", []):
        parts = event.get("segs") or []
        text = "".join(part.get("utf8", "") for part in parts).strip()
        if text:
            lines.append(text)
    return Transcript(text="\n".join(_dedupe_adjacent(lines)), source=str(path), language=_guess_language_from_name(path.name))


def _dedupe_adjacent(lines: list[str]) -> list[str]:
    out: list[str] = []
    last = None
    for line in lines:
        if line != last:
            out.append(line)
        last = line
    return out


def _guess_language_from_name(name: str) -> str:
    lowered = name.lower()
    if ".zh" in lowered or "chinese" in lowered:
        return "zh"
    if ".en" in lowered or "english" in lowered:
        return "en"
    return ""


def transcribe_with_openai(audio_path: Path) -> Transcript | None:
    if not os.getenv("OPENAI_API_KEY") and not os.getenv("VOICE_TOOLS_OPENAI_KEY"):
        return None
    try:
        from openai import OpenAI
    except Exception:
        return None
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("VOICE_TOOLS_OPENAI_KEY")
    client = OpenAI(api_key=api_key)
    with audio_path.open("rb") as f:
        result = client.audio.transcriptions.create(model="whisper-1", file=f)
    text = getattr(result, "text", "") or ""
    return Transcript(text=text, source=f"openai:{audio_path}", language="") if text.strip() else None
