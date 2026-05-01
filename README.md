# Sly Timeline Viewer

Sly is a robust, local-first Windows desktop application built with Python and pywebview to consume and render the Fansly timeline using Vanilla JS. It utilizes a deterministic multi-agent **A.N.T.** architecture following the **B.L.A.S.T.** protocol.

## Features
- **Local-First Architecture**: All data and media are handled locally without a middle server.
- **Session Auth Injection**: Authenticates seamlessly using an embedded pywebview browser.
- **Adaptive HLS Streaming**: Streams `.m3u8` video content directly in the UI using `hls.js`.
- **Direct FFmpeg Downloads**: Safely downloads and remuxes HLS variants via local ffmpeg subprocesses.
- **Rate-Limit Resilience**: Incorporates exponential backoff to handle HTTP 429 safely.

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
