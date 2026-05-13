from pathlib import Path

from video_note_catcher.transcript import parse_subtitle_file


def test_parse_vtt(tmp_path: Path):
    p = tmp_path / "x.zh.vtt"
    p.write_text("WEBVTT\n\n00:00:00.000 --> 00:00:01.000\n你好 <b>世界</b>\n\n00:00:01.000 --> 00:00:02.000\n重点来了\n", encoding="utf-8")
    t = parse_subtitle_file(p)
    assert "你好 世界" in t.text
    assert "重点来了" in t.text
    assert t.language == "zh"
