# Video Note Catcher

把抖音、B站等视频链接变成可沉淀的结构化笔记。目标场景：你在手机上刷到有价值的视频，只需要把链接丢给桌面/Feishu/Hermes，系统自动提取标题、作者、简介、字幕/转写文本，并生成摘要、要点、行动项和待复查问题。

## MVP 使用方式

```bash
cd /Users/huyaokai/Desktop/workspace/video-note-catcher
conda run -n hermes python -m pip install -e .
conda run -n hermes vnote capture "https://www.bilibili.com/video/BV..."
```

输出文件默认写到：

```text
data/notes/YYYY-MM-DD_<platform>_<id>.md
```

## 当前能力

- 识别 Bilibili / Douyin / YouTube / 通用 URL。
- 用 `yt-dlp` 抓取视频元数据。
- 优先使用平台字幕；没有字幕时可下载音频。
- 如果配置了 OpenAI API key，可转写音频和生成更好的摘要。
- 未配置 LLM 时，使用本地启发式摘要，保证流程不完全中断。

## 推荐手机工作流

第一阶段先不做 App：

1. 手机上复制视频分享链接。
2. 发到 Feishu 给 Hermes，例如：`记一下 https://...`。
3. Hermes 在 Mac 上运行本项目 CLI。
4. 自动生成 Markdown 笔记，并把摘要回发给你。

后续可升级成：iOS 快捷指令 → 本地 webhook → 本项目。

## Cookie / 登录说明

抖音、B站部分视频需要登录 Cookie。`yt-dlp` 支持从浏览器读取 Cookie，例如：

```bash
conda run -n hermes vnote capture "URL" --cookies-from-browser chrome
```

如果平台反爬严格，系统会保留失败原因，不会假装成功。
