from pathlib import Path

from video_note_catcher.models import SubtitleSegment, Transcript, VideoMetadata
from video_note_catcher.notes import format_timestamp, render_note, safe_slug, timestamp_url, write_note


def test_render_note_starts_with_summary_sections_and_source_link():
    metadata = VideoMetadata(
        url="https://www.bilibili.com/video/BV123",
        webpage_url="https://www.bilibili.com/video/BV123",
        platform="bilibili",
        title="测试视频",
        uploader="作者",
    )
    transcript = Transcript(
        text="这是一个重要观点。第二个关键方法。",
        source="test",
        segments=[SubtitleSegment(start=65, text="这是一个重要观点。")],
    )
    note = render_note(metadata, transcript, category="learning")
    assert note.index("原视频：https://www.bilibili.com/video/BV123") < note.index("## 一句话总结")
    assert note.index("## 一句话总结") < note.index("## Source")
    assert note.index("## 分点摘要") < note.index("## Source")
    assert "- [01:05](https://www.bilibili.com/video/BV123?t=65) 这是一个重要观点。" in note
    assert "Category: learning" in note


def test_timestamp_url_for_bilibili_and_youtube():
    assert timestamp_url("https://www.bilibili.com/video/BV123", "bilibili", 70) == "https://www.bilibili.com/video/BV123?t=70"
    assert timestamp_url("https://youtu.be/abc", "youtube", 70) == "https://youtu.be/abc?t=70s"


def test_format_timestamp():
    assert format_timestamp(70) == "01:10"
    assert format_timestamp(3670) == "01:01:10"


def test_write_note_uses_category_and_month(tmp_path: Path):
    metadata = VideoMetadata(url="https://example.com", platform="generic", title="AI 视频", video_id="abc")
    transcript = Transcript(text="AI 编程很重要。", source="test")
    path = write_note(metadata, transcript, tmp_path, category="ai-tech")
    assert path.parent.parent.name == "ai-tech"
    assert path.name.endswith("_generic_abc.md")


def test_safe_slug():
    assert safe_slug("a/b:c 测试") == "a-b-c-测试"
