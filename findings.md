# Discovery & Findings

*Last Updated: [2026-05-02T05:11:00+05:30]*

## References Assessed
- **Sample JSON (`sampledata.json`)**: Contains deeply nested arrays. The `posts` array holds content text, timestamps, and `attachments` references (`contentId`). Media metadata resides in separate keys (`accountMedia`, `accountMediaBundles`). The JSON structure is complex and prone to schema drift.
- **Python Script (`timelinescrap.py`)**: Demonstrates the core logic required to map `contentId` in a post to `accountMedia` to extract file size, resolution, mimetype, and duration. It also highlights the rate limiting (429) mechanism and signature generation logic (`fansly-client-check`).
- **Go Reference (`fansly-scraper-main`)**: 
  - **M3U8 / HLS Handling**: `download/m3u8.go` shows how Fansly uses CloudFront for HLS streaming. It requires capturing specific cookies (`CloudFront-Key-Pair-Id`, `CloudFront-Policy`, `CloudFront-Signature`) from the original URL parameters. It fetches a Master Playlist, finds the highest bandwidth `#EXT-X-STREAM-INF`, fetches that specific media playlist, downloads `.ts` chunks, and concatenates them using FFmpeg (`-c copy` and `+genpts`).
  - **Timeline Fetching**: `posts/timeline.go` uses `timelineLimiter = rate.NewLimiter(rate.Every(3*time.Second), 2)` to manage rate limits. It relies on cursors (`before` and `after`).
- **Brand Guidelines (`brandguidelines.json`)**: Modern aesthetic, Roboto font. Primary color: `#141E28`, Secondary: `#566678`, Accent/Links: `#2699F7`, Background: `#FFFFFF`. UI should reflect a high-energy, premium vibe.

## Identified Risks
1. **Auth Breakage**: Session tokens, cookies, and `user-agent` strings might expire or be rotated.
2. **Schema Drift**: Optional fields like `inReplyTo`, `fypFlags`, or `mediaLikeCount` may change, break, or disappear.
3. **Rate Limits (429s)**: Aggressive API calls will result in temporary bans. Pagination needs a slow-down mechanism (strict sleep/waits as seen in reference code).
4. **Large Media & HLS Streaming**: HLS requires native JS players (like `video.js` or `hls.js`) in Vanilla JS for playback. Downloading them explicitly requires FFmpeg chunk concatenation.

## Proposed Improvements & Solutions
1. **Media Handling**: By default, display media via direct URLs (using `hls.js` for adaptive M3U8 streaming inside the Vanilla JS UI). Only download locally when the user clicks an explicit "Download" button on a post.
2. **Storage**: Cache JSON timelines and downloaded files strictly inside the project workspace (`./data/`).
3. **Performance**: Virtualized lists in the UI for smooth scrolling.
4. **Resiliency**: Wait timings (e.g., `time.sleep(10)` on 429) must be rigorously applied during API calls.
