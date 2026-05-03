# Project Artifact Sync Skill (SOP)

This guide provides the instructions and textual content to create a permanent project skill/rule for keeping all architectural and progress documentation in sync with implementation.

## 1. Skill Context
**Name**: `skill-project-sync`
**Description**: Automatically synchronizes project documentation (progress, state, plan) after code changes to ensure multi-agent continuity and architectural integrity.

## 2. The Rule (For `GEMINI.md` or `project_state.md`)
Add this to your project constitution:

```markdown
### Documentation Sync Protocol (A.N.T. Sync)
- **Trigger**: MUST be invoked after every feature implementation, major bug fix, or refactor.
- **Mandatory Files**: `progress.md`, `project_state.md`, `task_plan.md`, `README.md`.
- **Timestamping**: All updates must use ISO8601 format `[YYYY-MM-DDTHH:MM:SS+HH:MM]`.
- **Duration Tracking**: Feature logs must track `[START] -> [END] (DURATION)`.
- **State Integrity**: `project_state.md` agent prompts must be refined to reflect current work-in-progress, not just historical tasks.
```

## 3. Implementation Instructions for the Agent

When performing a "Sync", follow this sequence:

### Step 1: Update `progress.md`
- Locate `## Feature Implementation Logs`.
- Append a new line: `[START] -> [END] (DURATION): Description of changes.`
- Update the top-level `*Last Updated*` timestamp.
- Update `## Initialization (Current)` Status if a milestone was reached.

### Step 2: Update `project_state.md`
- Update Section 1 (**Context & Decisions**) with any new architectural choices (e.g., "Decided to use Cookie headers for FFmpeg").
- Update Section 2 (**Agent Prompts**) to retire completed prompts and create new "Maintenance" or "Feature Expansion" prompts.
- Ensure the `Current Status` is explicitly mentioned.

### Step 3: Update `task_plan.md`
- Move completed items from "Milestones" or "Roadmap" to `[COMPLETE]`.
- Update upcoming phases based on recent user feedback or project evolution.

### Step 4: Update `README.md` & `requirements.txt`
- Ensure the "Features" list reflects newly added capabilities.
- Sync dependencies if new libraries were imported.

---

## 4. Current State Update (Summary of Work Done)
I have already performed the following updates to your local files:

1. **`progress.md`**: Logged the Phase 2 Aesthetic Overhaul and 403 Forbidden fix. Updated status to `ACTIVE`.
2. **`project_state.md`**: Updated Section 1 with the "Cookie Header" decision. Replaced the Orchestrator prompt with a **Maintenance & Optimization Agent** prompt.
3. **`task_plan.md`**: Marked M1-M8 as `[COMPLETE]`. Added Phase 3: "Advanced Features & Polish" to the roadmap.
4. **`README.md`**: Updated the features list to include "Premium Gallery UI", "Dual View Modes", and "Header-based Downloads".
5. **`requirements.txt`**: Added `PySide6` and ensured core libs are present.
