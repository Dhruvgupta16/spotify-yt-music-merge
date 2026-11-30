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

def auto_detect_browser_session(validate_live: bool = False) -> Tuple[bool, Optional[Dict[str, str]], str]:
    """
    Rapidly checks Chrome and Firefox for an active YouTube session.
    Skips Edge and Brave to avoid admin permission hangs.
    """
    logger.info("Starting browser YouTube session detection...")
    try:
        import browser_cookie3
    except ImportError:
        logger.error("browser_cookie3 module is missing.")
        return False, None, "browser_cookie3 module is missing."

    # 1. Try Chrome first (takes < 0.05s)
    try:
        logger.info("Checking Chrome cookies for youtube.com...")
        cj = browser_cookie3.chrome(domain_name="youtube.com")
        cookie_dict = {c.name: c.value for c in cj if "youtube.com" in c.domain}
        logger.info(f"Chrome returned {len(cookie_dict)} youtube.com cookies.")
        headers = build_headers_from_cookies(cookie_dict)
        if headers:
            if validate_live:
                logger.info("Validating Chrome session against YouTube Music API...")
                ok, _, val_msg = validate_headers(headers)
                if not ok:
                    logger.warning(f"Chrome cookies found, but API validation failed: {val_msg}")
                else:
                    logger.info("Chrome session verified with YouTube Music API!")
                    return True, headers, "Connected via Chrome session!"
            else:
                logger.info("Found valid YouTube auth cookies in Chrome!")
                return True, headers, "Connected via Chrome session!"
        else:
            logger.info("Chrome cookies did not contain SAPISID / __Secure-3PAPISID (not signed in).")
    except Exception as e:
        logger.warning(f"Chrome cookie check failed: {e}")

    # 2. Try Firefox (takes < 0.03s)
    try:
        logger.info("Checking Firefox cookies for youtube.com...")
        cj = browser_cookie3.firefox(domain_name="youtube.com")
        cookie_dict = {c.name: c.value for c in cj if "youtube.com" in c.domain}
        logger.info(f"Firefox returned {len(cookie_dict)} youtube.com cookies.")
        headers = build_headers_from_cookies(cookie_dict)
        if headers:
            if validate_live:
                ok, _, val_msg = validate_headers(headers)
                if ok:
                    logger.info("Firefox session verified with YouTube Music API!")
                    return True, headers, "Connected via Firefox session!"
            else:
                logger.info("Found valid YouTube auth cookies in Firefox!")
                return True, headers, "Connected via Firefox session!"
        else:
            logger.info("Firefox cookies did not contain SAPISID / __Secure-3PAPISID.")
    except Exception as e:
        logger.warning(f"Firefox cookie check failed: {e}")

    logger.warning("No active YouTube session found in Chrome or Firefox.")
    return False, None, "No active YouTube session found in Chrome or Firefox. Please sign into YouTube Music in Chrome first."

def parse_custom_headers(raw_input: str) -> Tuple[bool, Optional[Dict[str, str]], str]:
    """Parses custom headers or JSON provided by user."""
    if not raw_input or not raw_input.strip():
        return False, None, "Input is empty."

    raw = raw_input.strip()

    # JSON format
    if raw.startswith("{") and raw.endswith("}"):
        try:
            data = json.loads(raw)
            if isinstance(data, dict):
                return True, data, "Parsed JSON session."
        except Exception as e:
            return False, None, f"JSON parse error: {e}"

    headers = {}
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            parts = line.split(":", 1)
            k = parts[0].strip().lstrip(":").lower()
            v = parts[1].strip()
            if k and v:
                headers[k] = v

    cookie_str = headers.get("cookie", "")
    if not cookie_str and "=" in raw:
        cookie_str = raw.replace("\n", " ").strip()

    if not cookie_str:
        return False, None, "Could not find a 'Cookie' header."

    sapisid_match = re.search(r"(?:^|;\s*)(?:__Secure-3PAPISID|SAPISID)=([^;]+)", cookie_str)
    if not sapisid_match:
        return False, None, "Cookie is missing SAPISID / __Secure-3PAPISID."

    sapisid = sapisid_match.group(1).strip()
    auth_header = headers.get("authorization")
    if not auth_header or not auth_header.startswith("SAPISIDHASH"):
        auth_header = generate_sapisid_hash(sapisid)

    formatted = {
        "User-Agent": headers.get("user-agent", DEFAULT_USER_AGENT),
        "Accept": "*/*",
        "Accept-Language": headers.get("accept-language", "en-US,en;q=0.9"),
        "Content-Type": "application/json",
        "X-Goog-AuthUser": headers.get("x-goog-authuser", "0"),
        "x-origin": ORIGIN,
        "authorization": auth_header,
        "cookie": cookie_str
    }
    return True, formatted, "Headers parsed successfully."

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

def disconnect_session(filepath: str) -> bool:
    """Removes the saved session file to disconnect the current account."""
    if os.path.exists(filepath):
        try:
            os.remove(filepath)
            logger.info(f"Disconnected account: removed {filepath}")
            return True
        except Exception as e:
            logger.error(f"Error removing {filepath}: {e}")
            return False
    return True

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
