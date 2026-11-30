import os
import sys
import json
import time
import threading
import subprocess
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
    auto_detect_browser_session,
    disconnect_session,
    parse_custom_headers
)
from src.extractor import fetch_youtube_playlist, load_spotify_csv
from src.matcher import deduplicate_tracks, resolve_tracks_to_video_ids
from src.syncer import create_and_populate_playlist
from src.ui import DASHBOARD_HTML

logger = setup_logger()

class SyncAppApi:
    def __init__(self, window=None):
        self._window = window
        self.authenticated = False
        self.account_name = ""
        self.browser_json_path = get_file_path("browser.json")
        self.tracks_json_path = get_resource_path("final_playlist_tracks.json")
        
        logger.info(f"Initialized SyncAppApi. Base directory: {get_base_dir()}")
        logger.info(f"Tracks data file: {self.tracks_json_path}")
        
        # Fast local session verification (takes ~2ms)
        self.check_existing_auth()

    def set_window(self, window):
        self._window = window

    def check_existing_auth(self):
        """Rapidly verifies existing browser.json or checks Chrome session in < 0.05s."""
        if os.path.exists(self.browser_json_path):
            is_valid, acct_info, msg = check_auth_status(self.browser_json_path)
            if is_valid:
                self.authenticated = True
                self.account_name = "YouTube Music User"
                logger.info(f"Loaded existing session: {msg}")
                return True

        # Auto-detect from Chrome if no saved file
        ok, headers, msg = auto_detect_browser_session()
        if ok and headers:
            save_headers(headers, self.browser_json_path)
            self.authenticated = True
            self.account_name = "YouTube Music User"
            logger.info(f"Auto-detected browser session: {msg}")
            return True

        self.authenticated = False
        self.account_name = ""
        return False

    def open_login_browser(self):
        """Opens YouTube Music in user's browser so they can log in themselves."""
        logger.info("Opening YouTube Music in browser for user login...")
        webbrowser.open("https://music.youtube.com")
        return {"status": "opened"}

    def capture_browser_session(self):
        """Captures session cookies from the browser after user logs in."""
        logger.info("Capturing browser session after user login...")
        ok, headers, msg = auto_detect_browser_session(validate_live=True)
        if ok and headers:
            save_headers(headers, self.browser_json_path)
            self.authenticated = True
            self.account_name = "YouTube Music User"
            logger.info(f"Successfully captured and verified session: {msg}")
            return {"success": True, "message": "Successfully captured session and connected to YouTube Music!"}
        
        logger.warning(f"Session capture failed: {msg}")
        return {"success": False, "message": msg}

    def disconnect_account(self):
        """Disconnects the current account and deletes browser.json."""
        logger.info("Disconnecting current account...")
        disconnect_session(self.browser_json_path)
        self.authenticated = False
        self.account_name = ""
        return {"success": True, "message": "Disconnected successfully."}

    def save_manual_headers(self, raw_input: str):
        """Allows pasting manual headers or JSON session."""
        logger.info("Processing manual session input...")
        ok, headers, msg = parse_custom_headers(raw_input)
        if not ok or not headers:
            logger.warning(f"Manual parse failed: {msg}")
            return {"success": False, "message": msg}

        save_headers(headers, self.browser_json_path)
        self.authenticated = True
        self.account_name = "YouTube Music User"
        logger.info("Saved manual session successfully.")
        return {"success": True, "message": "Custom session saved and verified!"}

    def get_stats(self):
        """Returns statistics and authentication status to the UI."""
        summary = {}
        total = 0

        # Ensure auth state is fresh
        if not self.authenticated and os.path.exists(self.browser_json_path):
            self.check_existing_auth()

        if os.path.exists(self.tracks_json_path):
            try:
                with open(self.tracks_json_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                summary = data.get("summary", {})
                total = len(data.get("final_ordered_tracks", []))
            except Exception as e:
                logger.error(f"Error reading tracks file: {e}")

        logger.info(f"get_stats: authenticated={self.authenticated}, total_tracks={total}")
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
            res = self._window.create_file_dialog(webview.OPEN_DIALOG, allow_multiple=False, file_types=file_types)
            if res and len(res) > 0:
                selected_path = res[0]
                logger.info(f"User selected CSV: {selected_path}")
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
        logger.info(f"Starting custom analysis for playlist '{yt_playlist_input}' with CSV '{spotify_csv_path}'...")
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

            self._update_progress(10, f"Fetching YouTube playlist tracks for ID: {playlist_id}...", is_analysis=True)
            yt_client = YTMusic(self.browser_json_path) if os.path.exists(self.browser_json_path) else YTMusic()
            yt_tracks = fetch_youtube_playlist(playlist_id, yt_client=yt_client)
            logger.info(f"Fetched {len(yt_tracks)} tracks from YouTube playlist.")

            self._update_progress(35, f"Reading Spotify CSV ({os.path.basename(spotify_csv_path)})...", is_analysis=True)
            spotify_tracks = load_spotify_csv(spotify_csv_path)
            logger.info(f"Loaded {len(spotify_tracks)} tracks from Spotify CSV.")

            self._update_progress(55, "Deduplicating tracks against your YouTube library...", is_analysis=True)
            matched, to_add = deduplicate_tracks(yt_tracks, spotify_tracks)
            logger.info(f"Deduplication complete. Matches: {len(matched)}. Unique to add: {len(to_add)}.")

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
            msg = f"Analysis complete! {len(final_ordered)} tracks prepared."
            logger.info(msg)
            self._update_progress(100, msg, completed=True, is_analysis=True)

        except Exception as e:
            err = f"Analysis error: {str(e)}"
            logger.error(err, exc_info=True)
            self._update_progress(0, err, error=True, is_analysis=True)

    def open_external_url(self, url: str):
        """Opens any URL in the user's default browser."""
        logger.info(f"Opening URL: {url}")
        webbrowser.open(url)
        return {"status": "opened"}

    def get_logs(self):
        """Returns in-memory logs for live display in the UI console."""
        return get_recent_logs()

    def copy_logs_to_clipboard(self):
        """Copies all logs directly to the Windows clipboard via clip.exe."""
        try:
            logs = get_recent_logs()
            text = "\n".join([l["formatted"] for l in logs])
            subprocess.run(["clip"], input=text.encode("utf-16le"), check=True)
            logger.info(f"Copied {len(logs)} log entries to clipboard.")
            return {"success": True, "count": len(logs)}
        except Exception as e:
            logger.error(f"Failed to copy logs to clipboard: {e}")
            return {"success": False, "error": str(e)}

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

            logger.info(f"Syncing {len(video_ids)} tracks to YouTube Music...")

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
            logger.info(f"Playlist sync complete! URL: {playlist_url}")
            self._update_progress(100, "Completed!", completed=True, playlist_url=playlist_url)

        except Exception as e:
            err = f"Sync failed: {str(e)}"
            logger.error(err, exc_info=True)
            self._update_progress(0, err, error=True)

    def _update_progress(self, pct: int, status_text: str, completed: bool = False, error: bool = False, playlist_url: str = "", is_analysis: bool = False):
        clean_text = status_text.replace("'", "\\'").replace('"', '\\"')
        js = f"window.updateProgress({pct}, '{clean_text}', {str(completed).lower()}, {str(error).lower()}, '{playlist_url}', {str(is_analysis).lower()});"
        try:
            if self._window:
                self._window.evaluate_js(js)
        except Exception as e:
            logger.debug(f"evaluate_js notice: {e}")

def main():
    logger.info("=== Launching Spotify to YouTube Music Syncer ===")
    api = SyncAppApi()
    window = webview.create_window(
        title="Spotify to YouTube Music Syncer",
        html=DASHBOARD_HTML,
        js_api=api,
        width=780,
        height=760,
        min_size=(680, 620),
        resizable=True
    )
    api.set_window(window)
    webview.start(debug=False)

if __name__ == "__main__":
    main()
