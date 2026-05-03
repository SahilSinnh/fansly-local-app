import json
import os
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime

class ProfileModel(BaseModel):
    id: str
    username: str
    display_name: str
    avatar_url: Optional[str] = None
    banner_url: Optional[str] = None
    about: Optional[str] = None
    
class StatsModel(BaseModel):
    likes: int = 0
    replies: int = 0
    tips: float = 0.0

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
    access: bool = False

class PostModel(BaseModel):
    post_id: str
    text: str
    date: str
    raw_ts: int
    stats: StatsModel = Field(default_factory=StatsModel)
    media_list: List[MediaModel] = Field(default_factory=list)

class DataModeler:
    """Normalizes raw Fansly JSON into safe Pydantic payloads."""
    
    @staticmethod
    def _parse_metadata(metadata_str: str) -> Dict[str, Any]:
        if not metadata_str:
            return {}
        try:
            return json.loads(metadata_str)
        except json.JSONDecodeError:
            return {}

    @classmethod
    def parse_profile(cls, profile_raw: Dict[str, Any]) -> ProfileModel:
        if not profile_raw:
            return ProfileModel(id="", username="", display_name="Unknown")
        
        avatar_url = None
        banner_url = None
        
        avatar = profile_raw.get('avatar', {})
        if avatar and avatar.get('locations'):
            avatar_url = avatar['locations'][0].get('location')
            
        banner = profile_raw.get('banner', {})
        if banner and banner.get('locations'):
            banner_url = banner['locations'][0].get('location')
            
        return ProfileModel(
            id=profile_raw.get('id') or '',
            username=profile_raw.get('username') or '',
            display_name=profile_raw.get('displayName') or '',
            avatar_url=avatar_url,
            banner_url=banner_url,
            about=profile_raw.get('about') or ''
        )

    @classmethod
    def parse_timeline(cls, raw_data: Dict[str, Any]) -> List[PostModel]:
        posts_raw = raw_data.get('posts', [])
        media_raw = raw_data.get('accountMedia', [])
        bundles_raw = raw_data.get('accountMediaBundles', [])
        
        media_lookup = {m.get('id'): m for m in media_raw if m.get('id')}
        bundle_lookup = {b.get('id'): b for b in bundles_raw if b.get('id')}
        
        parsed_posts = []
        
        for p in posts_raw:
            post_id = p.get('id', '')
            if not post_id:
                continue
                
            text = p.get('content', '') or ''
            raw_ts = p.get('createdAt', 0)
            date_str = datetime.fromtimestamp(raw_ts).isoformat() if raw_ts else ""
            
            stats = StatsModel(
                likes=p.get('likeCount', 0),
                replies=p.get('replyCount', 0),
                tips=float(p.get('totalTipAmount', 0))
            )
            
            media_list = []
            attachments = p.get('attachments', [])
            
            # Resolve all ordered media IDs from attachments
            ordered_ids = []
            seen_ids = set()
            for att in attachments:
                ctype = att.get('contentType')
                cid = att.get('contentId')
                if not cid:
                    continue
                if ctype == 1:
                    if cid not in seen_ids:
                        ordered_ids.append(cid)
                        seen_ids.add(cid)
                elif ctype == 2:
                    bundle = bundle_lookup.get(cid)
                    if bundle:
                        contents = bundle.get('bundleContent', [])
                        contents = sorted(contents, key=lambda x: x.get('pos', 0))
                        for item in contents:
                            am_id = item.get('accountMediaId')
                            if am_id and am_id not in seen_ids:
                                ordered_ids.append(am_id)
                                seen_ids.add(am_id)
            
            for m_id in ordered_ids:
                m_info = media_lookup.get(m_id)
                if not m_info:
                    continue
                    
                access = m_info.get('access', False)
                media_root = m_info.get('media', {})
                preview_root = m_info.get('preview', {})
                
                target_obj = media_root if media_root else preview_root
                if not target_obj:
                    continue
                
                media_type_code = target_obj.get('type')
                media_type = "video" if media_type_code == 2 else "image"
                mimetype = target_obj.get('mimetype', 'N/A')
                width = target_obj.get('width')
                height = target_obj.get('height')
                resolution = f"{width}x{height}" if width and height else "HIDDEN"
                
                size_bytes = m_info.get('filesize', 0)
                size_mb = round(size_bytes / (1024 * 1024), 2) if size_bytes else 0.0
                
                meta_str = target_obj.get('metadata', '{}')
                meta_dict = cls._parse_metadata(meta_str)
                duration = int(meta_dict.get('duration', 0))
                
                preview_url = None
                stream_url = None
                cf_cookies = {}
                
                def extract_urls(root_obj):
                    nonlocal preview_url, stream_url, cf_cookies
                    variants = root_obj.get('variants', [])
                    for v in variants:
                        v_type = v.get('type')
                        locations = v.get('locations', [])
                        if not locations:
                            continue
                        loc_data = locations[0]
                        loc_url = loc_data.get('location')
                        
                        if v_type in (1, 3, 4) and not preview_url:
                            preview_url = loc_url
                            
                        elif v_type in (302, 303) and not stream_url:
                            stream_url = loc_url
                            cf_meta = loc_data.get('metadata', {})
                            if "Key-Pair-Id" in cf_meta:
                                cf_cookies = {
                                    "CloudFront-Key-Pair-Id": cf_meta.get("Key-Pair-Id", ""),
                                    "CloudFront-Signature": cf_meta.get("Signature", ""),
                                    "CloudFront-Policy": cf_meta.get("Policy", "")
                                }
                    
                    if not stream_url:
                        root_locations = root_obj.get('locations', [])
                        if root_locations:
                            stream_url = root_locations[0].get('location')
                
                extract_urls(media_root)
                if not preview_url and preview_root:
                    extract_urls(preview_root)
                
                media_model = MediaModel(
                    media_id=m_id,
                    media_type=media_type,
                    mimetype=mimetype,
                    length_seconds=duration,
                    size_mb=size_mb,
                    resolution=resolution,
                    preview_url=preview_url,
                    stream_url=stream_url,
                    cloudfront_cookies=cf_cookies,
                    access=access
                )
                media_list.append(media_model)
                
            post_model = PostModel(
                post_id=post_id,
                text=text,
                date=date_str,
                raw_ts=raw_ts,
                stats=stats,
                media_list=media_list
            )
            parsed_posts.append(post_model)
            
        return parsed_posts

if __name__ == "__main__":
    sample_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Refs", "sampledata.json")
    if os.path.exists(sample_path):
        with open(sample_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        posts = DataModeler.parse_timeline(data.get('response', {}))
        print(f"[DATA] Successfully parsed {len(posts)} posts from sample data.")
        if posts:
            print("\nSample Post JSON:")
            print(posts[0].model_dump_json(indent=2))
