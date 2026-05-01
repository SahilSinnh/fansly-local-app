import webview
import os
import sys

# Ensure local tools can be imported
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from tools.fetch_tool import FetchManager
from tools.data_model import DataModeler
from tools.downloader import DownloadManager

class Api:
    def __init__(self):
        try:
            self.fetcher = FetchManager()
            self.downloader = DownloadManager()
            print("[API] Subsystems initialized.")
        except Exception as e:
            print(f"[API ERROR] Initialization failed: {e}")
            self.fetcher = None
            self.downloader = None

    def fetch_timeline(self, username: str):
        """Called from JS to fetch timeline and return normalized Pydantic JSON list."""
        print(f"[API] Fetching timeline for {username}...")
        if not self.fetcher:
            return []
            
        try:
            # We fetch 1 page for UI responsiveness, can be expanded
            raw_data = self.fetcher.fetch_full_timeline(username, max_pages=1)
            response_block = raw_data.get('response', {})
            
            # Normalize with DataModeler
            posts = DataModeler.parse_timeline(response_block)
            
            # Convert Pydantic models to pure dicts for pywebview to serialize
            return [p.model_dump() for p in posts]
            
        except Exception as e:
            print(f"[API ERROR] fetch_timeline failed: {e}")
            return []

    def download_media(self, media_dict: dict):
        """Called from JS to download media. Wraps downloader."""
        print(f"[API] Downloading media {media_dict.get('media_id')}...")
        if not self.downloader:
            return {"success": False, "error": "Downloader not initialized."}
            
        return self.downloader.download_media(media_dict)

def main():
    print("[MAIN] Starting Sly Orchestrator...")
    api = Api()
    
    html_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "ui", "index.html")
    
    # We must use a backend that supports evaluate_js robustly. PySide6 or cef.
    # Since we set up PySide6 earlier:
    webview.create_window(
        'Sly Timeline', 
        url=f'file:///{html_path.replace(chr(92), "/")}', # Handle Windows backslashes
        js_api=api,
        width=1000, 
        height=800,
        background_color='#141E28'
    )
    
    webview.start(gui='pyside6', debug=True)

if __name__ == '__main__':
    main()
