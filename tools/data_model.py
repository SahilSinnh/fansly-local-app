import json
import os
import time
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator
from datetime import datetime

class MediaModel(BaseModel):
    media_id: str
    media_type: str  # 'video' | 'image'
    mimetype: Optional[str] = "N/A"
    length_seconds: Optional[int] = 0
    size_mb: Optional[float] = 0.0
    resolution: Optional[str] = "HIDDEN"
    preview_url: Optional[str] = None
    stream_url: Optional[str] = None  # Direct or M3U8 url
    cloudfront_cookies: Optional[Dict[str, str]] = Field(default_factory=dict)

class PostModel(BaseModel):
    post_id: str
    text: str
    date: str
    raw_ts: int
    media_list: List[MediaModel] = Field(default_factory=list)

class DataModeler:
    """Normalizes raw Fansly JSON into safe Pydantic payloads."""
    
    @staticmethod
    def _parse_metadata(metadata_str: str) -> Dict[str, Any]:
        """Safely parses a JSON string metadata field."""
        if not metadata_str:
            return {}
        try:
            return json.loads(metadata_str)
        except json.JSONDecodeError:
            return {}

    @classmethod
    def parse_timeline(cls, raw_data: Dict[str, Any]) -> List[PostModel]:
        """Parses the 'response' block of the timeline JSON."""
        posts_raw = raw_data.get('posts', [])
        media_raw = raw_data.get('accountMedia', [])
        
        # Build lookup table for media
        media_lookup = {m.get('id'): m for m in media_raw if m.get('id')}
        
        parsed_posts = []
        
        for p in posts_raw:
            post_id = p.get('id', '')
            if not post_id:
                continue
                
            text = p.get('content', '') or ''
            raw_ts = p.get('createdAt', 0)
            date_str = datetime.fromtimestamp(raw_ts).isoformat() if raw_ts else ""
            
            media_list = []
            attachments = p.get('attachments', [])
            
            for att in attachments:
                m_id = att.get('contentId')
                if not m_id:
                    continue
                    
                m_info = media_lookup.get(m_id)
                if not m_info:
                    continue
                    
                media_root = m_info.get('media', {})
                if not media_root:
                    continue
                
                # Basic fields
                media_type_code = media_root.get('type')
                media_type = "video" if media_type_code == 2 else "image"
                mimetype = media_root.get('mimetype', 'N/A')
                width = media_root.get('width')
                height = media_root.get('height')
                resolution = f"{width}x{height}" if width and height else "HIDDEN"
                
                # File size (often missing, or in m_info)
                size_bytes = m_info.get('filesize', 0)
                size_mb = round(size_bytes / (1024 * 1024), 2) if size_bytes else 0.0
                
                # Duration (nested in metadata)
                meta_str = media_root.get('metadata', '{}')
                meta_dict = cls._parse_metadata(meta_str)
                duration = int(meta_dict.get('duration', 0))
                
                # URLs & CloudFront
                preview_url = None
                stream_url = None
                cf_cookies = {}
                
                variants = media_root.get('variants', [])
                
                for v in variants:
                    v_type = v.get('type')
                    locations = v.get('locations', [])
                    if not locations:
                        continue
                        
                    loc_data = locations[0]
                    loc_url = loc_data.get('location')
                    
                    if v_type in (1, 3) and not preview_url: # Thumbnail
                        preview_url = loc_url
                        
                    elif v_type == 302: # M3U8 Stream
                        stream_url = loc_url
                        # Extract CloudFront Cookies
                        cf_meta = loc_data.get('metadata', {})
                        if "Key-Pair-Id" in cf_meta:
                            cf_cookies = {
                                "CloudFront-Key-Pair-Id": cf_meta.get("Key-Pair-Id", ""),
                                "CloudFront-Signature": cf_meta.get("Signature", ""),
                                "CloudFront-Policy": cf_meta.get("Policy", "")
                            }
                
                # Fallback for direct image URL if no M3U8 stream
                if media_type == "image" and not stream_url:
                    root_locations = media_root.get('locations', [])
                    if root_locations:
                        stream_url = root_locations[0].get('location')
                
                # Create Media Model
                media_model = MediaModel(
                    media_id=m_id,
                    media_type=media_type,
                    mimetype=mimetype,
                    length_seconds=duration,
                    size_mb=size_mb,
                    resolution=resolution,
                    preview_url=preview_url,
                    stream_url=stream_url,
                    cloudfront_cookies=cf_cookies
                )
                media_list.append(media_model)
                
            post_model = PostModel(
                post_id=post_id,
                text=text,
                date=date_str,
                raw_ts=raw_ts,
                media_list=media_list
            )
            parsed_posts.append(post_model)
            
        return parsed_posts

if __name__ == "__main__":
    # Test execution against sample data
    sample_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Refs", "sampledata.json")
    if os.path.exists(sample_path):
        with open(sample_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        posts = DataModeler.parse_timeline(data.get('response', {}))
        print(f"[DATA] Successfully parsed {len(posts)} posts from sample data.")
        
        # Print a sample output for verification
        if posts:
            print("\nSample Post JSON:")
            print(posts[0].model_dump_json(indent=2))
    else:
        print("[DATA] Sample data not found, skipping test.")
