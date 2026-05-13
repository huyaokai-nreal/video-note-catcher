from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from .models import VideoMetadata


class ExtractionError(RuntimeError):
    pass


def _run(cmd: list[str], timeout: int = 120) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, text=True, capture_output=True, timeout=timeout)


def check_ytdlp() -> bool:
    proc = _run(["python", "-m", "yt_dlp", "--version"], timeout=20)
    return proc.returncode == 0


def fetch_metadata(url: str, cookies_from_browser: str | None = None) -> VideoMetadata:
    cmd = ["python", "-m", "yt_dlp", "--dump-single-json", "--no-warnings", url]
    if cookies_from_browser:
        cmd[3:3] = ["--cookies-from-browser", cookies_from_browser]
    proc = _run(cmd, timeout=180)
    if proc.returncode != 0:
        raise ExtractionError(proc.stderr.strip() or proc.stdout.strip() or "yt-dlp metadata extraction failed")
    try:
        data: dict[str, Any] = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise ExtractionError(f"yt-dlp returned invalid JSON: {exc}") from exc
    return VideoMetadata.from_ytdlp(url, data)


def download_subtitles(url: str, out_dir: Path, cookies_from_browser: str | None = None) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    template = str(out_dir / "%(id)s.%(ext)s")
    cmd = [
        "python", "-m", "yt_dlp",
        "--skip-download",
        "--write-subs", "--write-auto-subs",
        "--sub-langs", "zh.*,en.*",
        "--sub-format", "vtt/srt/json3/best",
        "-o", template,
        url,
    ]
    if cookies_from_browser:
        cmd[3:3] = ["--cookies-from-browser", cookies_from_browser]
    proc = _run(cmd, timeout=180)
    if proc.returncode != 0:
        # Subtitle failure should not fail the whole capture.
        return []
    return sorted(p for p in out_dir.glob("*") if p.suffix.lower() in {".vtt", ".srt", ".json3"})


def download_audio(url: str, out_dir: Path, cookies_from_browser: str | None = None) -> Path | None:
    out_dir.mkdir(parents=True, exist_ok=True)
    template = str(out_dir / "%(id)s.%(ext)s")
    cmd = [
        "python", "-m", "yt_dlp",
        "-f", "bestaudio/best",
        "--extract-audio", "--audio-format", "mp3",
        "-o", template,
        url,
    ]
    if cookies_from_browser:
        cmd[3:3] = ["--cookies-from-browser", cookies_from_browser]
    proc = _run(cmd, timeout=600)
    if proc.returncode != 0:
        return None
    candidates = sorted(out_dir.glob("*.mp3"), key=lambda p: p.stat().st_mtime, reverse=True)
    return candidates[0] if candidates else None
