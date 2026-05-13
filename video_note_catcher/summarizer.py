from __future__ import annotations

import re


def one_sentence_summary(text: str, title: str = "") -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    if clean:
        first = _split_sentences(clean)[0] if _split_sentences(clean) else clean[:120]
        return _trim_sentence(first, 120)
    if title:
        return f"这条视频主要围绕“{title}”展开，当前未提取到字幕正文。"
    return "当前未提取到字幕正文，只保留了视频元数据。"


def local_summary(text: str, max_sentences: int = 6) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    if not clean:
        return "- 暂无可用字幕/转写文本；已保留视频元数据，建议后续补充音频转写。"
    sentences = _split_sentences(clean)
    if len(sentences) <= max_sentences:
        return "\n".join(f"- {_trim_sentence(s, 160)}" for s in sentences)
    scored = []
    keywords = "重要 关键 方法 原因 结果 建议 总结 价值 问题 解决 未来 注意".split()
    for i, sentence in enumerate(sentences):
        score = sum(1 for k in keywords if k in sentence) + min(2, len(sentence) // 60)
        if i < 2:
            score += 2
        scored.append((score, -i, sentence))
    picked = sorted(scored, reverse=True)[:max_sentences]
    ordered = sorted((-neg_i, sentence) for _, neg_i, sentence in picked)
    return "\n".join(f"- {_trim_sentence(sentence, 180)}" for _, sentence in ordered)


def key_takeaways(text: str, limit: int = 8) -> list[str]:
    clean = re.sub(r"\s+", " ", text).strip()
    if not clean:
        return ["需要补充字幕或音频转写后再提炼要点。"]
    sentences = _split_sentences(clean)
    return [_trim_sentence(sentence, 160) for sentence in sentences[:limit]]


def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[。！？!?])\s*|(?<=[.;])\s+", text)
    return [p.strip() for p in parts if p and len(p.strip()) > 4]


def _trim_sentence(sentence: str, limit: int) -> str:
    sentence = sentence.strip()
    return sentence if len(sentence) <= limit else sentence[: limit - 1].rstrip() + "…"
