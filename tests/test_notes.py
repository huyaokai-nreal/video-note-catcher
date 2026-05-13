from video_note_catcher.models import Transcript, VideoMetadata
from video_note_catcher.notes import render_note, safe_slug


def test_render_note_contains_core_sections():
    metadata = VideoMetadata(url="https://example.com", platform="generic", title="测试视频", uploader="作者")
    transcript = Transcript(text="这是一个重要观点。第二个关键方法。", source="test")
    note = render_note(metadata, transcript)
    assert "# 测试视频" in note
    assert "## Summary" in note
    assert "## Key Takeaways" in note
    assert "这是一个重要观点" in note


def test_safe_slug():
    assert safe_slug("a/b:c 测试") == "a-b-c-测试"
