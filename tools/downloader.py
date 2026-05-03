import os
import subprocess
import httpx
from typing import Dict, Any

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data/Downloads")

class DownloadManager:
    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self._window = None
        self.active_tasks = {}
        self.check_ffmpeg()
        
    def set_window(self, window):
        self._window = window

    def _send_event(self, event_data: dict):
        if self._window:
            import json
            # Need to escape quotes properly for JS
            json_str = json.dumps(event_data).replace("\\", "\\\\").replace("'", "\\'").replace('"', '\\"')
            self._window.evaluate_js(f'window.handleDownloadEvent("{json_str}")')

    def check_ffmpeg(self):
        """Checks if ffmpeg is installed and available in PATH."""
        try:
            subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except FileNotFoundError:
            print("[WARNING] ffmpeg not found in PATH. M3U8 downloads will fail.")

    def _generate_filepath(self, media: Dict[str, Any], ext: str) -> str:
        username = media.get('profile_username', 'unknown_user')
        dt_str = media.get('post_datetime', '').replace(':', '').replace('-', '')[:14] # e.g. 20260502T051100
        if not dt_str: dt_str = "00000000T000000"
        post_id = media.get('post_id', 'unknown_post')
        
        caption = media.get('post_caption', '')
        # Clean caption: keep alphanumeric, space, #, $, %
        clean_caption = "".join(c for c in caption if c.isalnum() or c in " #$%")
        clean_caption = clean_caption.strip().replace(' ', '_')[:40]
        if clean_caption:
            clean_caption = f"_{clean_caption}"
            
        media_index = media.get('media_index', 0)
        idx_str = f"_{media_index + 1:02d}"
            
        filename = f"{dt_str}_{post_id}{clean_caption}{idx_str}{ext}"
        
        user_dir = os.path.join(DATA_DIR, username)
        os.makedirs(user_dir, exist_ok=True)
        return os.path.join(user_dir, filename)

    def download_image(self, media: Dict[str, Any], task_id: str) -> str:
        url = media.get('stream_url') or media.get('preview_url')
        if not url:
            raise ValueError("No valid URL found for image download.")
            
        ext = ".jpg"
        if ".png" in url: ext = ".png"
        elif ".jpeg" in url: ext = ".jpeg"
        
        filepath = self._generate_filepath(media, ext)
        if os.path.exists(filepath):
            print(f"[DOWNLOAD] File {filepath} already exists. Skipping download.")
            self._send_event({"type": "progress", "taskId": task_id, "progress": 100})
            return filepath
            
        print(f"[DOWNLOAD] Downloading image to {filepath}")
        
        with httpx.stream("GET", url) as response:
            response.raise_for_status()
            total_size = int(response.headers.get("content-length", 0))
            downloaded = 0
            
            # Allow cancel via active_tasks
            self.active_tasks[task_id] = {"type": "httpx", "response": response}
            
            with open(filepath, "wb") as f:
                for chunk in response.iter_bytes():
                    if task_id not in self.active_tasks:
                        raise Exception("Cancelled")
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        progress = int((downloaded / total_size) * 100)
                        self._send_event({"type": "progress", "taskId": task_id, "progress": progress})
                        
        return filepath

    def download_video(self, media: Dict[str, Any], task_id: str) -> str:
        url = media.get('stream_url')
        if not url:
            raise ValueError("No stream URL found for video download.")
            
        filepath = self._generate_filepath(media, ".mp4")
        if os.path.exists(filepath):
            print(f"[DOWNLOAD] File {filepath} already exists. Skipping download.")
            self._send_event({"type": "progress", "taskId": task_id, "progress": 100})
            return filepath
            
        print(f"[DOWNLOAD] Downloading video to {filepath} using ffmpeg...")
        
        cf = media.get('cloudfront_cookies', {})
        headers_arg = "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36\r\n"
        
        if cf and cf.get('CloudFront-Key-Pair-Id'):
            cookie_str = f"CloudFront-Key-Pair-Id={cf['CloudFront-Key-Pair-Id']}; CloudFront-Signature={cf['CloudFront-Signature']}; CloudFront-Policy={cf['CloudFront-Policy']}"
            headers_arg += f"Cookie: {cookie_str}\r\n"

        cmd = [
            "ffmpeg",
            "-y",
            "-headers", headers_arg,
            "-i", url,
            "-c", "copy",
            "-bsf:a", "aac_adtstoasc",
            filepath
        ]
        
        try:
            # We use Popen to allow cancellation
            process = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            self.active_tasks[task_id] = {"type": "ffmpeg", "process": process}
            
            # FFmpeg doesn't easily give 0-100% without duration parsing, so we just wait
            # We can send an initial progress
            self._send_event({"type": "progress", "taskId": task_id, "progress": 10})
            
            stdout, stderr = process.communicate()
            
            if process.returncode != 0:
                if task_id not in self.active_tasks:
                     raise Exception("Cancelled")
                error_msg = stderr.decode('utf-8', errors='ignore')
                raise Exception(f"FFmpeg failed: {error_msg}")
                
            self._send_event({"type": "progress", "taskId": task_id, "progress": 100})
            return filepath
        except Exception as e:
            if task_id not in self.active_tasks:
                raise Exception("Cancelled")
            raise e
        finally:
            if task_id in self.active_tasks:
                del self.active_tasks[task_id]

    def download_media_async(self, media: Dict[str, Any], task_id: str):
        try:
            m_type = media.get('media_type')
            if m_type == 'video':
                path = self.download_video(media, task_id)
            else:
                path = self.download_image(media, task_id)
                
            if task_id in self.active_tasks:
                del self.active_tasks[task_id]
                
            self._send_event({"type": "complete", "taskId": task_id, "path": path})
        except Exception as e:
            msg = str(e)
            print(f"[DOWNLOAD ERROR] {msg}")
            self._send_event({"type": "error", "taskId": task_id, "error": msg})
            
    def cancel_download(self, task_id: str):
        task = self.active_tasks.pop(task_id, None)
        if task:
            if task["type"] == "httpx":
                try: task["response"].close()
                except: pass
            elif task["type"] == "ffmpeg":
                try: task["process"].terminate()
                except: pass
        self._send_event({"type": "error", "taskId": task_id, "error": "Cancelled by user."})

if __name__ == "__main__":
    # Test execution placeholder
    mgr = DownloadManager()
    print("[DOWNLOAD] DownloadManager initialized successfully.")
