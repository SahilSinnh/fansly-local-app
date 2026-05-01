import os
import subprocess
import httpx
from typing import Dict, Any

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

class DownloadManager:
    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self.check_ffmpeg()

    def check_ffmpeg(self):
        """Checks if ffmpeg is installed and available in PATH."""
        try:
            subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except FileNotFoundError:
            print("[WARNING] ffmpeg not found in PATH. M3U8 downloads will fail.")

    def download_image(self, media: Dict[str, Any]) -> str:
        url = media.get('stream_url') or media.get('preview_url')
        if not url:
            raise ValueError("No valid URL found for image download.")
            
        media_id = media.get('media_id', 'unknown')
        # Simple extraction of extension from URL, fallback to .jpg
        ext = ".jpg"
        if ".png" in url: ext = ".png"
        elif ".jpeg" in url: ext = ".jpeg"
        
        filename = f"{media_id}{ext}"
        filepath = os.path.join(DATA_DIR, filename)
        
        print(f"[DOWNLOAD] Downloading image {media_id} to {filepath}")
        
        # We might need headers if CloudFront blocks direct access without cookies, 
        # but images often have auth params in query string.
        with httpx.stream("GET", url) as response:
            response.raise_for_status()
            with open(filepath, "wb") as f:
                for chunk in response.iter_bytes():
                    f.write(chunk)
                    
        return filepath

    def download_video(self, media: Dict[str, Any]) -> str:
        url = media.get('stream_url')
        if not url:
            raise ValueError("No stream URL found for video download.")
            
        media_id = media.get('media_id', 'unknown')
        filename = f"{media_id}.mp4"
        filepath = os.path.join(DATA_DIR, filename)
        
        print(f"[DOWNLOAD] Downloading video {media_id} to {filepath} using ffmpeg...")
        
        # Append CloudFront cookies to URL as query parameters
        cf = media.get('cloudfront_cookies', {})
        final_url = url
        if cf and cf.get('CloudFront-Key-Pair-Id'):
            separator = "&" if "?" in final_url else "?"
            params = f"Key-Pair-Id={cf['CloudFront-Key-Pair-Id']}&Signature={cf['CloudFront-Signature']}&Policy={cf['CloudFront-Policy']}"
            final_url += separator + params

        # ffmpeg command to download and remux HLS to mp4
        # -y : overwrite output
        # -i : input url
        # -c copy : copy codec (no re-encoding, fast)
        # -bsf:a aac_adtstoasc : bitstream filter for AAC audio
        cmd = [
            "ffmpeg",
            "-y",
            "-i", final_url,
            "-c", "copy",
            "-bsf:a", "aac_adtstoasc",
            filepath
        ]
        
        try:
            # We use check=True to raise exception on failure
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            return filepath
        except subprocess.CalledProcessError as e:
            error_msg = e.stderr.decode('utf-8')
            print(f"[DOWNLOAD] FFmpeg error: {error_msg}")
            raise Exception(f"FFmpeg failed: {error_msg}")

    def download_media(self, media: Dict[str, Any]) -> dict:
        """Main entry point for downloading media."""
        try:
            m_type = media.get('media_type')
            if m_type == 'video':
                path = self.download_video(media)
            else:
                path = self.download_image(media)
                
            return {"success": True, "path": path}
        except Exception as e:
            print(f"[DOWNLOAD ERROR] {str(e)}")
            return {"success": False, "error": str(e)}

if __name__ == "__main__":
    # Test execution placeholder
    mgr = DownloadManager()
    print("[DOWNLOAD] DownloadManager initialized successfully.")
