from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from .categories import normalize_category
from .models import Transcript, VideoMetadata
from .summarizer import key_takeaways, local_summary, one_sentence_summary


def safe_slug(value: str, fallback: str = "video") -> str:
    value = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff_-]+", "-", value).strip("-")
    return value[:80] or fallback


def render_note(metadata: VideoMetadata, transcript: Transcript, category: str | None = None) -> str:
    category = normalize_category(category, metadata, transcript)
    headline = one_sentence_summary(transcript.text, metadata.title)
    summary = local_summary(transcript.text)
    takeaways = key_takeaways(transcript.text)
    now = datetime.now().isoformat(timespec="seconds")
    duration = f"{metadata.duration}s" if metadata.duration else "unknown"
    description = metadata.description.strip() or ""
    raw_transcript = transcript.text.strip() or "暂无。"
    takeaways_md = "\n".join(f"- {item}" for item in takeaways)
    transcript_language = transcript.language or "unknown"
    source_url = metadata.webpage_url or metadata.url
    video_id = metadata.video_id or "unknown"
    uploader = metadata.uploader or "unknown"
    upload_date = metadata.upload_date or "unknown"

    return f"""# {metadata.title}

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
