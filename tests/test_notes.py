from pathlib import Path

from video_note_catcher.models import Transcript, VideoMetadata
from video_note_catcher.notes import render_note, safe_slug, write_note


def test_render_note_starts_with_summary_sections():
    metadata = VideoMetadata(url="https://example.com", platform="generic", title="测试视频", uploader="作者")
    transcript = Transcript(text="这是一个重要观点。第二个关键方法。", source="test")
    note = render_note(metadata, transcript, category="learning")
    assert note.index("## 一句话总结") < note.index("## Source")
    assert note.index("## 分点摘要") < note.index("## Source")
    assert "Category: learning" in note
    assert "这是一个重要观点" in note


def test_write_note_uses_category_and_month(tmp_path: Path):
    metadata = VideoMetadata(url="https://example.com", platform="generic", title="AI 视频", video_id="abc")
    transcript = Transcript(text="AI 编程很重要。", source="test")
    path = write_note(metadata, transcript, tmp_path, category="ai-tech")
    assert path.parent.parent.name == "ai-tech"
    assert path.name.endswith("_generic_abc.md")


def test_safe_slug():
    assert safe_slug("a/b:c 测试") == "a-b-c-测试"
