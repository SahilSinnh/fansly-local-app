# Multi-Agent B.L.A.S.T. Architecture & Task Plan

*Last Updated: [2026-05-04T02:00:00+05:30]*

## Architecture (Modules + Flow)
The application follows the A.N.T. (Architecture, Navigation, Tools) 3-layer architecture under the B.L.A.S.T. protocol.
- **Layer 1 (Architecture)**: Specifications, schemas, and markdown rules defining the endpoints (`project_state.md`, `gemini.md`).  All the existing API docs are saved `Fansly - API Docs/`.
- **Layer 2 (Navigation / Orchestration)**: The routing layer that manages state and passes data between agents.
- **Layer 3 (Tools)**: The actual Python execution scripts that do the heavy lifting (e.g., hitting the API, generating hashes).

### Data Flow Pipeline
`[Auth Agent] -> [Fetch Agent] -> [API Intelligence / Data Modeler] -> [Transformation Layer] -> [State Agent] -> [UI Agent + Media Agent]`

## Agent Contracts & Responsibilities

(For detailed in-depth Agent Prompts, refer to `project_state.md`)

1. **Auth Agent**: Captures pywebview session securely.
2. **Fetch Agent**: Executes `httpx` API calls, generates `fansly-client-check` signatures. Respects HTTP 429 rate limits strictly.
3. **API Intelligence & Data Modeling Agent**: Maps `contentId` to `accountMedia` entities safely using Pydantic. All the existing API docs are saved `Fansly - API Docs/`.
4. **State & Orchestrator Agent**: Syncs parsed data with the local `./data/` disk cache and the UI frontend.
5. **UI & Media Agent**: Renders the Vanilla JS pywebview window. Handles lazy loading, HLS/M3U8 streaming, and explicit media downloading logic.

## Milestones & Status

- **M1: API Understanding & Data Schema Finalization** [COMPLETE]
- **M2: Auth System Integration** [COMPLETE]
- **M3: Data Modeling & Transformation** [COMPLETE]
- **M4: Fetch Engine & Rate Limiting** [COMPLETE]
- **M5: UI (pywebview) Scaffolding** [COMPLETE]
- **M6: Media Handling & Performance** [COMPLETE]
- **M7: Integration & End-to-End Workflow** [COMPLETE]
- **M8: Deployment & GitOps** [COMPLETE]

## Phase 3: Advanced Features & Polish (Current)
- **F1: Aesthetic Overhaul & Premium UI**: Glassmorphism, centered search, Outfit/Inter typography, new Profile Header with Stats bar. [COMPLETE]
- **F2: Gallery vs Post View Toggles**: Multi-view layout system with state preservation and gallery caption overlays. [COMPLETE]
- **F3: Advanced Filtering & Sorting**: Unlocked filter, duration-based sorting, `sessionStorage` persistence. [COMPLETE]
- **F4: Download Reliability**: Header-based `ffmpeg` authentication with explicit filename formatting (`User/DateTime_PostID_Caption`). [COMPLETE]
- **F5: SPA Navigation**: Home Page to User Page routing, History API (Mouse Back/Forward) integration. [COMPLETE]
- **F6: Advanced UI Elements**: Date filters, Toast Notifications, Checkbox Selections, Grouping indicators, and multi-media overlays. [COMPLETE]
- **F7: Local Buffering Pipeline**: Video streaming proxying via ffmpeg downloads for cookie injection bypass. [COMPLETE]
## Phase 4: Final UI/UX Refinements (Current)
- **F8: Dynamic UI Adjustments**: Responsive Grid Column Sliders (Post and Gallery Views). [COMPLETE]
- **F9: Filter Consolidation**: Consolidated Advanced Filters popover. [COMPLETE]
- **F10: Download Manager**: Background Python tasks synced with an asynchronous JS Download Panel (Progress bars + Cancellations). [COMPLETE]
- **F11: Selection Checkboxes**: Shifted interaction zones (bottom-right) and added Select All/Deselect All buttons. [COMPLETE]
- **F12: Profile Analytics Integration**: Deep linking stat clicks to auto-filtering the timeline view. [COMPLETE]
- **F13: Enhanced Readability**: Proper text truncation and expansion ("See More") in Gallery overlays. [COMPLETE]

## Phase 5: Horizon
- **F14: Multi-Account / Switcher Support**: Ability to manage multiple auth tokens. [PLANNED]
