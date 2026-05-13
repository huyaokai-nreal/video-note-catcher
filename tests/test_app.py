from video_note_catcher.app import extract_first_url


def test_extract_first_url_from_feishu_text():
    text = "记一下 https://www.bilibili.com/video/BV123?spm_id=abc，谢谢"
    assert extract_first_url(text) == "https://www.bilibili.com/video/BV123?spm_id=abc"


def test_extract_first_url_returns_none():
    assert extract_first_url("没有链接") is None
