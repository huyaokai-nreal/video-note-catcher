from __future__ import annotations

import json
import os
import re
from pathlib import Path

from .models import SubtitleSegment, Transcript

_TIME_RE = re.compile(
    r"^(?P<start>\d{1,2}:\d{2}:\d{2}[,.]\d{3})\s+-->\s+(?P<end>\d{1,2}:\d{2}:\d{2}[,.]\d{3})"
)
_TAG_RE = re.compile(r"<[^>]+>")


def parse_subtitle_file(path: Path) -> Transcript:
    suffix = path.suffix.lower()
    if suffix == ".json3":
        return _parse_json3(path)
    return _parse_text_subtitle(path)


def _parse_text_subtitle(path: Path) -> Transcript:
    segments: list[SubtitleSegment] = []
    current_start: float | None = None
    current_end: float | None = None
    current_lines: list[str] = []

    def flush() -> None:
        nonlocal current_start, current_end, current_lines
        if current_start is None or not current_lines:
            current_lines = []
            return
        text = " ".join(current_lines).strip()
        if text:
            segments.append(SubtitleSegment(start=current_start, end=current_end, text=text))
        current_start = None
        current_end = None
        current_lines = []

    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.upper() == "WEBVTT" or line.isdigit():
            if not line:
                flush()
            continue
        match = _TIME_RE.match(line)
        if match:
            flush()
            current_start = _parse_timestamp(match.group("start"))
            current_end = _parse_timestamp(match.group("end"))
            continue
        line = _TAG_RE.sub("", line).strip()
        if line:
            current_lines.append(line)
    flush()

    segments = _dedupe_adjacent_segments(segments)
    text = "\n".join(segment.text for segment in segments)
    return Transcript(text=text, source=str(path), language=_guess_language_from_name(path.name), segments=segments)


def _parse_json3(path: Path) -> Transcript:
    data = json.loads(path.read_text(encoding="utf-8"))
    segments: list[SubtitleSegment] = []
    for event in data.get("events", []):
        parts = event.get("segs") or []
        text = "".join(part.get("utf8", "") for part in parts).strip()
        if text:
            start = float(event.get("tStartMs") or 0) / 1000
            duration = event.get("dDurationMs")
            end = start + float(duration) / 1000 if duration is not None else None
            segments.append(SubtitleSegment(start=start, end=end, text=text))
    segments = _dedupe_adjacent_segments(segments)
    text = "\n".join(segment.text for segment in segments)
    return Transcript(text=text, source=str(path), language=_guess_language_from_name(path.name), segments=segments)


def _parse_timestamp(value: str) -> float:
    hours, minutes, seconds = value.replace(",", ".").split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def _dedupe_adjacent_segments(segments: list[SubtitleSegment]) -> list[SubtitleSegment]:
    out: list[SubtitleSegment] = []
    last = None
    for segment in segments:
        if segment.text != last:
            out.append(segment)
        last = segment.text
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
