# Multi-Agent B.L.A.S.T. Architecture & Task Plan

*Last Updated: [2026-05-02T05:11:00+05:30]*

## Architecture (Modules + Flow)
The application follows the A.N.T. (Architecture, Navigation, Tools) 3-layer architecture under the B.L.A.S.T. protocol.
- **Layer 1 (Architecture)**: Specifications, schemas, and markdown rules defining the endpoints (`project_state.md`, `gemini.md`).
- **Layer 2 (Navigation / Orchestration)**: The routing layer that manages state and passes data between agents.
- **Layer 3 (Tools)**: The actual Python execution scripts that do the heavy lifting (e.g., hitting the API, generating hashes).

### Data Flow Pipeline
`[Auth Agent] -> [Fetch Agent] -> [API Intelligence / Data Modeler] -> [Transformation Layer] -> [State Agent] -> [UI Agent + Media Agent]`

## Agent Contracts & Responsibilities

(For detailed in-depth Agent Prompts, refer to `project_state.md`)

1. **Auth Agent**: Captures pywebview session securely.
2. **Fetch Agent**: Executes `httpx` API calls, generates `fansly-client-check` signatures. Respects HTTP 429 rate limits strictly.
3. **API Intelligence & Data Modeling Agent**: Maps `contentId` to `accountMedia` entities safely using Pydantic.
4. **State & Orchestrator Agent**: Syncs parsed data with the local `./data/` disk cache and the UI frontend.
5. **UI & Media Agent**: Renders the Vanilla JS pywebview window. Handles lazy loading, HLS/M3U8 streaming, and explicit media downloading logic.

## Milestones & Acceptance Criteria

*(Note: Every granular change during implementation requires an update to all MD files and must be logged with ISO timestamps `[YYYY-MM-DDTHH:MM:SS]`. Feature completion must track total duration.)*

- **M1: API Understanding & Data Schema Finalization**
  - Extract endpoints, map the schema in `gemini.md`.
  - *Accept*: Raw timeline fetch works programmatically.
- **M2: Auth System Integration**
  - Implement browser-based login and automated header extraction.
  - *Accept*: Authenticated requests succeed without manual copy-pasting.
- **M3: Data Modeling & Transformation**
  - Build adaptive Pydantic models.
  - *Accept*: Can parse `sampledata.json` with missing/extra fields without throwing exceptions.
- **M4: Fetch Engine & Rate Limiting**
  - Implement pagination, strict exponential backoff for 429s, and signature hashing.
  - *Accept*: A complete user timeline can be fetched reliably.
- **M5: UI (pywebview) Scaffolding**
  - Build the Vanilla JS frontend based on `brandguidelines.json`.
  - *Accept*: Posts and placeholders display correctly in a desktop window.
- **M6: Media Handling & Performance**
  - Implement lazy loading, local thumbnail caching, and HLS/M3U8 parsing (via `hls.js` inside Vanilla JS). Implement explicit 'Download' functionality per post (with `ffmpeg` concatenation for M3U8).
  - *Accept*: Smooth scrolling with large datasets; videos play adaptively; downloads save correctly to `./data/`.
- **M7: Integration & End-to-End Workflow**
  - Connect all agents into a unified pipeline.
  - *Accept*: User search → fetch → display works seamlessly.
- **M8: Deployment & GitOps**
  - Initialize local Git repo, configure `.gitignore`, and set up push routines.
  - *Accept*: Code is versioned and pushed to the remote repository.
