import os
import json
import time
from typing import List, Dict, Any, Optional
from ytmusicapi import YTMusic
from ytmusicapi.navigation import nav, TWO_COLUMN_RENDERER, SECTION, CONTENT
from ytmusicapi.parsers.playlists import parse_playlist_items
from src.logger import get_logger
from src.config import get_file_path

logger = get_logger()


def extract_youtube_playlist_id(url_or_id: str) -> str:
    """Extracts a YouTube / YouTube Music playlist ID from a URL or bare ID."""
    val = (url_or_id or "").strip()
    if "list=" in val:
        val = val.split("list=")[1].split("&")[0]
    return val


class YouTubeClient:
    def __init__(self, auth_file: Optional[str] = None):
        self.auth_file = auth_file or get_file_path("browser.json")
        self.user_profile: Optional[Dict[str, Any]] = None
        self._yt_client: Optional[YTMusic] = None

    def _get_yt(self) -> YTMusic:
        if self._yt_client is None:
            if os.path.exists(self.auth_file):
                try:
                    with open(self.auth_file, "r", encoding="utf-8") as f:
                        auth_data = json.load(f)
                    self._yt_client = YTMusic(auth=auth_data)
                except Exception as e:
                    logger.warning(f"Failed to initialize YTMusic with {self.auth_file}: {e}")
                    self._yt_client = YTMusic()
            else:
                self._yt_client = YTMusic()
        return self._yt_client

    def get_profile(self) -> Dict[str, Any]:
        """Gets profile info, verifying that the user is truly signed in."""
        if not os.path.exists(self.auth_file):
            return {"accountName": "Not Connected"}
        if not self.user_profile:
            try:
                yt = self._get_yt()
                info = yt.get_account_info()
                if info and info.get("accountName"):
                    name = info["accountName"]
                    handle = info.get("channelHandle", "")
                    self.user_profile = {
                        "accountName": name,
                        "channelHandle": handle,
                        "displayName": f"{name} ({handle})" if handle else name
                    }
                else:
                    self.user_profile = {"accountName": "Not Connected"}
            except Exception:
                # Try account menu directly
                try:
                    yt = self._get_yt()
                    res = yt._send_request("account/account_menu", {})
                    header = res.get("actions", [{}])[0].get("openPopupAction", {}).get("popup", {}).get("multiPageMenuRenderer", {}).get("header", {}).get("activeAccountHeaderRenderer", {})
                    if header:
                        name_runs = header.get("accountName", {}).get("runs", [])
                        name = name_runs[0].get("text", "") if name_runs else ""
                        handle_runs = header.get("channelHandle", {}).get("runs", [])
                        handle = handle_runs[0].get("text", "") if handle_runs else ""
                        if name:
                            self.user_profile = {
                                "accountName": name,
                                "channelHandle": handle,
                                "displayName": f"{name} ({handle})" if handle else name
                            }
                        else:
                            self.user_profile = {"accountName": "Not Connected"}
                    else:
                        self.user_profile = {"accountName": "Not Connected"}
                except Exception:
                    self.user_profile = {"accountName": "Not Connected"}
        return self.user_profile

    def is_authenticated(self) -> bool:
        """Returns True ONLY if user is verified to be signed in to an active account."""
        profile = self.get_profile()
        return profile.get("accountName") not in ("", "Not Connected")

    def disconnect(self) -> None:
        self.user_profile = None
        self._yt_client = None
        if os.path.exists(self.auth_file):
            try:
                os.remove(self.auth_file)
                logger.info(f"Removed {self.auth_file} - YouTube disconnected.")
            except Exception as e:
                logger.warning(f"Error removing {self.auth_file}: {e}")

    def get_user_playlists(self) -> List[Dict[str, Any]]:
        """Lists user playlists from library safely."""
        if not self.is_authenticated():
            return []
        try:
            yt = self._get_yt()
            raw_pls = yt.get_library_playlists(limit=50)
            playlists = []
            if raw_pls and isinstance(raw_pls, list):
                for item in raw_pls:
                    if item and isinstance(item, dict):
                        playlists.append({
                            "id": item.get("playlistId"),
                            "name": item.get("title", "Untitled"),
                            "tracks_total": item.get("count", 0)
                        })
            return playlists
        except Exception as e:
            logger.debug(f"Library playlist listing note: {e}")
            return []

    def fetch_playlist_tracks(self, playlist_url_or_id: str) -> List[Dict[str, Any]]:
        """
        Fetches ALL tracks from a YouTube Music playlist.
        Handles YouTube's new pagination tokens across multiple pages so 1,000+ track playlists load in full.
        """
        pid = extract_youtube_playlist_id(playlist_url_or_id)
        if not pid:
            return []

        yt = self._get_yt()
        browse_id = "VL" + pid if not pid.startswith("VL") else pid

        try:
            logger.info(f"Fetching YouTube playlist: {browse_id}")
            resp = yt._send_request("browse", {"browseId": browse_id})

            section_list = nav(resp, [*TWO_COLUMN_RENDERER, "secondaryContents", *SECTION])
            content_data = nav(section_list, [*CONTENT, "musicPlaylistShelfRenderer"])
            raw_contents = content_data.get("contents", [])

            parsed_items = []
            continuation_token = None

            for item in raw_contents:
                if "musicResponsiveListItemRenderer" in item:
                    parsed_items.extend(parse_playlist_items([item]))
                elif "continuationItemRenderer" in item:
                    try:
                        continuation_token = (
                            item["continuationItemRenderer"]["continuationEndpoint"]["continuationCommand"]["token"]
                        )
                    except Exception:
                        pass

            # Follow all continuation tokens to get 100% of songs
            page_count = 1
            while continuation_token:
                page_count += 1
                try:
                    next_resp = yt._send_request("browse", {"continuation": continuation_token})
                except Exception as e:
                    logger.warning(f"Error fetching continuation page {page_count}: {e}")
                    break

                continuation_token = None
                actions = next_resp.get("onResponseReceivedActions", [])
                for action in actions:
                    continuation_items = action.get("appendContinuationItemsAction", {}).get("continuationItems", [])
                    for it in continuation_items:
                        if "musicResponsiveListItemRenderer" in it:
                            parsed_items.extend(parse_playlist_items([it]))
                        elif "continuationItemRenderer" in it:
                            try:
                                continuation_token = (
                                    it["continuationItemRenderer"]["continuationEndpoint"]["continuationCommand"]["token"]
                                )
                            except Exception:
                                pass

                logger.info(f"Loaded page {page_count} of YouTube playlist. Total tracks so far: {len(parsed_items)}")
                time.sleep(0.05)

            tracks = []
            for t in parsed_items:
                title = t.get("title")
                if not title:
                    continue
                artists = t.get("artists", [])
                artist_names = [a.get("name") for a in artists if a.get("name")]
                tracks.append({
                    "title": title,
                    "artists": [{"name": a} for a in artist_names],
                    "videoId": t.get("videoId"),
                    "duration_seconds": t.get("duration_seconds", 0)
                })

            logger.info(f"Successfully loaded all {len(tracks)} tracks from YouTube playlist ({pid}) across {page_count} pages.")
            return tracks

        except Exception as e:
            logger.error(f"Failed fetching full YouTube playlist {pid}: {e}")
            # Fallback to standard yt.get_playlist in case of unexpected structure
            try:
                pl = yt.get_playlist(browse_id, limit=None)
                raw_tracks = pl.get("tracks", [])
                tracks = []
                for t in raw_tracks:
                    title = t.get("title")
                    if not title:
                        continue
                    artists = t.get("artists", [])
                    artist_names = [a.get("name") for a in artists if a.get("name")]
                    tracks.append({
                        "title": title,
                        "artists": [{"name": a} for a in artist_names],
                        "videoId": t.get("videoId"),
                        "duration_seconds": t.get("duration_seconds", 0)
                    })
                return tracks
            except Exception:
                raise RuntimeError(f"Could not load YouTube playlist '{pid}'. Please check that the link is correct and set to Public or Unlisted.")

    def search_video_id(self, title: str, artists: List[str]) -> Optional[str]:
        """Searches YouTube Music for matching song video ID with safe error handling."""
        yt = self._get_yt()
        artist_str = artists[0] if artists else ""
        query = f"{title} {artist_str}".strip()
        try:
            results = yt.search(query, filter="songs", limit=3)
            if results:
                for r in results:
                    if r.get("videoId"):
                        return r["videoId"]

            # Fallback search without filter, safely catching parsing discrepancies
            try:
                results = yt.search(query, limit=3)
                if results:
                    for r in results:
                        if r.get("videoId"):
                            return r["videoId"]
            except Exception:
                pass
        except Exception as e:
            err_short = str(e)[:120].replace('\n', ' ')
            logger.warning(f"YouTube search error for '{title}': {err_short}")
        return None

    def create_playlist(self, name: str, description: str = "") -> str:
        """Creates a new playlist on YouTube Music."""
        if not self.is_authenticated():
            raise RuntimeError("Please sign in to YouTube Music before creating playlists.")
        yt = self._get_yt()
        desc = description or "Merged playlist created by Spotify <-> YouTube Music Merger"
        res = yt.create_playlist(title=name, description=desc, privacy_status="PRIVATE")
        if isinstance(res, str):
            logger.info(f"Created YouTube Music playlist '{name}' (ID: {res})")
            return res
        elif isinstance(res, dict) and "playlistId" in res:
            logger.info(f"Created YouTube Music playlist '{name}' (ID: {res['playlistId']})")
            return res["playlistId"]
        raise RuntimeError(f"Unexpected response creating playlist: {res}")

    def add_tracks(self, playlist_id: str, video_ids: List[str], progress_callback=None) -> int:
        """Adds video IDs to a YouTube Music playlist in batches (append only)."""
        if not self.is_authenticated():
            raise RuntimeError("Please sign in to YouTube Music before adding tracks.")
        yt = self._get_yt()
        pid = extract_youtube_playlist_id(playlist_id)
        total = len(video_ids)
        added = 0
        batch_size = 50

        for i in range(0, total, batch_size):
            batch = video_ids[i:i + batch_size]
            try:
                yt.add_playlist_items(pid, batch, duplicates=False)
                added += len(batch)
            except Exception as e:
                logger.warning(f"Error adding batch to YouTube playlist: {e}")
                for vid in batch:
                    try:
                        yt.add_playlist_items(pid, [vid], duplicates=False)
                        added += 1
                    except Exception:
                        pass
                    if progress_callback:
                        progress_callback(added, total, f"Added {added}/{total} tracks to YouTube Music...")

            logger.info(f"Added {added}/{total} tracks to YouTube playlist {pid}.")
            if progress_callback:
                progress_callback(added, total, f"Added {added}/{total} tracks to YouTube Music...")
            time.sleep(0.3)

        return added
