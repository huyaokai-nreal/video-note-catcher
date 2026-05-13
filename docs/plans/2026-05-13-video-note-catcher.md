# Video Note Catcher Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Build a local tool that turns Douyin/Bilibili/video links into durable notes with transcript, summary, key takeaways, and actions.

**Architecture:** Start with a local Python CLI because it is easiest to automate from Hermes/Feishu and does not require a mobile app. The pipeline is URL → metadata extraction via `yt-dlp` → subtitle extraction or audio download → optional transcription → note generation → Markdown storage.

**Tech Stack:** Python 3.10+, `yt-dlp`, optional OpenAI transcription/summarization, optional `faster-whisper`, Markdown files under `data/notes`.

---

## Product Decisions

1. Default input is a raw shared URL copied from Douyin/Bilibili.
2. Default output is a readable Markdown note, not a database. This keeps the first version easy to inspect, sync, and later import into Obsidian/Feishu.
3. The system must degrade gracefully: metadata-only note is better than failure.
4. Audio transcription is optional because it may require API cost or local model downloads.
5. Cookie handling is explicit and user-controlled via `--cookies-from-browser chrome`.

## Acceptance Criteria

- `vnote capture URL` creates a Markdown note.
- The note includes source URL, platform, title, author/uploader, description, transcript status, summary, key takeaways, action items, and raw transcript when available.
- If subtitles are unavailable, the tool reports that audio transcription is needed.
- Tests cover URL classification, note rendering, and extractive summary fallback.

## Tasks

### Task 1: Create project skeleton

**Files:** `pyproject.toml`, `README.md`, `video_note_catcher/*`, `tests/*`

Create a minimal package with CLI entry point `vnote`.

### Task 2: Implement URL classification

**Files:** `video_note_catcher/models.py`, `tests/test_models.py`

Classify common Bilibili, Douyin, YouTube, and generic URLs.

### Task 3: Implement yt-dlp metadata extraction

**Files:** `video_note_catcher/extractor.py`

Call `python -m yt_dlp --dump-single-json` and normalize selected fields.

### Task 4: Implement transcript parsing and transcription placeholders

**Files:** `video_note_catcher/transcript.py`

Parse VTT/SRT text and expose optional OpenAI transcription if audio is downloaded.

### Task 5: Implement note generation

**Files:** `video_note_catcher/notes.py`, `video_note_catcher/summarizer.py`

Render a Markdown note with deterministic local fallback summary.

### Task 6: Implement CLI orchestration

**Files:** `video_note_catcher/app.py`

Wire `capture URL` to extraction, transcript, summarization, and Markdown output.

### Task 7: Add verification

Run:

```bash
conda run -n hermes python -m py_compile video_note_catcher/*.py
conda run -n hermes python -m pytest -q
```

Expected: all tests pass.

## Later Integrations

1. Hermes/Feishu command: user sends `记一下 URL`, Hermes runs `vnote capture URL` and replies with summary.
2. iOS Shortcut: share sheet sends URL to a local webhook exposed by the Mac.
3. Obsidian sync: output notes directly into an Obsidian vault folder.
4. Memory integration: persist key facts into Hermes memory or AI glasses memory store.


## 2026-05-13 User Decisions

1. User will send video links directly into the Feishu chat window.
2. Extracted notes must be categorized on the Mac to avoid management chaos.
3. The note must start with a one-sentence summary and bullet summary so the value is visible immediately after opening the Markdown file.
4. User usually will not send videos without subtitles; subtitle-first extraction is the default path.

## Immediate Follow-up Tasks

1. Add category classifier and category/month output folders.
2. Add CLI `--category` override.
3. Change note renderer to put `一句话总结` and `分点摘要` before metadata.
4. Add `from-text` command that extracts the first URL from a Feishu message.
