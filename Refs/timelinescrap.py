import httpx
import time
import json
from datetime import datetime
from urllib.parse import urlparse
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

class FanslyScraper:
    def __init__(self, auth_token, user_agent):
        self.token = auth_token
        self.user_agent = user_agent
        self.check_key = "Y77p389m9n8493n3M879s6"
        self.client = httpx.Client(http2=True, timeout=30.0)

    def _get_signature(self, url):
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

    def fetch_full_archive(self, username):
        # 1. Resolve User
        u_url = f"https://apiv3.fansly.com/api/v1/account?usernames={username}"
        r = self.client.get(u_url, headers=self.get_headers(u_url))
        model_id = r.json()['response'][0]['id']

        all_posts = []
        cursor = "0"
        
        while True:
            # 2. Request Timeline Page   [This generates sampledata.json]
            url = f"https://apiv3.fansly.com/api/v1/timelinenew/{model_id}?before={cursor}&after=0"
            resp = self.client.get(url, headers=self.get_headers(url))
            
            if resp.status_code == 429:
                print("Rate limited... waiting 10s")
                time.sleep(10)
                continue
            print(json.dumps(resp.json(), indent=4))
            data = resp.json().get('response', {})
            posts = data.get('posts', [])
            
            if not posts:
                break # We hit the end of the line

            # 3. THE KEY: Create a lookup map for Media Metadata
            # This links the contentId to the actual file info
            media_lookup = {m['id']: m for m in data.get('accountMedia', [])}

            for p in posts:
                readable_date = datetime.fromtimestamp(p['createdAt']).strftime('%Y-%m-%d %H:%M:%S')
                
                entry = {
                    "post_id": p['id'],
                    "text": p.get('content', ""),
                    "date": readable_date,
                    "raw_ts": p['createdAt'],
                    "media_list": []
                }

                for att in p.get('attachments', []):
                    m_id = att.get('contentId')
                    m_info = media_lookup.get(m_id, {})
                    
                    # Extract Metadata
                    raw_size = m_info.get('filesize', 0)
                    duration = m_info.get('duration') # In seconds
                    
                    entry["media_list"].append({
                        "media_id": m_id,
                        "media_type": "video" if m_info.get('mediaType') == 2 else "image",
                        "mimetype": m_info.get('mimetype', "N/A"),
                        "length_seconds": duration,
                        "size_mb": round(raw_size / (1024 * 1024), 2),
                        "resolution": f"{m_info.get('width')}x{m_info.get('height')}" if m_info.get('width') else "HIDDEN"
                    })
                
                all_posts.append(entry)

            # Update Pagination Cursor
            cursor = posts[-1]['id']
            print(f"Captured {len(all_posts)} posts...")
            time.sleep(1.2) # Avoid getting banned

        # 4. Final Sort: Descending (Newest First)
        all_posts.sort(key=lambda x: x['raw_ts'], reverse=True)
        return all_posts

# --- RUN ---
auth_token = "***********"
user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36"

scraper = FanslyScraper(auth_token, user_agent)
final_data = scraper.fetch_full_archive("***")