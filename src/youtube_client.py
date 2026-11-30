import os
import json
import time
import urllib.parse
import webbrowser
import requests
from typing import List, Dict, Any, Optional, Tuple
from ytmusicapi import YTMusic
from src.oauth_server import GOOGLE_REDIRECT_URI, wait_for_oauth_callback
from src.logger import get_logger

logger = get_logger()

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
YOUTUBE_API_BASE = "https://www.googleapis.com/youtube/v3"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"
YOUTUBE_SCOPES = "https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/userinfo.profile"


def extract_youtube_playlist_id(url_or_id: str) -> str:
    """Extracts a YouTube / YouTube Music playlist ID from a URL or bare ID."""
    val = url_or_id.strip()
    if "list=" in val:
        return val.split("list=")[1].split("&")[0]
    return val


class YouTubeClient:
    def __init__(self, token_path: str, client_id: str = "", client_secret: str = ""):
        self.token_path = token_path
        self.client_id = client_id.strip()
        self.client_secret = client_secret.strip()
        self.token_data: Optional[Dict[str, Any]] = None
        self.user_profile: Optional[Dict[str, Any]] = None
        self._ytm_search_client: Optional[YTMusic] = None
        self._load_token()

    def _load_token(self) -> None:
        if os.path.exists(self.token_path):
            try:
                with open(self.token_path, "r", encoding="utf-8") as f:
                    self.token_data = json.load(f)
                if not self.client_id and self.token_data.get("client_id"):
                    self.client_id = self.token_data["client_id"]
                if not self.client_secret and self.token_data.get("client_secret"):
                    self.client_secret = self.token_data["client_secret"]
            except Exception as e:
                logger.warning(f"Could not load YouTube token: {e}")
                self.token_data = None

    def _save_token(self, data: Dict[str, Any]) -> None:
        os.makedirs(os.path.dirname(os.path.abspath(self.token_path)), exist_ok=True)
        data["client_id"] = self.client_id
        data["client_secret"] = self.client_secret
        data["expires_at"] = int(time.time()) + int(data.get("expires_in", 3600))
        self.token_data = data
        with open(self.token_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        logger.info("Saved Google / YouTube OAuth token.")

    def is_authenticated(self) -> bool:
        return bool(self.token_data and self.token_data.get("access_token"))

    def disconnect(self) -> None:
        self.token_data = None
        self.user_profile = None
        if os.path.exists(self.token_path):
            os.remove(self.token_path)
        logger.info("Disconnected YouTube / Google account.")

    def start_oauth_login(self, client_id: str, client_secret: str) -> Tuple[bool, str]:
        """Runs Google OAuth 2.0 login via system browser popup (account picker)."""
        self.client_id = client_id.strip()
        self.client_secret = client_secret.strip()
        if not self.client_id or not self.client_secret:
            return False, "Google Client ID and Client Secret are required. Set them in API Settings first."

        params = {
            "client_id": self.client_id,
            "redirect_uri": GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": YOUTUBE_SCOPES,
            "access_type": "offline",
            "prompt": "select_account consent",
        }
        auth_url = f"{GOOGLE_AUTH_URL}?{urllib.parse.urlencode(params)}"
        logger.info("Opening Google OAuth popup in default browser...")
        webbrowser.open(auth_url)

        code, err = wait_for_oauth_callback("/callback/google", timeout=180)
        if err or not code:
            msg = f"Google login failed: {err or 'No code received'}"
            logger.error(msg)
            return False, msg

        resp = requests.post(
            GOOGLE_TOKEN_URL,
            data={
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "code": code,
                "redirect_uri": GOOGLE_REDIRECT_URI,
                "grant_type": "authorization_code",
            },
            timeout=15,
        )
        if resp.status_code != 200:
            msg = f"Google token exchange failed ({resp.status_code}): {resp.text}"
            logger.error(msg)
            return False, msg

        self._save_token(resp.json())
        profile = self.get_profile()
        name = profile.get("name") or "YouTube User"
        logger.info(f"YouTube authenticated as: {name}")
        return True, f"Connected to YouTube as {name}"

    def _ensure_token(self) -> str:
        if not self.token_data:
            raise RuntimeError("Not signed in to YouTube.")
        if int(time.time()) >= self.token_data.get("expires_at", 0) - 60:
            refresh_tok = self.token_data.get("refresh_token")
            if refresh_tok and self.client_id and self.client_secret:
                logger.info("Refreshing Google access token...")
                resp = requests.post(
                    GOOGLE_TOKEN_URL,
                    data={
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                        "refresh_token": refresh_tok,
                        "grant_type": "refresh_token",
                    },
                    timeout=15,
                )
                if resp.status_code == 200:
                    new_data = resp.json()
                    if "refresh_token" not in new_data:
                        new_data["refresh_token"] = refresh_tok
                    self._save_token(new_data)
                else:
                    raise RuntimeError(f"Failed to refresh Google token: {resp.text}")
        return self.token_data["access_token"]

    def _request(self, method: str, url: str, **kwargs) -> Dict[str, Any]:
        token = self._ensure_token()
        headers = kwargs.pop("headers", {})
        headers["Authorization"] = f"Bearer {token}"
        resp = requests.request(method, url, headers=headers, timeout=20, **kwargs)
        if resp.status_code not in (200, 201):
            raise RuntimeError(f"YouTube API error {resp.status_code}: {resp.text}")
        return resp.json() if resp.text else {}

    def get_profile(self) -> Dict[str, Any]:
        if not self.user_profile:
            self.user_profile = self._request("GET", GOOGLE_USERINFO_URL)
        return self.user_profile

    def get_user_playlists(self) -> List[Dict[str, Any]]:
        """Lists playlists owned by the signed-in YouTube user."""
        playlists: List[Dict[str, Any]] = []
        page_token = None
        while True:
            params = {"part": "snippet,contentDetails", "mine": "true", "maxResults": 50}
            if page_token:
                params["pageToken"] = page_token
            data = self._request("GET", f"{YOUTUBE_API_BASE}/playlists", params=params)
            for item in data.get("items", []):
                playlists.append({
                    "id": item["id"],
                    "name": item.get("snippet", {}).get("title", "Untitled"),
                    "tracks_total": item.get("contentDetails", {}).get("itemCount", 0),
                })
            page_token = data.get("nextPageToken")
            if not page_token:
                break
        return playlists

    def fetch_playlist_tracks(self, playlist_url_or_id: str) -> List[Dict[str, Any]]:
        """Fetches tracks from a YouTube / YouTube Music playlist."""
        pid = extract_youtube_playlist_id(playlist_url_or_id)
        tracks: List[Dict[str, Any]] = []
        page_token = None

        while True:
            params = {"part": "snippet", "playlistId": pid, "maxResults": 50}
            if page_token:
                params["pageToken"] = page_token
            data = self._request("GET", f"{YOUTUBE_API_BASE}/playlistItems", params=params)
            for item in data.get("items", []):
                snip = item.get("snippet", {})
                title = snip.get("title", "")
                if not title or title in ("Deleted video", "Private video"):
                    continue
                vid = snip.get("resourceId", {}).get("videoId")
                channel = snip.get("videoOwnerChannelTitle", "")
                if channel.endswith(" - Topic"):
                    channel = channel[:-8]
                tracks.append({
                    "title": title,
                    "artists": [{"name": channel}] if channel else [],
                    "videoId": vid,
                })
            page_token = data.get("nextPageToken")
            if not page_token:
                break

        logger.info(f"Fetched {len(tracks)} tracks from YouTube playlist {pid}.")
        return tracks

    def search_video_id(self, title: str, artists: List[str]) -> Optional[str]:
        """Searches YouTube Music via ytmusicapi (zero YouTube Data API quota cost)."""
        if self._ytm_search_client is None:
            self._ytm_search_client = YTMusic()
        artist_str = artists[0] if artists else ""
        query = f"{title} {artist_str}".strip()
        try:
            results = self._ytm_search_client.search(query, filter="songs", limit=2)
            if not results:
                results = self._ytm_search_client.search(query, filter="videos", limit=2)
            if results:
                return results[0].get("videoId")
        except Exception as e:
            logger.warning(f"YouTube search failed for '{query}': {e}")
        return None

    def create_playlist(self, name: str, privacy: str = "unlisted", description: str = "") -> str:
        data = self._request(
            "POST",
            f"{YOUTUBE_API_BASE}/playlists",
            params={"part": "snippet,status"},
            json={
                "snippet": {
                    "title": name,
                    "description": description or "Merged playlist created by Spotify <-> YouTube Music Merger",
                },
                "status": {"privacyStatus": privacy.lower()},
            },
        )
        logger.info(f"Created YouTube playlist '{name}' (ID: {data['id']})")
        return data["id"]

    def add_tracks(self, playlist_id: str, video_ids: List[str], progress_callback=None) -> int:
        """Inserts video IDs into a YouTube playlist."""
        total = len(video_ids)
        added = 0
        for idx, vid in enumerate(video_ids, 1):
            self._request(
                "POST",
                f"{YOUTUBE_API_BASE}/playlistItems",
                params={"part": "snippet"},
                json={
                    "snippet": {
                        "playlistId": playlist_id,
                        "resourceId": {"kind": "youtube#video", "videoId": vid},
                    }
                },
            )
            added += 1
            if idx % 10 == 0 or idx == total:
                logger.info(f"Added {added}/{total} tracks to YouTube playlist {playlist_id}.")
            if progress_callback:
                progress_callback(added, total, f"Added {added}/{total} tracks to YouTube...")
            time.sleep(0.15)
        return added
