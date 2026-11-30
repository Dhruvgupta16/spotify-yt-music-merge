import os
import json
import time
import re
import urllib.parse
from typing import List, Dict, Any, Optional
import requests
from src.logger import get_logger

logger = get_logger()

SPOTIFY_API_BASE = "https://api.spotify.com/v1"
DEFAULT_USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"


def extract_spotify_playlist_id(url_or_id: str) -> str:
    """Extracts a Spotify playlist ID from a URL, URI, or bare ID."""
    val = (url_or_id or "").strip()
    if val.lower() == "liked":
        return "liked"
    if "open.spotify.com/playlist/" in val:
        part = val.split("open.spotify.com/playlist/")[1]
        return part.split("?")[0].split("/")[0]
    if val.startswith("spotify:playlist:"):
        return val.split(":")[-1]
    return val


def scrape_spotify_playlist_public(playlist_id: str) -> List[Dict[str, Any]]:
    """Scrapes tracks from a public Spotify playlist without requiring credentials."""
    url = f"https://open.spotify.com/embed/playlist/{playlist_id}"
    headers = {"User-Agent": DEFAULT_USER_AGENT}
    try:
        res = requests.get(url, headers=headers, timeout=15)
        if res.status_code == 200:
            match = re.search(r'<script id="__NEXT_DATA__" type="application/json">([^<]+)</script>', res.text)
            if match:
                data = json.loads(match.group(1))
                entity = data.get("props", {}).get("pageProps", {}).get("state", {}).get("data", {}).get("entity", {})
                track_list = entity.get("trackList", [])
                tracks = []
                for item in track_list:
                    title = item.get("title") or item.get("name")
                    artist = item.get("subtitle") or ""
                    if title:
                        tracks.append({
                            "name": title,
                            "artists": [artist] if artist else [],
                            "uri": item.get("uri"),
                            "id": item.get("uri", "").split(":")[-1] if item.get("uri") else None,
                            "duration_ms": item.get("duration", 0)
                        })
                logger.info(f"Scraped {len(tracks)} tracks from public Spotify playlist embed ({playlist_id}).")
                return tracks
    except Exception as e:
        logger.warning(f"Public Spotify embed scrape failed: {e}")
    return []


class SpotifyClient:
    def __init__(self, session_path: str):
        self.session_path = session_path
        self.session_data: Optional[Dict[str, Any]] = None
        self._load_session()

    def _load_session(self) -> None:
        if os.path.exists(self.session_path):
            try:
                with open(self.session_path, "r", encoding="utf-8") as f:
                    self.session_data = json.load(f)
            except Exception as e:
                logger.warning(f"Could not load Spotify session: {e}")
                self.session_data = None

    def save_session(self, access_token: str, display_name: str, cookies: dict = None) -> None:
        os.makedirs(os.path.dirname(os.path.abspath(self.session_path)), exist_ok=True)
        self.session_data = {
            "access_token": access_token,
            "display_name": display_name,
            "cookies": cookies or {},
            "saved_at": time.time(),
        }
        with open(self.session_path, "w", encoding="utf-8") as f:
            json.dump(self.session_data, f, indent=2)
        logger.info(f"Saved Spotify session for user: {display_name}")

    def is_authenticated(self) -> bool:
        return bool(self.session_data and self.session_data.get("access_token"))

    def disconnect(self) -> None:
        self.session_data = None
        if os.path.exists(self.session_path):
            try:
                os.remove(self.session_path)
                logger.info(f"Removed {self.session_path} - Spotify disconnected.")
            except Exception as e:
                logger.warning(f"Error removing {self.session_path}: {e}")

    def get_token(self) -> str:
        if not self.session_data or not self.session_data.get("access_token"):
            raise RuntimeError("Not signed in to Spotify.")
        return self.session_data["access_token"]

    def _request(self, method: str, path: str, **kwargs) -> Dict[str, Any]:
        token = self.get_token()
        headers = kwargs.pop("headers", {})
        headers["Authorization"] = f"Bearer {token}"
        headers["User-Agent"] = DEFAULT_USER_AGENT
        url = path if path.startswith("http") else f"{SPOTIFY_API_BASE}{path}"
        resp = requests.request(method, url, headers=headers, timeout=20, **kwargs)
        if resp.status_code == 429:
            retry_after = int(resp.headers.get("Retry-After", "2"))
            time.sleep(retry_after)
            resp = requests.request(method, url, headers=headers, timeout=20, **kwargs)
        if resp.status_code not in (200, 201):
            raise RuntimeError(f"Spotify API error {resp.status_code}: {resp.text}")
        return resp.json() if resp.text else {}

    def get_profile(self) -> Dict[str, Any]:
        if not self.is_authenticated():
            return {"display_name": "Not Connected"}
        try:
            return self._request("GET", "/me")
        except Exception as e:
            logger.debug(f"Could not get Spotify profile via API: {e}")
            name = (self.session_data or {}).get("display_name", "Spotify User")
            return {"display_name": name, "id": name}

    def get_user_playlists(self) -> List[Dict[str, Any]]:
        """Lists user playlists from Spotify account."""
        if not self.is_authenticated():
            return []
        playlists = [{"id": "liked", "name": "❤️ Liked Songs", "tracks_total": None}]
        url = "/me/playlists?limit=50"
        try:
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
        except Exception as e:
            logger.warning(f"Error fetching user Spotify playlists: {e}")
            return playlists

    def fetch_playlist_tracks(self, playlist_url_or_id: str) -> List[Dict[str, Any]]:
        """Fetches tracks from a Spotify playlist or Liked Songs."""
        pid = extract_spotify_playlist_id(playlist_url_or_id)
        if not pid:
            return []

        # If authenticated, try official API
        if self.is_authenticated():
            try:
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
                            "duration_ms": track.get("duration_ms", 0)
                        })
                    url = data.get("next")
                logger.info(f"Fetched {len(tracks)} tracks from Spotify API ({pid}).")
                if tracks:
                    return tracks
            except Exception as e:
                logger.warning(f"Spotify API fetch failed for {pid}, falling back to scraper: {e}")

        # Public scrape fallback
        scraped = scrape_spotify_playlist_public(pid)
        if scraped:
            return scraped

        raise RuntimeError(f"Could not load Spotify playlist {pid}. If it is private, please sign in to Spotify.")

    def search_track(self, title: str, artists: List[str]) -> Optional[str]:
        """Searches Spotify for a track URI matching title and artist."""
        if not self.is_authenticated():
            return None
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
        if not self.is_authenticated():
            raise RuntimeError("Please sign in to Spotify before creating playlists.")
        profile = self.get_profile()
        user_id = profile.get("id") or "me"
        url = f"/users/{user_id}/playlists" if user_id != "me" else "/me/playlists"
        data = self._request(
            "POST",
            url,
            json={
                "name": name,
                "public": public,
                "description": description or "Merged playlist created by Spotify <-> YouTube Music Merger",
            },
        )
        logger.info(f"Created Spotify playlist '{name}' (ID: {data['id']})")
        return data["id"]

    def add_tracks(self, playlist_id: str, uris: List[str], progress_callback=None) -> int:
        if not self.is_authenticated():
            raise RuntimeError("Please sign in to Spotify before adding tracks.")
        pid = extract_spotify_playlist_id(playlist_id)
        total = len(uris)
        added = 0
        batch_size = 100
        for i in range(0, total, batch_size):
            batch = uris[i:i + batch_size]
            self._request("POST", f"/playlists/{pid}/tracks", json={"uris": batch})
            added += len(batch)
            logger.info(f"Added {added}/{total} tracks to Spotify playlist {pid}.")
            if progress_callback:
                progress_callback(added, total, f"Added {added}/{total} tracks to Spotify...")
            time.sleep(0.2)
        return added
