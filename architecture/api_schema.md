# API Schema Map (Fansly Timeline)

*Last Updated: [2026-05-02T05:22:00+05:30]*

This document details the exact JSON traversal paths to extract Post data and Media Metadata from the `https://apiv3.fansly.com/api/v1/timelinenew/{model_id}` endpoint.

## 1. Post Extraction
- **Root Array**: `response.posts`
- **Post ID**: `post.id`
- **Text**: `post.content` (Fallback: `""`)
- **Raw Timestamp**: `post.createdAt`
- **Attachments Array**: `post.attachments`
  - Each attachment has a `contentId` which maps to a Media object.

## 2. Media Lookup Table
The `response.accountMedia` array contains the rich metadata for all attachments across all posts. We must build a dictionary mapping:
```python
media_lookup = { m['id']: m for m in response.get('accountMedia', []) }
```

## 3. Media Metadata Traversal
For each `contentId` in a post's attachments, we retrieve the corresponding `m_info` from `media_lookup`. 
*Note: The actual data is nested inside `m_info['media']`.*

### Basic Fields
- **Media Type**: `m_info['media']['type']` (1 = Image, 2 = Video)
- **MimeType**: `m_info['media']['mimetype']`
- **Duration**: `m_info['media'].get('metadata', {}).get('duration')` (Stored as a JSON string in `metadata` sometimes, or root level. Safest to parse JSON string in `m_info['media']['metadata']` and get `duration` or just `0`). Wait, `metadata` is a string: `"{\"originalHeight\":1080,\"originalWidth\":1920,\"duration\":8.433333,...}"`. We must `json.loads()` it.
- **Resolution**: `m_info['media']['width']` x `m_info['media']['height']`
- **Size MB**: `m_info.get('filesize', 0)` (Convert bytes to MB). Wait, filesize might not exist, default to 0.

### URL and Stream Extraction
Inside `m_info['media']['variants']` (an array):
- **Preview URL (Thumbnail)**: Find a variant where `type == 1` or `type == 3`. Then access `variant['locations'][0]['location']`.
- **Stream URL (HLS)**: Find a variant where `type == 302`. Then access `variant['locations'][0]['location']`.
- **Direct Image URL**: If `type == 1` (Image), the full size URL is usually at `m_info['media']['locations'][0]['location']`.

### CloudFront Cookies Extraction
If the media is an HLS stream (type 302), Fansly provides the required CloudFront cookies inside the `metadata` object of the location itself:
```json
// Path: m_info['media']['variants'][where type=302]['locations'][0]['metadata']
{
    "Key-Pair-Id": "K23PG5J1AWEZX5",
    "Signature": "...",
    "Policy": "..."
}
```
We must map these explicitly to:
```python
cloudfront_cookies = {
    "CloudFront-Key-Pair-Id": metadata["Key-Pair-Id"],
    "CloudFront-Signature": metadata["Signature"],
    "CloudFront-Policy": metadata["Policy"]
}
```

## 4. Fallback Strategy (Schema Drift)
- If `accountMedia` is empty, log warning and set `media_list = []`.
- If a `variant` has an empty `locations` array, skip it.
- If `metadata` string cannot be parsed via `json.loads()`, default duration to `0`.
- All fields in `MediaModel` must be `Optional[]` with default values to prevent total crashes if Fansly renames a key.
