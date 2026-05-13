from video_note_catcher.categories import classify_category, normalize_category
from video_note_catcher.models import Transcript, VideoMetadata


def test_classify_ai_tech_from_title():
    metadata = VideoMetadata(url="https://example.com", platform="generic", title="大模型 Agent 编程工具演示")
    assert classify_category(metadata, Transcript()) == "ai-tech"


def test_normalize_manual_category():
    metadata = VideoMetadata(url="https://example.com", platform="generic", title="普通视频")
    assert normalize_category("My Ideas", metadata, Transcript()) == "my-ideas"
