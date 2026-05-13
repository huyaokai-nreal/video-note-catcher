from video_note_catcher.app import extract_first_url


def test_extract_first_url_from_feishu_text():
    text = "记一下 https://www.bilibili.com/video/BV123?spm_id=abc，谢谢"
    assert extract_first_url(text) == "https://www.bilibili.com/video/BV123?spm_id=abc"


def test_extract_first_url_from_douyin_share_text():
    text = "7.69 复制打开抖音，看看【Juang_42号搭车客的作品】别再乱装Skill了！这4组Skill，才是顶级生... https://v.douyin.com/FC1DKi_BcXI/ x@F.uS ica:/ :8pm 04/21"
    assert extract_first_url(text) == "https://v.douyin.com/FC1DKi_BcXI/"


def test_extract_first_url_returns_none():
    assert extract_first_url("没有链接") is None
