from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from .categories import normalize_category
from .models import SubtitleSegment, Transcript, VideoMetadata
from .summarizer import key_takeaways, local_summary, one_sentence_summary


def safe_slug(value: str, fallback: str = "video") -> str:
    value = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff_-]+", "-", value).strip("-")
    return value[:80] or fallback


def format_timestamp(seconds: float) -> str:
    total = max(0, int(seconds))
    minutes, sec = divmod(total, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours:02d}:{minutes:02d}:{sec:02d}"
    return f"{minutes:02d}:{sec:02d}"


def timestamp_url(url: str, platform: str, seconds: float) -> str:
    total = max(0, int(seconds))
    if not url:
        return ""
    parsed = urlparse(url)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    if platform == "youtube":
        query["t"] = f"{total}s"
        return urlunparse(parsed._replace(query=urlencode(query)))
    if platform == "bilibili":
        query["t"] = str(total)
        return urlunparse(parsed._replace(query=urlencode(query)))
    # 抖音网页端对精确时间跳转支持不稳定；这里保留原链接并带上片段，方便后续适配。
    return urlunparse(parsed._replace(fragment=f"t={total}"))


def render_timestamped_summary(metadata: VideoMetadata, transcript: Transcript, limit: int = 8) -> str:
    source_url = metadata.webpage_url or metadata.url
    segments = _pick_summary_segments(transcript.segments, limit=limit)
    if not segments:
        return local_summary(transcript.text)
    lines = []
    for segment in segments:
        stamp = format_timestamp(segment.start)
        link = timestamp_url(source_url, metadata.platform, segment.start)
        text = _compact_text(segment.text, 160)
        lines.append(f"- [{stamp}]({link}) {text}")
    return "\n".join(lines)


def _pick_summary_segments(segments: list[SubtitleSegment], limit: int) -> list[SubtitleSegment]:
    useful = [s for s in segments if len(s.text.strip()) >= 4]
    if len(useful) <= limit:
        return useful
    # 均匀抽取，避免只看开头；后续可替换为 LLM 章节摘要。
    step = max(1, len(useful) // limit)
    picked = useful[::step][:limit]
    return picked


def _compact_text(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def render_note(metadata: VideoMetadata, transcript: Transcript, category: str | None = None) -> str:
    category = normalize_category(category, metadata, transcript)
    source_url = metadata.webpage_url or metadata.url
    headline = one_sentence_summary(transcript.text, metadata.title)
    summary = render_timestamped_summary(metadata, transcript)
    takeaways = key_takeaways(transcript.text)
    now = datetime.now().isoformat(timespec="seconds")
    duration = f"{metadata.duration}s" if metadata.duration else "unknown"
    description = metadata.description.strip() or ""
    raw_transcript = transcript.text.strip() or "暂无。"
    takeaways_md = "\n".join(f"- {item}" for item in takeaways)
    transcript_language = transcript.language or "unknown"
    video_id = metadata.video_id or "unknown"
    uploader = metadata.uploader or "unknown"
    upload_date = metadata.upload_date or "unknown"

    return f"""# {metadata.title}

原视频：{source_url}

## 一句话总结

{headline}

## 分点摘要

{summary}

## Key Takeaways

{takeaways_md}

## Source

- Category: {category}
- Captured at: {now}
- Platform: {metadata.platform}
- URL: {source_url}
- Original shared URL: {metadata.url}
- Video ID: {video_id}
- Uploader: {uploader}
- Duration: {duration}
- Upload date: {upload_date}

## Description

{description or "暂无简介。"}

## Action Items / Follow-up

- [ ] 判断这条内容是否值得沉淀进长期知识库。
- [ ] 如果内容和当前项目有关，提炼成项目任务或灵感。

## Transcript

- Transcript source: {transcript.source}
- Language: {transcript_language}

```text
{raw_transcript}
```
"""


def write_note(metadata: VideoMetadata, transcript: Transcript, notes_dir: Path, category: str | None = None) -> Path:
    category = normalize_category(category, metadata, transcript)
    month = datetime.now().strftime("%Y-%m")
    target_dir = notes_dir / category / month
    target_dir.mkdir(parents=True, exist_ok=True)
    date = datetime.now().strftime("%Y-%m-%d")
    identity = metadata.video_id or safe_slug(metadata.title)
    filename = f"{date}_{metadata.platform}_{safe_slug(identity)}.md"
    path = target_dir / filename
    path.write_text(render_note(metadata, transcript, category), encoding="utf-8")
    return path
