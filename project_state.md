# Project State & Memory Palace

This file acts as the primary brain/memory map for the Sly project. It contains all context, decisions, and system prompts necessary for any agent to understand the project state from scratch and proactively contribute. This file MUST be updated after any major decision, structural change, or completed milestone.

## 1. Project Context & Decisions
- **Goal**: A standalone Windows desktop app (Python + pywebview) consuming the Fansly API to display a media-heavy timeline.
- **Frontend**: Vanilla JS / HTML / CSS. Styling governed strictly by `brandguidelines.json`.
- **Media Playback**: Media is streamed directly via URLs. HLS (M3U8) adaptive streaming is implemented in Vanilla JS using `hls.js`. Query parameters are injected for CloudFront authentication.
- **Download Feature**: Explicit "Download" button available per media. M3U8 downloads use `ffmpeg` with `Cookie` headers to ensure authorized access to child segments.
- **Data Storage**: All local data, logs, and downloaded media reside in the local `./data/` directory.
- **Resilience**: Strict rate limiting handling. `httpx` warnings for `URL.raw` are suppressed.
- **Evaluation Loop & Tracking**: Every granular change requires an update to all MD files. All actions must be logged with ISO timestamps `[YYYY-MM-DDTHH:MM:SS]`.
- **Current Status**: **PHASE 4 (Final UI/UX Refinements) ACTIVE & COMPLETED**. UI completely overhauled into a Premium Single Page Application (SPA) with routing, dynamic columns, asynchronous Download Manager panel, advanced multi-select features, text expansion/truncation, and precise filtering logic.

---

## 2. Detailed Agent Prompts & Context Payloads

When assigning a task to an agent, provide them with their specific literal prompt text below, alongside the required files for context.

### A. API Intelligence Agent
**Context Files Required**: `Refs/sampledata.json`, `Refs/timelinescrap.py`, `project_state.md`, `gemini.md`
**Literal Prompt**:
> "You are the API Intelligence Agent. Read `Refs/sampledata.json` to understand the nested structure of the timeline endpoint. Read `Refs/timelinescrap.py` to see exactly how `contentId` within a post maps to the metadata in `accountMedia`. All the existing API docs are saved `Fansly - API Docs/`.
> **Your Task**: Write a detailed Markdown report specifying exactly how to traverse the JSON to extract Post text, Timestamps, Attachments, and Media URLs. You must handle schema drift: if a field is missing (like `fypFlags`), define the safe fallback strategy. Output this report to `architecture/api_schema.md`. Log your start and end times in `progress.md`."

### B. Auth Agent
**Context Files Required**: `project_state.md`, `task_plan.md`
**Literal Prompt**:
> "You are the Auth Agent. Your domain is pywebview session capture.
> **Your Task**: Write a Python script (`tools/auth_tool.py`) that opens a hidden or visible `pywebview` window to `https://fansly.com`. Inject JavaScript to monitor `localStorage` for the key `session_active_session` or listen to network responses. Extract the `Authorization` token and `User-Agent`. Save them as JSON strictly into `./data/auth.json`. Close the window once successful. Ensure robust error handling. Update all `.md` files upon completion, including time tracking in `progress.md`."

### C. Fetch Agent
**Context Files Required**: `Refs/timelinescrap.py`, `Refs/fansly-scraper-main/posts/timeline.go`, `project_state.md`, , `findings.md`
**Literal Prompt**:
> "You are the Fetch Agent. You execute HTTP requests.
> **Your Task**: Create `tools/fetch_tool.py` using `httpx`. Implement the `_get_signature` function exactly as shown in `timelinescrap.py` to generate the `fansly-client-check` header. Implement rate limiting: check for HTTP 429 and sleep for 10+ seconds, utilizing backoff logic similar to the Go reference. Implement pagination using the `before` cursor. Read auth details from `./data/auth.json` and save raw JSON responses to `.tmp/raw_response.json`. Log the exact duration of your task in `progress.md`."

### D. Data Modeling Agent
**Context Files Required**: `architecture/api_schema.md`, `gemini.md`, `project_state.md`
**Literal Prompt**:
> "You are the Data Modeling Agent. You normalize raw JSON into safe payloads.
> **Your Task**: Create `tools/data_model.py`. Use Pydantic. Define `PostModel` and `MediaModel` exactly as specified in `gemini.md`. Read the raw JSON from `.tmp/raw_response.json` and parse it into these models. Use `Optional[]`, `default_factory`, and validators extensively to prevent crashes on missing fields. Map timestamps to ISO8601 strings and convert bytes to MB. Ensure robust testing logic. Update all `.md` tracking files when done."

### E. UI & Media Agent
**Context Files Required**: `Refs/brandguidelines.json`, `Refs/fansly-scraper-main/download/m3u8.go`, `project_state.md`
**Literal Prompt**:
> "You are the UI & Media Agent. You build the frontend and handle media downloading logic.
> **Your Task**: Create `tools/ui/index.html`, `tools/ui/style.css`, and `tools/ui/app.js` using Vanilla JS. Style the UI strictly matching `Refs/brandguidelines.json` (Roboto, #141E28, #2699F7). Use `hls.js` for adaptive streaming of M3U8 URLs directly in the UI. Implement virtualized lists. Additionally, expose a JavaScript function `downloadMedia(mediaId)` that triggers a Python backend method. The Python method must emulate the `download/m3u8.go` logic: extract CloudFront cookies, download `.ts` chunks, and merge via `ffmpeg` into `./data/`. Log time spent in `progress.md`."

### G. Maintenance & Optimization Agent
**Context Files Required**: `progress.md`, `project_state.md`, `tools/*.py`, `tools/ui/*`
**Literal Prompt**:
> "You are the Maintenance Agent. Your focus is UI polish, bug squashing, and keeping documentation in sync.
> **Your Task**: Monitor for deprecated warnings (like `URL.raw`). Ensure the UI remains responsive and beautiful. Keep `progress.md`, `project_state.md`, `findings.md`, `README.md`, and `task_plan.md` updated after every session. Sync implementation reality with architectural documentation."

---
*Last Updated: [2026-05-04T01:35:00+05:30]*
