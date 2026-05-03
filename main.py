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
            self._window = None
            self._fetcher = FetchManager()
            self._downloader = DownloadManager()
            print("[API] Subsystems initialized.")
        except Exception as e:
            print(f"[API ERROR] Initialization failed: {e}")
            self._fetcher = None
            self._downloader = None

    def fetch_timeline(self, username: str):
        """Called from JS to fetch timeline and return normalized Pydantic JSON list."""
        print(f"[API] Fetching timeline for {username}...")
        if not self._fetcher:
            return {"profile": {}, "posts": []}
            
        try:
            raw_data = self._fetcher.fetch_full_timeline(username, max_pages=0)
            response_block = raw_data.get('response', {})
            
            # Normalize with DataModeler
            profile = DataModeler.parse_profile(response_block.get('profile', {}))
            posts = DataModeler.parse_timeline(response_block)
            
            # Convert Pydantic models to pure dicts for pywebview to serialize
            return {
                "profile": profile.model_dump(),
                "posts": [p.model_dump() for p in posts]
            }
            
        except Exception as e:
            print(f"[API ERROR] fetch_timeline failed: {e}")
            import traceback
            traceback.print_exc()
            return {"error": str(e), "profile": {}, "posts": []}

    def set_window(self, window):
        self._window = window
        self._downloader.set_window(window)

    def download_media(self, media_dict: dict, task_id: str):
        """Called from JS to download media. Runs asynchronously."""
        print(f"[API] Downloading media {media_dict.get('media_id')}...")
        if not self._downloader:
            return {"success": False, "error": "Downloader not initialized."}
            
        import threading
        thread = threading.Thread(target=self._downloader.download_media_async, args=(media_dict, task_id))
        thread.start()
        return {"success": True, "status": "started", "task_id": task_id}
        
    def cancel_download(self, task_id: str):
        if self._downloader:
            self._downloader.cancel_download(task_id)
        return True

def main():
    print("[MAIN] Starting Sly Orchestrator...")
    api = Api()
    
    html_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "ui", "index.html")
    
    # We must use a backend that supports evaluate_js robustly. PySide6 or cef.
    # Since we set up PySide6 earlier:
    window = webview.create_window(
        'Sly Timeline', 
        url=f'file:///{html_path.replace(chr(92), "/")}', # Handle Windows backslashes
        js_api=api,
        width=1000, 
        height=800,
        background_color='#141E28'
    )
    api.set_window(window)
    
    # Ignore deprecation warning from httpx
    import warnings
    warnings.filterwarnings("ignore", message=".*URL.raw is deprecated.*")
    
    webview.start(gui='pyside6', debug=False)

if __name__ == '__main__':
    main()
