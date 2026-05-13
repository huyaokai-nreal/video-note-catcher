from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .extractor import ExtractionError, check_ytdlp, download_audio, download_subtitles, fetch_metadata
from .models import Transcript
from .notes import write_note
from .transcript import parse_subtitle_file, transcribe_with_openai

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_NOTES_DIR = ROOT / "data" / "notes"
DEFAULT_CACHE_DIR = ROOT / "data" / "cache"


def capture(url: str, notes_dir: Path = DEFAULT_NOTES_DIR, cache_dir: Path = DEFAULT_CACHE_DIR, cookies_from_browser: str | None = None, transcribe: bool = False) -> Path:
    if not check_ytdlp():
        raise RuntimeError("yt-dlp is not installed. Run: conda run -n hermes python -m pip install -e .")
    metadata = fetch_metadata(url, cookies_from_browser=cookies_from_browser)
    item_cache = cache_dir / (metadata.video_id or "unknown")

    transcript = Transcript()
    subtitle_files = download_subtitles(url, item_cache, cookies_from_browser=cookies_from_browser)
    for sub in subtitle_files:
        candidate = parse_subtitle_file(sub)
        if candidate.available:
            transcript = candidate
            break

    if not transcript.available and transcribe:
        audio_path = download_audio(url, item_cache, cookies_from_browser=cookies_from_browser)
        if audio_path:
            transcript = transcribe_with_openai(audio_path) or Transcript(source=f"audio_downloaded:{audio_path}")

    return write_note(metadata, transcript, notes_dir)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vnote", description="Capture video links into structured notes.")
    sub = parser.add_subparsers(dest="command", required=True)
    capture_p = sub.add_parser("capture", help="capture one video URL")
    capture_p.add_argument("url")
    capture_p.add_argument("--notes-dir", type=Path, default=DEFAULT_NOTES_DIR)
    capture_p.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    capture_p.add_argument("--cookies-from-browser", choices=["chrome", "safari", "firefox", "edge"], default=None)
    capture_p.add_argument("--transcribe", action="store_true", help="download audio and try OpenAI transcription if subtitles are unavailable")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "capture":
            path = capture(args.url, args.notes_dir, args.cache_dir, args.cookies_from_browser, args.transcribe)
            print(path)
            return 0
    except (RuntimeError, ExtractionError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
