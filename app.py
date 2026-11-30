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
from ytmusicapi import YTMusic

from src.logger import setup_logger, get_logger, get_recent_logs, clear_logs
from src.config import get_base_dir, get_resource_path, get_file_path
from src.auth import (
    load_headers,
    save_headers,
    validate_headers,
    check_auth_status,
    auto_detect_browser_session
)
from src.extractor import fetch_youtube_playlist, load_spotify_csv
from src.matcher import deduplicate_tracks, resolve_tracks_to_video_ids
from src.syncer import create_and_populate_playlist
from src.ui import DASHBOARD_HTML

logger = setup_logger()

class SyncAppApi:
    def __init__(self, window):
        self.window = window
        self.authenticated = False
        self.account_name = ""
        self.browser_json_path = get_file_path("browser.json")
        self.tracks_json_path = get_resource_path("final_playlist_tracks.json")
        
        logger.info(f"Initialized SyncAppApi. Base directory: {get_base_dir()}")
        logger.info(f"Using tracks path: {self.tracks_json_path}")
        logger.info(f"Using browser.json path: {self.browser_json_path}")
        
        # Run auth check asynchronously so the window launches instantly without UI delay
        threading.Thread(target=self.check_existing_auth, daemon=True).start()

    def check_existing_auth(self):
        """Checks if browser.json already exists or auto-detects from installed browsers."""
        # 1. Check existing browser.json
        if os.path.exists(self.browser_json_path):
            logger.info("Found existing browser.json. Verifying credentials...")
            is_valid, acct_info, msg = check_auth_status(self.browser_json_path)
            if is_valid:
                self.authenticated = True
                self.account_name = "YouTube Music User"
                logger.info(f"Authentication verified: {msg}")
                self._notify_auth_state(True)
                return
            else:
                logger.warning(f"Existing browser.json was invalid: {msg}")

        # 2. Automatically detect session from Chrome, Brave, Edge, etc.
        logger.info("Checking local browser sessions for 1-click authentication...")
        ok, headers, msg = auto_detect_browser_session()
        if ok and headers:
            save_headers(headers, self.browser_json_path)
            self.authenticated = True
            self.account_name = "YouTube Music User"
            logger.info(f"1-Click authentication succeeded: {msg}")
            self._notify_auth_state(True)
            return

        self.authenticated = False
        self.account_name = ""
        self._notify_auth_state(False)

    def _notify_auth_state(self, authed: bool):
        try:
            self.window.evaluate_js(f"window.updateAuthUI({str(authed).lower()});")
        except Exception:
            pass

    def one_click_login(self):
        """Called when user clicks '1-Click Connect' in the UI."""
        logger.info("Triggering 1-Click Sign In from UI...")
        ok, headers, msg = auto_detect_browser_session()
        if ok and headers:
            save_headers(headers, self.browser_json_path)
            self.authenticated = True
            self.account_name = "YouTube Music User"
            logger.info(f"1-Click Sign In succeeded: {msg}")
            return {"success": True, "message": msg}
        
        # If no active session found, offer to open YouTube Music in their browser
        logger.warning(f"1-Click Sign In failed: {msg}")
        webbrowser.open("https://music.youtube.com")
        return {
            "success": False,
            "message": "Opened music.youtube.com in your browser. Please ensure you are signed in, then click '1-Click Connect' again!"
        }

    def get_stats(self):
        """Returns statistics and authentication status to the UI."""
        summary = {}
        total = 0

        if os.path.exists(self.tracks_json_path):
            try:
                with open(self.tracks_json_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                summary = data.get("summary", {})
                total = len(data.get("final_ordered_tracks", []))
            except Exception as e:
                logger.error(f"Error reading tracks file: {e}")

        return {
            "authenticated": self.authenticated,
            "account_name": self.account_name,
            "summary": summary,
            "total": total
        }

    def select_spotify_csv(self):
        """Opens a native Windows file dialog to let the user select any Spotify CSV."""
        try:
            file_types = ('CSV Files (*.csv)', 'All files (*.*)')
            res = self.window.create_file_dialog(webview.OPEN_DIALOG, allow_multiple=False, file_types=file_types)
            if res and len(res) > 0:
                selected_path = res[0]
                return {
                    "path": selected_path,
                    "filename": os.path.basename(selected_path)
                }
        except Exception as e:
            logger.error(f"File dialog error: {e}")
        return None

    def start_analysis(self, yt_playlist_input: str, spotify_csv_path: str):
        """Starts analyzing a custom YouTube playlist and Spotify CSV in the background."""
        threading.Thread(target=self._run_analysis, args=(yt_playlist_input, spotify_csv_path), daemon=True).start()
        return {"status": "analysis_started"}

    def _run_analysis(self, yt_playlist_input: str, spotify_csv_path: str):
        logger.info(f"Starting custom analysis with YT: '{yt_playlist_input}' and CSV: '{spotify_csv_path}'...")
        try:
            # 1. Resolve CSV path
            if not os.path.isabs(spotify_csv_path):
                spotify_csv_path = get_resource_path(spotify_csv_path)

            if not os.path.exists(spotify_csv_path):
                err = f"Spotify CSV file not found: {spotify_csv_path}"
                logger.error(err)
                self._update_progress(0, err, error=True, is_analysis=True)
                return

            # 2. Extract Playlist ID
            playlist_id = yt_playlist_input.strip()
            if "list=" in playlist_id:
                playlist_id = playlist_id.split("list=")[1].split("&")[0]

            self._update_progress(10, f"Fetching YouTube playlist '{playlist_id}'...", is_analysis=True)
            yt_client = YTMusic(self.browser_json_path) if os.path.exists(self.browser_json_path) else YTMusic()
            yt_tracks = fetch_youtube_playlist(playlist_id, yt_client=yt_client)
            logger.info(f"Fetched {len(yt_tracks)} tracks from YouTube playlist.")

            self._update_progress(35, f"Reading Spotify CSV ({os.path.basename(spotify_csv_path)})...", is_analysis=True)
            spotify_tracks = load_spotify_csv(spotify_csv_path)
            logger.info(f"Loaded {len(spotify_tracks)} tracks from Spotify CSV.")

            self._update_progress(55, "Deduplicating tracks against your YouTube library...", is_analysis=True)
            matched, to_add = deduplicate_tracks(yt_tracks, spotify_tracks)
            logger.info(f"Duplicates found: {len(matched)}. New unique Spotify tracks to add: {len(to_add)}.")

            self._update_progress(70, f"Resolving {len(to_add)} unique tracks to YouTube video IDs...", is_analysis=True)
            resolved_spotify = resolve_tracks_to_video_ids(to_add, yt_client=yt_client)

            # Combine final ordered list
            final_ordered = []
            final_ordered.extend(yt_tracks)
            final_ordered.extend(resolved_spotify)

            summary = {
                "original_yt_count": len(yt_tracks),
                "spotify_liked_count": len(spotify_tracks),
                "matched_count": len(matched),
                "new_spotify_added_count": len(resolved_spotify),
                "final_playlist_count": len(final_ordered)
            }

            output_data = {
                "summary": summary,
                "final_ordered_tracks": final_ordered
            }

            # Save to final_playlist_tracks.json
            save_path = get_file_path("final_playlist_tracks.json")
            with open(save_path, "w", encoding="utf-8") as f:
                json.dump(output_data, f, indent=2)

            self.tracks_json_path = save_path
            logger.info(f"Analysis saved to {save_path}! Total {len(final_ordered)} tracks ready.")
            self._update_progress(100, f"Analysis complete! {len(final_ordered)} tracks prepared.", completed=True, is_analysis=True)

        except Exception as e:
            err = f"Analysis error: {str(e)}"
            logger.error(err, exc_info=True)
            self._update_progress(0, err, error=True, is_analysis=True)

    def open_external_url(self, url: str):
        """Opens any URL in the user's default browser."""
        logger.info(f"Opening external URL: {url}")
        webbrowser.open(url)
        return {"status": "opened"}

    def get_logs(self):
        """Returns in-memory logs for live display in the UI console."""
        return get_recent_logs()

    def clear_logs(self):
        """Clears the in-memory log buffer."""
        clear_logs()
        logger.info("Cleared in-memory log buffer.")
        return {"status": "cleared"}

    def start_sync(self, playlist_name: str, privacy: str):
        """Initiates playlist upload in a background worker thread."""
        threading.Thread(target=self._run_sync, args=(playlist_name, privacy), daemon=True).start()
        return {"status": "sync_started"}

    def _run_sync(self, playlist_name: str, privacy: str):
        logger.info(f"Starting playlist sync for '{playlist_name}' (privacy: {privacy})...")
        try:
            if not os.path.exists(self.browser_json_path):
                err = "Not authenticated. Please connect your YouTube account first."
                logger.error(err)
                self._update_progress(0, err, error=True)
                return

            yt = YTMusic(self.browser_json_path)

            if not os.path.exists(self.tracks_json_path):
                err = f"Tracks file not found at {self.tracks_json_path}"
                logger.error(err)
                self._update_progress(0, err, error=True)
                return

            with open(self.tracks_json_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            tracks = data.get("final_ordered_tracks", [])
            video_ids = [t["videoId"] for t in tracks if t.get("videoId")]

            if not video_ids:
                err = "No valid video IDs found to sync."
                logger.error(err)
                self._update_progress(0, err, error=True)
                return

            logger.info(f"Found {len(video_ids)} video IDs to sync. Invoking playlist creation...")

            def on_progress(curr, total, msg):
                pct = int((curr / total) * 100) if total > 0 else 0
                self._update_progress(pct, msg)

            playlist_id = create_and_populate_playlist(
                yt_client=yt,
                playlist_name=playlist_name,
                privacy=privacy,
                video_ids=video_ids,
                progress_callback=on_progress
            )

            playlist_url = f"https://music.youtube.com/playlist?list={playlist_id}"
            logger.info(f"Sync complete! Playlist URL: {playlist_url}")
            self._update_progress(100, "Completed!", completed=True, playlist_url=playlist_url)

        except Exception as e:
            err = f"Sync failed: {str(e)}"
            logger.error(err, exc_info=True)
            self._update_progress(0, err, error=True)

    def _update_progress(self, pct: int, status_text: str, completed: bool = False, error: bool = False, playlist_url: str = "", is_analysis: bool = False):
        clean_text = status_text.replace("'", "\\'").replace('"', '\\"')
        js = f"window.updateProgress({pct}, '{clean_text}', {str(completed).lower()}, {str(error).lower()}, '{playlist_url}', {str(is_analysis).lower()});"
        try:
            self.window.evaluate_js(js)
        except Exception as e:
            logger.debug(f"evaluate_js notice: {e}")

def main():
    logger.info("=== Launching Spotify to YouTube Music Syncer ===")
    window = webview.create_window(
        title="Spotify to YouTube Music Syncer",
        html=DASHBOARD_HTML,
        width=780,
        height=740,
        min_size=(680, 600),
        resizable=True
    )
    api = SyncAppApi(window)
    window.js_api = api
    webview.start(debug=False)

if __name__ == "__main__":
    main()
