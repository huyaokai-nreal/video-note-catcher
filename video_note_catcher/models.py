from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from urllib.parse import urlparse


def classify_platform(url: str) -> str:
    host = urlparse(url).netloc.lower()
    if "bilibili.com" in host or host == "b23.tv":
        return "bilibili"
    if "douyin.com" in host or "iesdouyin.com" in host:
        return "douyin"
    if "youtube.com" in host or host == "youtu.be":
        return "youtube"
    return "generic"


@dataclass
class VideoMetadata:
    url: str
    platform: str
    title: str = "Untitled video"
    uploader: str = ""
    description: str = ""
    duration: int | None = None
    webpage_url: str = ""
    video_id: str = ""
    upload_date: str = ""
    raw: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_ytdlp(cls, url: str, data: dict[str, Any]) -> "VideoMetadata":
        webpage_url = data.get("webpage_url") or data.get("original_url") or url
        return cls(
            url=url,
            platform=classify_platform(webpage_url),
            title=data.get("title") or "Untitled video",
            uploader=data.get("uploader") or data.get("channel") or data.get("creator") or "",
            description=data.get("description") or "",
            duration=data.get("duration"),
            webpage_url=webpage_url,
            video_id=str(data.get("id") or ""),
            upload_date=str(data.get("upload_date") or ""),
            raw=data,
        )


@dataclass
class SubtitleSegment:
    start: float
    text: str
    end: float | None = None


@dataclass
class Transcript:
    text: str = ""
    source: str = "none"
    language: str = ""
    segments: list[SubtitleSegment] = field(default_factory=list)

    @property
    def available(self) -> bool:
        return bool(self.text.strip())


@dataclass
class GeneratedNote:
    path: str
    title: str
    summary: str
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
