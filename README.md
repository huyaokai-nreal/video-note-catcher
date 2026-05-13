# 视频笔记捕手

把抖音、B站等视频链接变成可沉淀、可检索、可回看的结构化 Markdown 笔记。

目标场景：你在手机上刷到有价值的视频，只需要把分享文本或链接发到飞书聊天窗口；Hermes 在 Mac 上调用本工具，自动提取标题、作者、简介、字幕和时间戳摘要，并按分类保存到本地。

## 使用方式

### 直接处理视频链接

```bash
cd /Users/huyaokai/Desktop/workspace/video-note-catcher
conda run -n hermes vnote capture "https://www.bilibili.com/video/BV..."
```

### 处理飞书/抖音分享文本

```bash
conda run -n hermes vnote from-text "7.69 复制打开抖音，看看【作者的作品】... https://v.douyin.com/FC1DKi_BcXI/ x@F.uS"
```

## 输出位置

默认目录结构：

```text
data/notes/<category>/<YYYY-MM>/YYYY-MM-DD_<platform>_<id>.md
```

示例：

```text
data/notes/ai-tech/2026-05/2026-05-13_douyin_123456.md
data/notes/learning/2026-05/2026-05-13_bilibili_BVxxxx.md
```

## 笔记结构

打开 Markdown 后，最上方会直接看到：

```markdown
# 视频标题

原视频：https://...

## 一句话总结

...

## 分点摘要

- [00:12](https://...t=12) 这一段讲了什么
- [01:35](https://...t=95) 这一段讲了什么

## Key Takeaways

...
```

分点摘要会尽量带上视频时间戳和跳转链接，方便你对照原视频回看某一章节。

说明：B站和 YouTube 的网页端时间跳转支持较稳定；抖音网页端对精确时间跳转支持不稳定，本工具会保留原链接并附带时间片段，后续根据实际效果再适配。

## 当前能力

- 识别 Bilibili / Douyin / YouTube / 通用 URL。
- 支持从飞书消息、抖音分享口令中提取第一个 HTTP 链接。
- 用 `yt-dlp` 抓取视频元数据。
- 优先使用平台字幕，并解析字幕时间戳。
- 按内容关键词自动分类保存，也支持手动指定分类。
- 默认不处理无字幕视频；必要时可用 `--transcribe` 尝试音频转写。

## 分类规则

`category` 默认由标题、简介和字幕关键词粗分类，也可以手动指定：

```bash
conda run -n hermes vnote capture "URL" --category ai-tech
```

当前内置分类：

- `ai-tech`：AI、编程、科技、产品、机器人等
- `finance-business`：财经、商业、投资等
- `learning`：学习、课程、教程、方法论等
- `life-health`：生活、健康、运动、饮食等
- `work-productivity`：效率、工作、管理、写作等
- `culture`：历史、文学、电影、音乐等
- `uncategorized`：无法判断时的兜底分类

## Cookie / 登录说明

抖音、B站部分视频可能需要登录 Cookie。`yt-dlp` 支持从浏览器读取 Cookie，例如：

```bash
conda run -n hermes vnote capture "URL" --cookies-from-browser chrome
```

如果平台反爬严格，系统会保留失败原因，不会假装成功。

## 飞书入口预期

后续 Hermes 在飞书中收到类似下面的消息时，可调用本项目：

```text
记一下 https://www.bilibili.com/video/BV...
```

辅助命令：

```bash
conda run -n hermes vnote from-text "记一下 https://..."
```
