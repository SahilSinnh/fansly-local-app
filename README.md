# Sly Timeline Viewer

Sly is a robust, local-first Windows desktop application built with Python and pywebview to consume and render the Fansly timeline using Vanilla JS. It utilizes a deterministic multi-agent **A.N.T.** architecture following the **B.L.A.S.T.** protocol.

## Features
- **Premium Single Page Application (SPA)**: Home and User Timeline views with full history routing (Mouse Back/Forward support) and a glassmorphism design system.
- **Dynamic User Statistics**: Automatically calculated Followers (spoofed), Posts, Videos, Photos, Likes, and Comments. Deep-linked to auto-filter the timeline.
- **Dual View Modes**: Switch between **Post View** (full cards with text truncation) and **Gallery View** (pure media grid with caption overlays and post-group highlighters).
- **Responsive Layout**: Slider-based control over grid density dynamically adjusting columns.
- **Batch Media Selection**: Checkbox system overlaid on media for batch downloading and copying post/media IDs, including Select All functionality.
- **Asynchronous Download Manager**: Fully integrated background python task system passing live progress to a sliding UI side-panel with cancellation support.
- **Session Auth Injection**: Authenticates seamlessly using an embedded pywebview browser.
- **Local Video Buffering Pipeline**: Bypasses browser CORS/Cookie restrictions by transparently downloading protected `.m3u8` to local `.mp4` caches via FFmpeg before native playback.
- **Direct FFmpeg Downloads**: Downloads and remuxes HLS variants via ffmpeg using synced session cookies, saving directly as `User/DateTime_PostID_Caption_01.ext`.
- **Advanced Filtering/Sorting**: Consolidated "Advanced Filters" panel covering Date Ranges, Media Type, Unlocked States. Sort by Date, Likes, Comments, or Video Duration.

## Requirements
- Python 3.10+
- `pip install httpx pydantic pywebview PySide6`
- **FFmpeg**: Must be installed and accessible in the system PATH for video downloading.

## Setup & Usage
1. Run the Auth tool first to capture your session token:
   ```bash
   python tools/auth_tool.py
   ```
2. Launch the Orchestrator to start the application:
   ```bash
   python main.py
   ```

## Architecture (A.N.T.)
- **Layer 1 (Architecture)**: `architecture/api_schema.md` defines the JSON mappings.
- **Layer 2 (Navigation)**: Handled by Orchestrator Agent (`main.py`).
- **Layer 3 (Tools)**: Found in `tools/`, containing atomic and testable Python scripts (`fetch_tool.py`, `data_model.py`, `downloader.py`).
