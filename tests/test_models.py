from video_note_catcher.models import classify_platform


def test_classify_bilibili():
    assert classify_platform("https://www.bilibili.com/video/BV123") == "bilibili"
    assert classify_platform("https://b23.tv/abc") == "bilibili"


def test_classify_douyin():
    assert classify_platform("https://www.douyin.com/video/123") == "douyin"
    assert classify_platform("https://v.douyin.com/abc") == "douyin"


def test_classify_generic():
    assert classify_platform("https://example.com/a") == "generic"
