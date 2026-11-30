import os
import sys
import json
import time
import threading
import webbrowser
import gettext

# Ensure safe gettext translations across environments and PyInstaller frozen builds
_orig_translation = gettext.translation
def _safe_translation(domain, localedir=None, languages=None, class_=None, fallback=True, codeset=None):
    try:
        return _orig_translation(domain, localedir=localedir, languages=languages, class_=class_, fallback=True)
    except Exception:
        return gettext.NullTranslations()
gettext.translation = _safe_translation

import webview
from src.logger import setup_logger, get_recent_logs, clear_logs
from src.config import get_base_dir, get_resource_path, get_file_path
from src.spotify_client import SpotifyClient, extract_spotify_playlist_id
from src.youtube_client import YouTubeClient, extract_youtube_playlist_id
from src.matcher import compare_playlists
from src.ui import DASHBOARD_HTML

logger = setup_logger()


def _copy_to_windows_clipboard(text: str) -> None:
    """Copies text to the Windows clipboard silently without opening any console window."""
    try:
        import win32clipboard
        import win32con
        win32clipboard.OpenClipboard()
        try:
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32con.CF_UNICODETEXT, text)
        finally:
            win32clipboard.CloseClipboard()
    except ImportError:
        import subprocess
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        subprocess.run(["clip"], input=text.encode("utf-16le"), check=True, creationflags=creationflags)


class SyncAppApi:
    def __init__(self):
        self._window = None
        self.config_path = get_file_path("oauth_config.json")
        self.bundled_config_path = get_resource_path("oauth_config.json")
        self.spotify_token_path = get_file_path("spotify_token.json")
        self.youtube_token_path = get_file_path("youtube_token.json")

        self.config = self._load_oauth_config()
        self.spotify = SpotifyClient(self.spotify_token_path, self.config.get("spotify_client_id", ""))
        self.youtube = YouTubeClient(
            self.youtube_token_path,
            self.config.get("google_client_id", ""),
            self.config.get("google_client_secret", ""),
        )

        # In-memory comparison state (never pre-loaded from personal files)
        self._last_comparison = None
        self._spotify_tracks = []
        self._yt_tracks = []
        self._spotify_playlist_id = ""
        self._yt_playlist_id = ""

        logger.info(f"Initialized SyncAppApi. Base directory: {get_base_dir()}")

    def set_window(self, window):
        self._window = window

    def _load_oauth_config(self) -> dict:
        for path in (self.config_path, self.bundled_config_path):
            if path and os.path.exists(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        return json.load(f)
                except Exception as e:
                    logger.warning(f"Failed reading config {path}: {e}")
        return {
            "spotify_client_id": "",
            "google_client_id": "",
            "google_client_secret": "",
        }

    def get_oauth_config(self):
        return {
            "spotify_client_id": self.config.get("spotify_client_id", ""),
            "google_client_id": self.config.get("google_client_id", ""),
            "google_client_secret": self.config.get("google_client_secret", ""),
        }

    def save_oauth_config(self, spotify_client_id: str, google_client_id: str, google_client_secret: str):
        self.config = {
            "spotify_client_id": (spotify_client_id or "").strip(),
            "google_client_id": (google_client_id or "").strip(),
            "google_client_secret": (google_client_secret or "").strip(),
        }
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2)
        self.spotify.client_id = self.config["spotify_client_id"]
        self.youtube.client_id = self.config["google_client_id"]
        self.youtube.client_secret = self.config["google_client_secret"]
        logger.info("Saved OAuth API credentials to oauth_config.json.")
        return {"success": True, "message": "API credentials saved!"}

    def get_auth_state(self):
        """Returns current Spotify & YouTube auth status and user names."""
        sp_authed = self.spotify.is_authenticated()
        yt_authed = self.youtube.is_authenticated()
        sp_name = ""
        yt_name = ""

        if sp_authed:
            try:
                p = self.spotify.get_profile()
                sp_name = p.get("display_name") or p.get("id") or "Spotify User"
            except Exception as e:
                logger.warning(f"Spotify profile check failed: {e}")
                sp_authed = False

        if yt_authed:
            try:
                p = self.youtube.get_profile()
                yt_name = p.get("name") or "YouTube User"
            except Exception as e:
                logger.warning(f"YouTube profile check failed: {e}")
                yt_authed = False

        return {
            "spotify_authenticated": sp_authed,
            "spotify_name": sp_name,
            "youtube_authenticated": yt_authed,
            "youtube_name": yt_name,
            "has_spotify_client": bool(self.config.get("spotify_client_id")),
            "has_google_client": bool(self.config.get("google_client_id") and self.config.get("google_client_secret")),
        }

    def login_spotify(self):
        """Launches Spotify OAuth popup in background thread and notifies UI."""
        def _worker():
            ok, msg = self.spotify.start_oauth_login(self.config.get("spotify_client_id", ""))
            self._eval_js(f"window.onAuthComplete('spotify', {str(ok).lower()}, {json.dumps(msg)});")
        threading.Thread(target=_worker, daemon=True).start()
        return {"started": True}

    def disconnect_spotify(self):
        self.spotify.disconnect()
        return {"success": True}

    def login_youtube(self):
        """Launches Google OAuth popup in background thread and notifies UI."""
        def _worker():
            ok, msg = self.youtube.start_oauth_login(
                self.config.get("google_client_id", ""),
                self.config.get("google_client_secret", ""),
            )
            self._eval_js(f"window.onAuthComplete('youtube', {str(ok).lower()}, {json.dumps(msg)});")
        threading.Thread(target=_worker, daemon=True).start()
        return {"started": True}

    def disconnect_youtube(self):
        self.youtube.disconnect()
        return {"success": True}

    def get_user_playlists(self):
        """Fetches playlists from connected Spotify & YouTube accounts for dropdowns."""
        sp_lists = []
        yt_lists = []
        if self.spotify.is_authenticated():
            try:
                sp_lists = self.spotify.get_user_playlists()
            except Exception as e:
                logger.warning(f"Failed fetching Spotify playlists: {e}")
        if self.youtube.is_authenticated():
            try:
                yt_lists = self.youtube.get_user_playlists()
            except Exception as e:
                logger.warning(f"Failed fetching YouTube playlists: {e}")
        return {"spotify": sp_lists, "youtube": yt_lists}

    def start_compare(self, spotify_input: str, yt_input: str):
        """Fetches both playlists and compares them bidirectionally."""
        threading.Thread(target=self._run_compare, args=(spotify_input, yt_input), daemon=True).start()
        return {"started": True}

    def _run_compare(self, spotify_input: str, yt_input: str):
        try:
            if not self.spotify.is_authenticated():
                self._update_progress(0, "Please sign in to Spotify first.", error=True)
                return
            if not self.youtube.is_authenticated():
                self._update_progress(0, "Please sign in to YouTube first.", error=True)
                return

            sp_id = extract_spotify_playlist_id(spotify_input)
            yt_id = extract_youtube_playlist_id(yt_input)
            if not sp_id or not yt_id:
                self._update_progress(0, "Please enter or select both a Spotify playlist and a YouTube playlist.", error=True)
                return

            self._update_progress(15, "Fetching tracks from Spotify playlist...")
            sp_tracks = self.spotify.fetch_playlist_tracks(sp_id)

            self._update_progress(45, "Fetching tracks from YouTube playlist...")
            yt_tracks = self.youtube.fetch_playlist_tracks(yt_id)

            self._update_progress(75, "Comparing playlists and finding missing tracks...")
            comp = compare_playlists(sp_tracks, yt_tracks)

            self._spotify_tracks = sp_tracks
            self._yt_tracks = yt_tracks
            self._spotify_playlist_id = sp_id
            self._yt_playlist_id = yt_id
            self._last_comparison = comp

            summary = {
                "spotify_count": comp["spotify_count"],
                "yt_count": comp["yt_count"],
                "only_in_spotify_count": len(comp["only_in_spotify"]),
                "only_in_yt_count": len(comp["only_in_yt"]),
            }
            logger.info(
                f"Comparison complete: Spotify={summary['spotify_count']}, "
                f"YouTube={summary['yt_count']}, "
                f"OnlyInSpotify={summary['only_in_spotify_count']}, "
                f"OnlyInYouTube={summary['only_in_yt_count']}"
            )
            self._eval_js(f"window.onCompareComplete({json.dumps(summary)});")
            self._update_progress(100, "Comparison ready! Choose where to merge below.", completed=True, is_compare=True)
        except Exception as e:
            err = f"Comparison failed: {e}"
            logger.error(err, exc_info=True)
            self._update_progress(0, err, error=True)

    def start_merge(self, target_platform: str, merge_mode: str, new_name: str, privacy: str):
        """
        Merges the two compared playlists.
        target_platform: 'youtube' or 'spotify'
        merge_mode: 'new' (default) or 'existing'
        """
        threading.Thread(
            target=self._run_merge,
            args=(target_platform, merge_mode, new_name, privacy),
            daemon=True,
        ).start()
        return {"started": True}

    def _run_merge(self, target_platform: str, merge_mode: str, new_name: str, privacy: str):
        try:
            if not self._last_comparison:
                self._update_progress(0, "Please compare your two playlists first.", error=True)
                return

            if target_platform == "youtube":
                self._merge_into_youtube(merge_mode, new_name, privacy)
            elif target_platform == "spotify":
                self._merge_into_spotify(merge_mode, new_name, privacy)
            else:
                self._update_progress(0, f"Unknown target platform: {target_platform}", error=True)
        except Exception as e:
            err = f"Merge failed: {e}"
            logger.error(err, exc_info=True)
            self._update_progress(0, err, error=True)

    def _merge_into_youtube(self, merge_mode: str, new_name: str, privacy: str):
        missing_from_yt = self._last_comparison["only_in_spotify"]
        logger.info(f"Merging into YouTube ({merge_mode} mode). Resolving {len(missing_from_yt)} Spotify tracks...")

        resolved_ids = []
        total_resolve = len(missing_from_yt)
        for idx, st in enumerate(missing_from_yt, 1):
            self._update_progress(
                int((idx / max(total_resolve, 1)) * 45),
                f"Searching YouTube for missing track {idx}/{total_resolve}: {st['name']}",
            )
            vid = self.youtube.search_video_id(st["name"], st.get("artists", []))
            if vid:
                resolved_ids.append(vid)

        if merge_mode == "existing":
            target_id = self._yt_playlist_id
            to_add = resolved_ids
            if not to_add:
                url = f"https://music.youtube.com/playlist?list={target_id}"
                self._update_progress(100, "Your YouTube playlist already has all Spotify tracks!", completed=True, playlist_url=url)
                return
        else:
            existing_yt_ids = [t["videoId"] for t in self._yt_tracks if t.get("videoId")]
            to_add = existing_yt_ids + resolved_ids
            if not to_add:
                self._update_progress(0, "No tracks available to add.", error=True)
                return
            self._update_progress(50, f"Creating new YouTube playlist '{new_name}'...")
            target_id = self.youtube.create_playlist(new_name or "Merged Playlist (Spotify + YT)", privacy=privacy)

        def on_add_prog(curr, tot, msg):
            pct = 50 + int((curr / max(tot, 1)) * 50)
            self._update_progress(pct, msg)

        self.youtube.add_tracks(target_id, to_add, progress_callback=on_add_prog)
        url = f"https://music.youtube.com/playlist?list={target_id}"
        logger.info(f"Merge into YouTube complete: {url}")
        self._update_progress(100, f"Done! Added {len(to_add)} tracks to YouTube Music.", completed=True, playlist_url=url)

    def _merge_into_spotify(self, merge_mode: str, new_name: str, privacy: str):
        missing_from_sp = self._last_comparison["only_in_yt"]
        logger.info(f"Merging into Spotify ({merge_mode} mode). Resolving {len(missing_from_sp)} YouTube tracks...")

        resolved_uris = []
        total_resolve = len(missing_from_sp)
        for idx, yt in enumerate(missing_from_sp, 1):
            title = yt.get("title", "")
            artists = [a.get("name", "") for a in yt.get("artists", []) if a.get("name")]
            self._update_progress(
                int((idx / max(total_resolve, 1)) * 45),
                f"Searching Spotify for missing track {idx}/{total_resolve}: {title}",
            )
            uri = self.spotify.search_track(title, artists)
            if uri:
                resolved_uris.append(uri)

        if merge_mode == "existing":
            if self._spotify_playlist_id == "liked":
                self._update_progress(0, "Cannot add directly to Liked Songs; please choose 'Create a brand-new merged playlist'.", error=True)
                return
            target_id = self._spotify_playlist_id
            to_add = resolved_uris
            if not to_add:
                url = f"https://open.spotify.com/playlist/{target_id}"
                self._update_progress(100, "Your Spotify playlist already has all YouTube tracks!", completed=True, playlist_url=url)
                return
        else:
            existing_sp_uris = [t["uri"] for t in self._spotify_tracks if t.get("uri")]
            to_add = existing_sp_uris + resolved_uris
            if not to_add:
                self._update_progress(0, "No tracks available to add.", error=True)
                return
            self._update_progress(50, f"Creating new Spotify playlist '{new_name}'...")
            is_public = (privacy.upper() == "PUBLIC")
            target_id = self.spotify.create_playlist(new_name or "Merged Playlist (Spotify + YT)", public=is_public)

        def on_add_prog(curr, tot, msg):
            pct = 50 + int((curr / max(tot, 1)) * 50)
            self._update_progress(pct, msg)

        self.spotify.add_tracks(target_id, to_add, progress_callback=on_add_prog)
        url = f"https://open.spotify.com/playlist/{target_id}"
        logger.info(f"Merge into Spotify complete: {url}")
        self._update_progress(100, f"Done! Added {len(to_add)} tracks to Spotify.", completed=True, playlist_url=url)

    def open_external_url(self, url: str):
        logger.info(f"Opening URL: {url}")
        webbrowser.open(url)
        return {"status": "opened"}

    def get_logs(self):
        return get_recent_logs()

    def copy_logs_to_clipboard(self):
        try:
            logs = get_recent_logs()
            text = "\n".join([l["formatted"] for l in logs])
            _copy_to_windows_clipboard(text)
            logger.info(f"Copied {len(logs)} log entries to clipboard.")
            return {"success": True, "count": len(logs)}
        except Exception as e:
            logger.error(f"Failed to copy logs: {e}")
            return {"success": False, "error": str(e)}

    def clear_logs(self):
        clear_logs()
        logger.info("Cleared log buffer.")
        return {"status": "cleared"}

    def _eval_js(self, js: str):
        try:
            if self._window:
                self._window.evaluate_js(js)
        except Exception as e:
            logger.debug(f"evaluate_js notice: {e}")

    def _update_progress(self, pct: int, status_text: str, completed: bool = False, error: bool = False, playlist_url: str = "", is_compare: bool = False):
        self._eval_js(
            f"window.updateProgress({pct}, {json.dumps(status_text)}, "
            f"{str(completed).lower()}, {str(error).lower()}, "
            f"{json.dumps(playlist_url)}, {str(is_compare).lower()});"
        )


def main():
    logger.info("=== Launching Spotify <-> YouTube Music Merger ===")
    api = SyncAppApi()
    window = webview.create_window(
        title="Spotify <-> YouTube Music Merger",
        html=DASHBOARD_HTML,
        js_api=api,
        width=820,
        height=820,
        min_size=(700, 640),
        resizable=True,
        text_select=True,
    )
    api.set_window(window)
    webview.start(debug=False)


if __name__ == "__main__":
    main()
