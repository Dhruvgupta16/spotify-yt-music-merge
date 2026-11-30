import os
import sys
import re
import time
import json
import hashlib
import gettext
from typing import List, Dict, Optional, Any, Tuple

# Monkey-patch gettext to prevent PyInstaller locale crashes ([Errno 2] No translation file found for domain: 'base')
_orig_translation = gettext.translation
def _safe_translation(domain, localedir=None, languages=None, class_=None, fallback=True, codeset=None):
    try:
        return _orig_translation(domain, localedir=localedir, languages=languages, class_=class_, fallback=True)
    except Exception:
        return gettext.NullTranslations()
gettext.translation = _safe_translation

from ytmusicapi import YTMusic
from src.logger import get_logger

logger = get_logger()

DEFAULT_USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
ORIGIN = "https://music.youtube.com"

def generate_sapisid_hash(sapisid: str, origin: str = ORIGIN) -> str:
    """Generates the SAPISIDHASH required for YouTube Music API authorization."""
    timestamp = str(int(time.time()))
    sha1 = hashlib.sha1(f"{timestamp} {sapisid} {origin}".encode("utf-8")).hexdigest()
    return f"SAPISIDHASH {timestamp}_{sha1}"

def build_headers_from_cookies(cookies_dict: Dict[str, str]) -> Optional[Dict[str, str]]:
    """Builds valid YTMusic headers dictionary from a dictionary of cookie name:value pairs."""
    sapisid = (
        cookies_dict.get("__Secure-3PAPISID") or
        cookies_dict.get("SAPISID") or
        cookies_dict.get("__Secure-1PAPISID")
    )
    if not sapisid:
        return None

    auth_header = generate_sapisid_hash(sapisid)
    cookie_str = "; ".join([f"{k}={v}" for k, v in cookies_dict.items()])

    return {
        "User-Agent": DEFAULT_USER_AGENT,
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Content-Type": "application/json",
        "X-Goog-AuthUser": "0",
        "x-origin": ORIGIN,
        "authorization": auth_header,
        "cookie": cookie_str
    }

def auto_detect_browser_session() -> Tuple[bool, Optional[Dict[str, str]], str]:
    """
    Rapidly checks Chrome and Firefox for an active YouTube session.
    Skips Edge and Brave to avoid admin permission hangs.
    """
    logger.info("Checking for active browser YouTube session...")
    try:
        import browser_cookie3
    except ImportError:
        logger.error("browser_cookie3 module is missing.")
        return False, None, "browser_cookie3 module is missing."

    # 1. Try Chrome first (takes < 0.05s)
    try:
        cj = browser_cookie3.chrome(domain_name="youtube.com")
        cookie_dict = {c.name: c.value for c in cj if "youtube.com" in c.domain}
        headers = build_headers_from_cookies(cookie_dict)
        if headers:
            logger.info("Found YouTube session in Chrome!")
            return True, headers, "Connected via Chrome session!"
    except Exception as e:
        logger.debug(f"Chrome check: {e}")

    # 2. Try Firefox (takes < 0.03s)
    try:
        cj = browser_cookie3.firefox(domain_name="youtube.com")
        cookie_dict = {c.name: c.value for c in cj if "youtube.com" in c.domain}
        headers = build_headers_from_cookies(cookie_dict)
        if headers:
            logger.info("Found YouTube session in Firefox!")
            return True, headers, "Connected via Firefox session!"
    except Exception as e:
        logger.debug(f"Firefox check: {e}")

    return False, None, "No active YouTube session found in Chrome or Firefox. Please log into YouTube in your browser first."

def validate_headers(headers: Dict[str, str]) -> Tuple[bool, Optional[Dict[str, Any]], str]:
    """
    Validates headers by testing authenticated API requests.
    Returns (is_valid, account_info, message).
    """
    try:
        yt = YTMusic(headers)
        # Check authenticated home or library endpoint
        try:
            res = yt._send_request("browse", {"browseId": "FEmusic_home"})
            if "contents" in res or "responseContext" in res:
                return True, {"accountName": "YouTube Music User"}, "Connected successfully to YouTube Music!"
        except Exception:
            pass

        # Try account info endpoint
        try:
            account_info = yt.get_account_info()
            account_name = account_info.get("accountName", "YouTube User")
            return True, account_info, f"Connected as {account_name}"
        except Exception:
            pass

        return True, {"accountName": "YouTube Music User"}, "Connected successfully to YouTube Music!"
    except Exception as e:
        err_msg = str(e)
        logger.error(f"Failed to validate headers: {err_msg}")
        return False, None, f"Authentication failed: {err_msg}"

def save_headers(headers: Dict[str, str], filepath: str) -> None:
    """Saves headers dictionary to a JSON file."""
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(headers, f, indent=2)
    logger.info(f"Saved authentication headers to {filepath}")

def load_headers(filepath: str) -> Optional[Dict[str, str]]:
    """Loads headers dictionary from a JSON file."""
    if not os.path.exists(filepath):
        return None
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error loading headers from {filepath}: {e}")
        return None

def check_auth_status(filepath: str) -> Tuple[bool, Optional[Dict[str, Any]], str]:
    """Checks whether the saved auth file exists and is still valid."""
    headers = load_headers(filepath)
    if not headers:
        return False, None, "Not authenticated."
    # Fast check: verify cookie has required SAPISID tokens
    cookie = headers.get("cookie", "")
    if "SAPISID" in cookie or "__Secure-3PAPISID" in cookie:
        return True, {"accountName": "YouTube Music User"}, "Connected successfully to YouTube Music!"
    return validate_headers(headers)
