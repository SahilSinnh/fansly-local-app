# Project Constitution & Data Schema

*Last Updated: [2026-05-02T05:11:00+05:30]*

## 1. Project Vision (North Star)
Build a highly reliable, responsive Windows desktop standalone app (Python + pywebview) that consumes the Fansly API to render a media-heavy, visually stunning timeline using Vanilla JS. The system must use a deterministic multi-agent A.N.T. architecture following the B.L.A.S.T. protocol.

## 2. Behavioral Rules
- **Reliability First**: Never guess business logic. Fail gracefully and log errors.
- **Data-First**: No coding in `tools/` until the Data Schema is confirmed.
- **Adaptive**: The API is unstable. Do not hardcode nested fields without safe fallbacks (e.g., Pydantic `Optional` or default factories).
- **Rate Limit Safety**: Wait timings must be properly handled (similar to reference scripts) to avoid getting banned.
- **Media Playback vs Download**: Stream media directly via URLs (using HLS/M3U8 adaptive streaming). Only download files explicitly to `./data/` when the user clicks a specific download action.
- **Time Tracking**: All logs and changes must include exact ISO timestamps `[YYYY-MM-DDTHH:MM:SS]`.

## 3. Multi-Agent Boundaries
(Refer to `project_state.md` for full detailed Agent Prompts & Context payloads)
1. **API Intelligence Agent**
2. **Auth Agent**
3. **Fetch Agent**
4. **Data Modeling Agent**
5. **Media Agent**
6. **UI Agent**
7. **Orchestrator Agent**

## 4. Draft Data Schema (Payload Shape)
### Output (Normalized Pydantic Payload)
```python
class MediaModel(BaseModel):
    media_id: str
    media_type: str # 'video' | 'image'
    mimetype: Optional[str] = "N/A"
    length_seconds: Optional[int] = None
    size_mb: Optional[float] = 0.0
    resolution: Optional[str] = "HIDDEN"
    preview_url: Optional[str] = None
    stream_url: Optional[str] = None # Direct or M3U8 url
    cloudfront_cookies: Optional[dict] = {} # Extracted from original request

class PostModel(BaseModel):
    post_id: str
    text: str
    date: str
    raw_ts: int
    media_list: List[MediaModel] = Field(default_factory=list)
```

## 5. Architectural Invariants (A.N.T. 3-Layer)
- **Layer 1 (Architecture)**: Markdown SOPs and specifications (`architecture/`). All `.md` files must be updated on any structural change.
- **Layer 2 (Navigation)**: LLM Orchestrator routing tasks.
- **Layer 3 (Tools)**: Deterministic Python scripts (`tools/`). Permanent data and downloads go to `./data/`. Temporary files in `.tmp/`.

### Documentation Sync Protocol (A.N.T. Sync)
- **Trigger**: MUST be invoked after every feature implementation, major bug fix, or refactor.
- **Mandatory Files**: `progress.md`, `project_state.md`, `task_plan.md`, `README.md`, `findings.md`.
- **Timestamping**: All updates must use ISO8601 format `[YYYY-MM-DDTHH:MM:SS+HH:MM]`.
- **Duration Tracking**: Feature logs must track `[START] -> [END] (DURATION)`.
- **State Integrity**: `project_state.md` agent prompts must be refined to reflect current work-in-progress, not just historical tasks.
