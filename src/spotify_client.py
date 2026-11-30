import os
import json
import time
import base64
import hashlib
import secrets
import urllib.parse
import webbrowser
import requests
from typing import List, Dict, Any, Optional, Tuple
from src.oauth_server import SPOTIFY_REDIRECT_URI, wait_for_oauth_callback
from src.logger import get_logger

logger = get_logger()

SPOTIFY_AUTH_URL = "https://accounts.spotify.com/authorize"
SPOTIFY_TOKEN_URL = "https://accounts.spotify.com/api/token"
SPOTIFY_API_BASE = "https://api.spotify.com/v1"
SPOTIFY_SCOPES = (
    "playlist-read-private playlist-read-collaborative "
    "playlist-modify-public playlist-modify-private user-library-read"
)


def extract_spotify_playlist_id(url_or_id: str) -> str:
    """Extracts a Spotify playlist ID from a URL, URI, or bare ID."""
    val = url_or_id.strip()
    if val.lower() == "liked":
        return "liked"
    if "open.spotify.com/playlist/" in val:
        part = val.split("open.spotify.com/playlist/")[1]
        return part.split("?")[0].split("/")[0]
    if val.startswith("spotify:playlist:"):
        return val.split(":")[-1]
    return val


class SpotifyClient:
    def __init__(self, token_path: str, client_id: str = ""):
        self.token_path = token_path
        self.client_id = client_id.strip()
        self.token_data: Optional[Dict[str, Any]] = None
        self.user_profile: Optional[Dict[str, Any]] = None
        self._load_token()

    def _load_token(self) -> None:
        if os.path.exists(self.token_path):
            try:
                with open(self.token_path, "r", encoding="utf-8") as f:
                    self.token_data = json.load(f)
                if not self.client_id and self.token_data.get("client_id"):
                    self.client_id = self.token_data["client_id"]
            except Exception as e:
                logger.warning(f"Could not load Spotify token: {e}")
                self.token_data = None

    def _save_token(self, data: Dict[str, Any]) -> None:
        os.makedirs(os.path.dirname(os.path.abspath(self.token_path)), exist_ok=True)
        data["client_id"] = self.client_id
        data["expires_at"] = int(time.time()) + int(data.get("expires_in", 3600))
        self.token_data = data
        with open(self.token_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        logger.info("Saved Spotify OAuth token.")

    def is_authenticated(self) -> bool:
        return bool(self.token_data and self.token_data.get("access_token"))

    def disconnect(self) -> None:
        self.token_data = None
        self.user_profile = None
        if os.path.exists(self.token_path):
            os.remove(self.token_path)
        logger.info("Disconnected Spotify account.")

    def start_oauth_login(self, client_id: str) -> Tuple[bool, str]:
        """Runs Spotify OAuth 2.0 PKCE login via system browser popup."""
        self.client_id = client_id.strip()
        if not self.client_id:
            return False, "Spotify Client ID is required. Set it in API Settings first."

        verifier = secrets.token_urlsafe(64)
        digest = hashlib.sha256(verifier.encode("ascii")).digest()
        challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")

        params = {
            "client_id": self.client_id,
            "response_type": "code",
            "redirect_uri": SPOTIFY_REDIRECT_URI,
            "scope": SPOTIFY_SCOPES,
            "code_challenge_method": "S256",
            "code_challenge": challenge,
            "show_dialog": "true",
        }
        auth_url = f"{SPOTIFY_AUTH_URL}?{urllib.parse.urlencode(params)}"
        logger.info("Opening Spotify OAuth popup in default browser...")
        webbrowser.open(auth_url)

        code, err = wait_for_oauth_callback("/callback/spotify", timeout=180)
        if err or not code:
            msg = f"Spotify login failed: {err or 'No code received'}"
            logger.error(msg)
            return False, msg

        resp = requests.post(
            SPOTIFY_TOKEN_URL,
            data={
                "client_id": self.client_id,
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": SPOTIFY_REDIRECT_URI,
                "code_verifier": verifier,
            },
            timeout=15,
        )
        if resp.status_code != 200:
            msg = f"Spotify token exchange failed ({resp.status_code}): {resp.text}"
            logger.error(msg)
            return False, msg

        self._save_token(resp.json())
        profile = self.get_profile()
        name = profile.get("display_name") or profile.get("id") or "Spotify User"
        logger.info(f"Spotify authenticated as: {name}")
        return True, f"Connected to Spotify as {name}"

    def _ensure_token(self) -> str:
        if not self.token_data:
            raise RuntimeError("Not signed in to Spotify.")
        if int(time.time()) >= self.token_data.get("expires_at", 0) - 60:
            refresh_tok = self.token_data.get("refresh_token")
            if refresh_tok and self.client_id:
                logger.info("Refreshing Spotify access token...")
                resp = requests.post(
                    SPOTIFY_TOKEN_URL,
                    data={
                        "client_id": self.client_id,
                        "grant_type": "refresh_token",
                        "refresh_token": refresh_tok,
                    },
                    timeout=15,
                )
                if resp.status_code == 200:
                    new_data = resp.json()
                    if "refresh_token" not in new_data:
                        new_data["refresh_token"] = refresh_tok
                    self._save_token(new_data)
                else:
                    raise RuntimeError(f"Failed to refresh Spotify token: {resp.text}")
        return self.token_data["access_token"]

    def _request(self, method: str, path: str, **kwargs) -> Dict[str, Any]:
        token = self._ensure_token()
        headers = kwargs.pop("headers", {})
        headers["Authorization"] = f"Bearer {token}"
        url = path if path.startswith("http") else f"{SPOTIFY_API_BASE}{path}"
        resp = requests.request(method, url, headers=headers, timeout=20, **kwargs)
        if resp.status_code == 429:
            retry_after = int(resp.headers.get("Retry-After", "2"))
            logger.warning(f"Spotify rate limited; sleeping {retry_after}s...")
            time.sleep(retry_after)
            resp = requests.request(method, url, headers=headers, timeout=20, **kwargs)
        if resp.status_code not in (200, 201):
            raise RuntimeError(f"Spotify API error {resp.status_code}: {resp.text}")
        return resp.json() if resp.text else {}

    def get_profile(self) -> Dict[str, Any]:
        if not self.user_profile:
            self.user_profile = self._request("GET", "/me")
        return self.user_profile

    def get_user_playlists(self) -> List[Dict[str, Any]]:
        """Returns the signed-in user's Spotify playlists plus Liked Songs."""
        playlists = [{"id": "liked", "name": "❤️ Liked Songs", "tracks_total": None}]
        url = "/me/playlists?limit=50"
        while url:
            data = self._request("GET", url)
            for item in data.get("items", []):
                if item:
                    playlists.append({
                        "id": item["id"],
                        "name": item.get("name", "Untitled"),
                        "tracks_total": item.get("tracks", {}).get("total", 0),
                    })
            url = data.get("next")
        return playlists

    def fetch_playlist_tracks(self, playlist_url_or_id: str) -> List[Dict[str, Any]]:
        """Fetches all tracks from a Spotify playlist or Liked Songs."""
        pid = extract_spotify_playlist_id(playlist_url_or_id)
        tracks: List[Dict[str, Any]] = []
        url = "/me/tracks?limit=50" if pid == "liked" else f"/playlists/{pid}/tracks?limit=100"

        while url:
            data = self._request("GET", url)
            for item in data.get("items", []):
                track = item.get("track") if item else None
                if not track or not track.get("name"):
                    continue
                artists = [a["name"] for a in track.get("artists", []) if a.get("name")]
                tracks.append({
                    "name": track["name"],
                    "artists": artists,
                    "uri": track.get("uri"),
                    "id": track.get("id"),
                })
            url = data.get("next")
        logger.info(f"Fetched {len(tracks)} tracks from Spotify ({pid}).")
        return tracks

    def search_track(self, title: str, artists: List[str]) -> Optional[str]:
        """Searches Spotify for a track URI matching title and artist."""
        artist_str = artists[0] if artists else ""
        query = f"{title} {artist_str}".strip()
        try:
            data = self._request("GET", "/search", params={"q": query, "type": "track", "limit": 3})
            items = data.get("tracks", {}).get("items", [])
            if items:
                return items[0].get("uri")
        except Exception as e:
            logger.warning(f"Spotify search failed for '{query}': {e}")
        return None

    def create_playlist(self, name: str, public: bool = False, description: str = "") -> str:
        profile = self.get_profile()
        user_id = profile["id"]
        data = self._request(
            "POST",
            f"/users/{user_id}/playlists",
            json={
                "name": name,
                "public": public,
                "description": description or "Merged playlist created by Spotify <-> YouTube Music Merger",
            },
        )
        logger.info(f"Created Spotify playlist '{name}' (ID: {data['id']})")
        return data["id"]

    def add_tracks(self, playlist_id: str, uris: List[str], progress_callback=None) -> int:
        """Adds Spotify track URIs in batches of 100."""
        total = len(uris)
        added = 0
        for i in range(0, total, 100):
            batch = uris[i : i + 100]
            self._request("POST", f"/playlists/{playlist_id}/tracks", json={"uris": batch})
            added += len(batch)
            logger.info(f"Added {added}/{total} tracks to Spotify playlist {playlist_id}.")
            if progress_callback:
                progress_callback(added, total, f"Added {added}/{total} tracks to Spotify...")
            time.sleep(0.2)
        return added
