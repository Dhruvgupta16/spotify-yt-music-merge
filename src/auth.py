import os
import time
import json
import hashlib
from typing import List, Dict, Optional, Any

def cookies_to_headers(cookies_list: List[Any]) -> Optional[Dict[str, str]]:
    """
    Converts cookies from a webview session into ytmusicapi-compatible browser headers.
    """
    cookie_dict = {}
    for c in cookies_list:
        if isinstance(c, dict):
            name = c.get("name")
            val = c.get("value")
        else:
            name = getattr(c, "Name", None) or getattr(c, "name", None)
            val = getattr(c, "Value", None) or getattr(c, "value", None)
        if name and val:
            cookie_dict[name] = val

    if "__Secure-3PAPISID" not in cookie_dict and "SAPISID" not in cookie_dict:
        return None

    sapisid = cookie_dict.get("__Secure-3PAPISID") or cookie_dict.get("SAPISID")
    origin = "https://music.youtube.com"
    timestamp = str(int(time.time()))
    sha1 = hashlib.sha1(f"{timestamp} {sapisid} {origin}".encode()).hexdigest()
    auth_header = f"SAPISIDHASH {timestamp}_{sha1}"
    cookie_str = "; ".join([f"{k}={v}" for k, v in cookie_dict.items()])

    return {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Content-Type": "application/json",
        "X-Goog-AuthUser": "0",
        "x-origin": origin,
        "authorization": auth_header,
        "cookie": cookie_str
    }

def save_headers(headers: Dict[str, str], filepath: str) -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(headers, f, indent=2)

def load_headers(filepath: str) -> Optional[Dict[str, str]]:
    if not os.path.exists(filepath):
        return None
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None
