import httpx
import time
import json
import os
from urllib.parse import urlparse

AUTH_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "auth.json")
TMP_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".tmp")

class FetchManager:
    def __init__(self):
        self.token = ""
        self.user_agent = ""
        self.check_key = "Y77p389m9n8493n3M879s6"
        self.client = httpx.Client(http2=True, timeout=30.0)
        self.load_auth()

    def load_auth(self):
        if not os.path.exists(AUTH_FILE):
            raise Exception("Auth file not found. Please run auth_tool.py first.")
        
        with open(AUTH_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            self.token = data.get("Authorization", "")
            self.user_agent = data.get("User-Agent", "")

    def _get_signature(self, url):
        """Generates the fansly-client-check hash."""
        path = urlparse(url).path
        val = f"{self.check_key}_{path}_undefined"
        h1, h2 = 0xdeadbeef, 0x41c6ce57
        for char in val:
            h1 = (h1 ^ ord(char)) * 2654435761 & 0xFFFFFFFF
            h2 = (h2 ^ ord(char)) * 1597334677 & 0xFFFFFFFF
        h1 = ((h1 ^ (h1 >> 16)) * 2246822507) ^ ((h2 ^ (h2 >> 13)) * 3266489909) & 0xFFFFFFFF
        h2 = ((h2 ^ (h2 >> 16)) * 2246822507) ^ ((h1 ^ (h1 >> 13)) * 3266489909) & 0xFFFFFFFF
        res = 4294967296 * (2097151 & h2) + (h1 >> 0)
        return hex(res)[2:]

    def get_headers(self, url):
        return {
            "Authorization": self.token,
            "User-Agent": self.user_agent,
            "Accept": "application/json, text/plain, */*",
            "fansly-client-check": self._get_signature(url),
            "fansly-client-ts": str(int(time.time() * 1000)),
        }

    def _safe_get(self, url: str) -> httpx.Response:
        """Executes GET request with strict 429 rate limit handling."""
        max_retries = 5
        base_sleep = 10
        
        for attempt in range(max_retries):
            resp = self.client.get(url, headers=self.get_headers(url))
            
            if resp.status_code == 429:
                sleep_time = base_sleep * (2 ** attempt)  # Exponential backoff: 10s, 20s, 40s...
                print(f"[FETCH] 429 Rate Limit hit. Sleeping for {sleep_time}s...")
                time.sleep(sleep_time)
                continue
                
            resp.raise_for_status()
            return resp
            
        raise Exception("Max retries exceeded due to 429 Rate Limiting.")

    def resolve_user(self, username: str) -> dict:
        """Resolves a username to their internal account profile."""
        url = f"https://apiv3.fansly.com/api/v1/account?usernames={username}"
        resp = self._safe_get(url)
        data = resp.json()
        
        try:
            if not data.get('response'):
                raise ValueError(f"User '{username}' not found or API denied access.")
            return data['response'][0]
        except (KeyError, IndexError):
            raise Exception(f"Could not resolve username: {username}")

    def fetch_timeline_page(self, model_id: str, cursor: str = "0") -> dict:
        """Fetches a single page of the timeline."""
        url = f"https://apiv3.fansly.com/api/v1/timelinenew/{model_id}?before={cursor}&after=0"
        resp = self._safe_get(url)
        return resp.json()

    def fetch_full_timeline(self, username: str, max_pages: int = 0):
        """Fetches the timeline, saves raw output to .tmp/raw_response.json"""
        print(f"[FETCH] Resolving user: {username}")
        profile = self.resolve_user(username)
        model_id = profile['id']
        print(f"[FETCH] Found ID: {model_id}")
        
        all_posts = []
        all_media = []
        all_bundles = []
        cursor = "0"
        page_count = 0
        
        os.makedirs(TMP_DIR, exist_ok=True)
        raw_file = os.path.join(TMP_DIR, "raw_response.json")
        
        while True:
            print(f"[FETCH] Fetching page {page_count + 1} (Cursor: {cursor})...")
            data = self.fetch_timeline_page(model_id, cursor)
            
            response_block = data.get('response', {})
            posts = response_block.get('posts', [])
            media = response_block.get('accountMedia', [])
            bundles = response_block.get('accountMediaBundles', [])
            
            if not posts:
                print("[FETCH] End of timeline reached.")
                break
                
            all_posts.extend(posts)
            all_media.extend(media)
            all_bundles.extend(bundles)
            
            cursor = posts[-1].get('id', '0')
            page_count += 1
            
            if max_pages > 0 and page_count >= max_pages:
                print(f"[FETCH] Reached max pages limit ({max_pages}).")
                break
                
            # Respect rate limiting per Go script (3s interval theoretically, but we use 1.5s here)
            time.sleep(1.5)
            
        # Combine into a single raw payload imitating a single page response
        combined_payload = {
            "success": True,
            "response": {
                "profile": profile,
                "posts": all_posts,
                "accountMedia": all_media,
                "accountMediaBundles": all_bundles
            }
        }
        
        with open(raw_file, "w", encoding="utf-8") as f:
            json.dump(combined_payload, f, indent=4)
            
        print(f"[FETCH] Successfully fetched {len(all_posts)} posts. Saved to {raw_file}")
        return combined_payload

if __name__ == "__main__":
    # Test execution
    manager = FetchManager()
    # Replace 'fansly' with a real username to test, e.g. a free profile
    manager.fetch_full_timeline("fansly", max_pages=1)
