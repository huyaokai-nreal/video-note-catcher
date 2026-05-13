from __future__ import annotations

from .models import Transcript, VideoMetadata

CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "ai-tech": (
        "ai", "人工智能", "大模型", "模型", "agent", "智能体", "编程", "代码", "程序员", "科技", "产品",
        "机器人", "算法", "开源", "软件", "芯片", "算力",
    ),
    "finance-business": (
        "财经", "商业", "投资", "股票", "基金", "创业", "公司", "财报", "经济", "消费", "品牌", "赚钱",
    ),
    "learning": (
        "学习", "课程", "教程", "经验", "方法", "知识", "读书", "认知", "科普", "训练", "提升",
    ),
    "life-health": (
        "健康", "运动", "饮食", "睡眠", "生活", "旅行", "美食", "心理", "情绪", "医学", "健身",
    ),
    "work-productivity": (
        "效率", "工作", "管理", "写作", "复盘", "计划", "项目", "职场", "沟通", "时间管理", "工具",
    ),
    "culture": (
        "历史", "文学", "电影", "音乐", "艺术", "文化", "哲学", "社会", "纪录片", "访谈",
    ),
}

VALID_CATEGORIES = tuple(CATEGORY_KEYWORDS.keys()) + ("uncategorized",)


def classify_category(metadata: VideoMetadata, transcript: Transcript | None = None) -> str:
    text = " ".join(
        part for part in (
            metadata.title,
            metadata.description,
            transcript.text if transcript else "",
        )
        if part
    ).lower()
    scores: dict[str, int] = {}
    for category, keywords in CATEGORY_KEYWORDS.items():
        score = sum(text.count(keyword.lower()) for keyword in keywords)
        if score:
            scores[category] = score
    if not scores:
        return "uncategorized"
    return max(scores.items(), key=lambda item: item[1])[0]


def normalize_category(value: str | None, metadata: VideoMetadata, transcript: Transcript | None = None) -> str:
    if not value or value == "auto":
        return classify_category(metadata, transcript)
    normalized = value.strip().lower().replace(" ", "-")
    if not normalized:
        return classify_category(metadata, transcript)
    return normalized
