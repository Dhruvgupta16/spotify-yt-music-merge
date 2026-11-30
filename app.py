import os
import sys
import json
import time
import threading
import gettext
from typing import Dict, Any, List, Optional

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
from src.logger import setup_logger, get_recent_logs, clear_logs
from src.config import get_base_dir, get_file_path
from src.auth import build_headers_from_cookies, save_headers
from src.spotify_client import SpotifyClient, extract_spotify_playlist_id
from src.youtube_client import YouTubeClient, extract_youtube_playlist_id
from src.matcher import compare_playlists, clean_title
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
    except Exception:
        try:
            import subprocess
            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
            subprocess.run(["clip"], input=text.encode("utf-16le"), check=True, creationflags=creationflags)
        except Exception as e:
            logger.warning(f"Could not copy to clipboard: {e}")


class SyncAppApi:
    def __init__(self):
        self._window: Optional[webview.Window] = None
        self.yt_popup: Optional[webview.Window] = None
        self.sp_popup: Optional[webview.Window] = None

        self.browser_auth_file = get_file_path("browser.json")
        self.spotify_auth_file = get_file_path("spotify_session.json")

        self.spotify = SpotifyClient(self.spotify_auth_file)
        self.youtube = YouTubeClient(self.browser_auth_file)

        # In-memory comparison state
        self._last_comparison: Optional[Dict[str, Any]] = None
        self._spotify_tracks: List[Dict[str, Any]] = []
        self._yt_tracks: List[Dict[str, Any]] = []
        self._spotify_playlist_id: str = ""
        self._yt_playlist_id: str = ""

        logger.info(f"Initialized SyncAppApi. Workspace: {get_base_dir()}")

    def set_window(self, window: webview.Window):
        self._window = window

    # -------------------------------------------------------------
    # Authentication Management
    # -------------------------------------------------------------
    def get_auth_state(self) -> Dict[str, Any]:
        """Returns the current live authentication state for both platforms."""
        sp_auth = self.spotify.is_authenticated()
        yt_auth = self.youtube.is_authenticated()

        sp_user = self.spotify.get_profile().get("display_name", "Spotify User") if sp_auth else ""
        yt_user = self.youtube.get_profile().get("accountName", "YouTube User") if yt_auth else ""

        return {
            "spotify_authenticated": sp_auth,
            "spotify_user": sp_user,
            "youtube_authenticated": yt_auth,
            "youtube_user": yt_user,
        }

    def login_youtube(self):
        """Opens a clean in-app popup window for the user to log in to YouTube Music."""
        threading.Thread(target=self._run_youtube_login_popup, daemon=True).start()

    def _run_youtube_login_popup(self):
        logger.info("Opening YouTube Music sign-in popup...")
        login_url = "https://accounts.google.com/signin/v2/identifier?service=youtube&continue=https%3A%2F%2Fmusic.youtube.com%2F"

        try:
            self.yt_popup = webview.create_window(
                title="Sign in to YouTube Music",
                url=login_url,
                width=550,
                height=720,
                resizable=True,
                focus=True
            )
        except Exception as e:
            logger.error(f"Failed to open YouTube login popup: {e}")
            if self._window:
                self._window.evaluate_js(f"window.onAuthComplete('youtube', false, 'Could not open login window: {e}')")
            return

        # Poll popup window cookies for completed sign-in
        completed = False
        for _ in range(300):  # Wait up to 5 minutes
            time.sleep(1.2)
            if not self.yt_popup:
                break
            try:
                cookies = self.yt_popup.get_cookies()
                cookie_dict = {}
                for sc in cookies:
                    try:
                        for k, morsel in sc.items():
                            cookie_dict[k] = morsel.value
                    except Exception:
                        pass

                sapisid = (
                    cookie_dict.get("__Secure-3PAPISID") or
                    cookie_dict.get("SAPISID") or
                    cookie_dict.get("__Secure-1PAPISID")
                )

                if sapisid:
                    logger.info("Detected successful YouTube sign-in from popup!")
                    headers = build_headers_from_cookies(cookie_dict)
                    if headers:
                        save_headers(headers, self.browser_auth_file)
                        self.youtube = YouTubeClient(self.browser_auth_file)
                        profile = self.youtube.get_profile()
                        user_name = profile.get("accountName", "YouTube User")
                        completed = True
                        logger.info(f"Connected to YouTube Music as: {user_name}")

                        try:
                            self.yt_popup.destroy()
                        except Exception:
                            pass
                        self.yt_popup = None

                        if self._window:
                            self._window.evaluate_js(
                                f"window.onAuthComplete('youtube', true, 'Connected to YouTube Music as {user_name}!')"
                            )
                        break
            except Exception as e:
                # Window was closed or destroyed by user
                logger.debug(f"Popup check note: {e}")
                break

        if not completed and self.yt_popup:
            try:
                self.yt_popup.destroy()
            except Exception:
                pass
            self.yt_popup = None

    def disconnect_youtube(self):
        """Disconnects the saved YouTube session."""
        self.youtube.disconnect()
        self.youtube = YouTubeClient(self.browser_auth_file)
        logger.info("Disconnected YouTube Music.")
        return {"status": "ok"}

    def login_spotify(self):
        """Opens a clean in-app popup window for the user to log in to Spotify."""
        threading.Thread(target=self._run_spotify_login_popup, daemon=True).start()

    def _run_spotify_login_popup(self):
        logger.info("Opening Spotify sign-in popup...")
        login_url = "https://accounts.spotify.com/en/login?continue=https%3A%2F%2Fopen.spotify.com%2F"

        try:
            self.sp_popup = webview.create_window(
                title="Sign in to Spotify",
                url=login_url,
                width=550,
                height=720,
                resizable=True,
                focus=True
            )
        except Exception as e:
            logger.error(f"Failed to open Spotify login popup: {e}")
            if self._window:
                self._window.evaluate_js(f"window.onAuthComplete('spotify', false, 'Could not open login window: {e}')")
            return

        completed = False
        for _ in range(300):
            time.sleep(1.2)
            if not self.sp_popup:
                break
            try:
                cookies = self.sp_popup.get_cookies()
                cookie_dict = {}
                for sc in cookies:
                    try:
                        for k, morsel in sc.items():
                            cookie_dict[k] = morsel.value
                    except Exception:
                        pass

                sp_dc = cookie_dict.get("sp_dc")
                curr_url = ""
                try:
                    curr_url = self.sp_popup.get_current_url() or ""
                except Exception:
                    pass

                if sp_dc or "open.spotify.com" in curr_url:
                    # Injected script to get token & profile
                    js_code = """
                    (async () => {
                        try {
                            const res = await fetch('/get_access_token');
                            const data = await res.json();
                            if (data && data.accessToken) {
                                let displayName = 'Spotify User';
                                try {
                                    const meRes = await fetch('https://api.spotify.com/v1/me', {
                                        headers: {'Authorization': 'Bearer ' + data.accessToken}
                                    });
                                    const meData = await meRes.json();
                                    displayName = meData.display_name || meData.id || displayName;
                                } catch(err) {}
                                return {token: data.accessToken, user: displayName};
                            }
                            return null;
                        } catch(e) {
                            return null;
                        }
                    })()
                    """
                    token_info = self.sp_popup.evaluate_js(js_code)
                    if token_info and isinstance(token_info, dict) and token_info.get("token"):
                        token = token_info["token"]
                        user_name = token_info.get("user", "Spotify User")
                        self.spotify.save_session(token, user_name, cookie_dict)
                        self.spotify = SpotifyClient(self.spotify_auth_file)
                        completed = True
                        logger.info(f"Connected to Spotify as: {user_name}")

                        try:
                            self.sp_popup.destroy()
                        except Exception:
                            pass
                        self.sp_popup = None

                        if self._window:
                            self._window.evaluate_js(
                                f"window.onAuthComplete('spotify', true, 'Connected to Spotify as {user_name}!')"
                            )
                        break
            except Exception as e:
                logger.debug(f"Spotify popup check note: {e}")
                break

        if not completed and self.sp_popup:
            try:
                self.sp_popup.destroy()
            except Exception:
                pass
            self.sp_popup = None

    def disconnect_spotify(self):
        """Disconnects the saved Spotify session."""
        self.spotify.disconnect()
        self.spotify = SpotifyClient(self.spotify_auth_file)
        logger.info("Disconnected Spotify.")
        return {"status": "ok"}

    def load_user_playlists(self) -> Dict[str, Any]:
        """Loads playlists for authenticated accounts."""
        sp_pls = self.spotify.get_user_playlists() if self.spotify.is_authenticated() else []
        yt_pls = self.youtube.get_user_playlists() if self.youtube.is_authenticated() else []
        return {"spotify": sp_pls, "youtube": yt_pls}

    # -------------------------------------------------------------
    # Playlist Comparison
    # -------------------------------------------------------------
    def compare_playlists(self, spotify_input: str, yt_input: str):
        """Runs playlist comparison in a background thread and streams results."""
        threading.Thread(
            target=self._run_compare,
            args=(spotify_input, yt_input),
            daemon=True,
        ).start()

    def _run_compare(self, sp_in: str, yt_in: str):
        sp_in = (sp_in or "").strip()
        yt_in = (yt_in or "").strip()

        if not sp_in or not yt_in:
            if self._window:
                self._window.evaluate_js("window.onCompareError('Please enter both a Spotify playlist and a YouTube Music playlist.')")
            return

        try:
            logger.info("=== Starting Playlist Comparison ===")
            self._notify_progress(10, 100, "Fetching tracks from Spotify playlist...")
            sp_tracks = self.spotify.fetch_playlist_tracks(sp_in)
            self._spotify_tracks = sp_tracks
            self._spotify_playlist_id = extract_spotify_playlist_id(sp_in)

            self._notify_progress(45, 100, f"Found {len(sp_tracks)} Spotify tracks. Fetching YouTube Music playlist...")
            yt_tracks = self.youtube.fetch_playlist_tracks(yt_in)
            self._yt_tracks = yt_tracks
            self._yt_playlist_id = extract_youtube_playlist_id(yt_in)

            self._notify_progress(80, 100, f"Comparing {len(sp_tracks)} Spotify tracks with {len(yt_tracks)} YouTube tracks...")
            result = compare_playlists(sp_tracks, yt_tracks)
            self._last_comparison = result

            both_count = len(sp_tracks) - len(result["only_in_spotify"])
            logger.info(
                f"Comparison complete! Spotify: {result['spotify_count']}, YouTube: {result['yt_count']}, "
                f"In Both: {both_count}, Missing in YT: {len(result['only_in_spotify'])}, Missing in Spotify: {len(result['only_in_yt'])}"
            )

            payload = {
                "spotify_count": result["spotify_count"],
                "yt_count": result["yt_count"],
                "both_count": max(0, both_count),
                "only_in_spotify": [
                    {
                        "name": t.get("name", ""),
                        "artist": ", ".join(t.get("artists", [])) if isinstance(t.get("artists"), list) else str(t.get("artists", "")),
                        "uri": t.get("uri", "")
                    }
                    for t in result["only_in_spotify"]
                ],
                "only_in_yt": [
                    {
                        "title": t.get("title", ""),
                        "artist": ", ".join([a.get("name", "") for a in t.get("artists", [])]) if isinstance(t.get("artists"), list) else "",
                        "videoId": t.get("videoId", "")
                    }
                    for t in result["only_in_yt"]
                ]
            }

            self._notify_progress(100, 100, "Comparison complete!")
            if self._window:
                self._window.evaluate_js(f"window.onCompareSuccess({json.dumps(payload)})")

        except Exception as e:
            logger.error(f"Comparison failed: {e}")
            if self._window:
                err_msg = str(e).replace("'", "\\'")
                self._window.evaluate_js(f"window.onCompareError('{err_msg}')")

    # -------------------------------------------------------------
    # Merging Logic
    # -------------------------------------------------------------
    def start_merge(self, direction: str, mode: str, new_name: str, selected_tracks: Optional[List[int]] = None):
        """
        Executes merge in a background thread:
        - direction: 'to_youtube' | 'to_spotify' | 'both_ways'
        - mode: 'new' (create merged playlist) | 'existing' (add to existing)
        """
        threading.Thread(
            target=self._run_merge,
            args=(direction, mode, new_name, selected_tracks),
            daemon=True,
        ).start()

    def _run_merge(self, direction: str, mode: str, new_name: str, selected_indices: Optional[List[int]]):
        if not self._last_comparison:
            if self._window:
                self._window.evaluate_js("window.onMergeError('No comparison data available. Please compare playlists first.')")
            return

        try:
            logger.info(f"=== Starting Merge: direction={direction}, mode={mode} ===")

            # ---------------------------------------------------------
            # Merge missing songs INTO YouTube Music
            # ---------------------------------------------------------
            if direction in ("to_youtube", "both_ways"):
                if not self.youtube.is_authenticated():
                    raise RuntimeError("Please sign in to YouTube Music before merging tracks into YouTube.")

                missing_in_yt = self._last_comparison["only_in_spotify"]
                if selected_indices is not None and direction == "to_youtube":
                    missing_in_yt = [missing_in_yt[i] for i in selected_indices if i < len(missing_in_yt)]

                if not missing_in_yt:
                    logger.info("No missing tracks to add to YouTube Music.")
                else:
                    logger.info(f"Resolving {len(missing_in_yt)} songs to YouTube Music video IDs...")
                    self._notify_progress(10, 100, f"Searching YouTube for {len(missing_in_yt)} songs...")

                    video_ids = []
                    for idx, t in enumerate(missing_in_yt, 1):
                        title = t.get("name", "")
                        artists = t.get("artists", [])
                        vid = self.youtube.search_video_id(title, artists)
                        if vid:
                            video_ids.append(vid)
                            logger.info(f"[{idx}/{len(missing_in_yt)}] Found YouTube match for: {title}")
                        else:
                            logger.warning(f"[{idx}/{len(missing_in_yt)}] No YouTube match found for: {title}")

                        pct = int(10 + (idx / len(missing_in_yt)) * 40)
                        self._notify_progress(pct, 100, f"Found match for {idx}/{len(missing_in_yt)} songs...")

                    if not video_ids:
                        raise RuntimeError("Could not find matching YouTube videos for any of the missing tracks.")

                    target_pid = self._yt_playlist_id
                    if mode == "new":
                        pl_title = new_name.strip() or "Merged Playlist"
                        self._notify_progress(55, 100, f"Creating new YouTube Music playlist '{pl_title}'...")
                        target_pid = self.youtube.create_playlist(pl_title)

                    self._notify_progress(60, 100, f"Adding {len(video_ids)} tracks to YouTube Music...")
                    added = self.youtube.add_tracks(
                        target_pid,
                        video_ids,
                        progress_callback=lambda cur, tot, msg: self._notify_progress(
                            int(60 + (cur / tot) * 35), 100, msg
                        )
                    )
                    logger.info(f"Successfully added {added} songs to YouTube Music playlist ({target_pid})!")

            # ---------------------------------------------------------
            # Merge missing songs INTO Spotify
            # ---------------------------------------------------------
            if direction in ("to_spotify", "both_ways"):
                if not self.spotify.is_authenticated():
                    raise RuntimeError("Please sign in to Spotify before merging tracks into Spotify.")

                missing_in_sp = self._last_comparison["only_in_yt"]
                if selected_indices is not None and direction == "to_spotify":
                    missing_in_sp = [missing_in_sp[i] for i in selected_indices if i < len(missing_in_sp)]

                if not missing_in_sp:
                    logger.info("No missing tracks to add to Spotify.")
                else:
                    logger.info(f"Searching Spotify for {len(missing_in_sp)} missing tracks...")
                    self._notify_progress(10, 100, f"Searching Spotify for {len(missing_in_sp)} songs...")

                    sp_uris = []
                    for idx, t in enumerate(missing_in_sp, 1):
                        title = t.get("title", "")
                        artists = [a.get("name", "") for a in t.get("artists", [])]
                        uri = self.spotify.search_track(title, artists)
                        if uri:
                            sp_uris.append(uri)
                            logger.info(f"[{idx}/{len(missing_in_sp)}] Found Spotify match for: {title}")
                        else:
                            logger.warning(f"[{idx}/{len(missing_in_sp)}] No Spotify match found for: {title}")

                        pct = int(10 + (idx / len(missing_in_sp)) * 40)
                        self._notify_progress(pct, 100, f"Found Spotify match for {idx}/{len(missing_in_sp)} songs...")

                    if not sp_uris:
                        raise RuntimeError("Could not find matching tracks on Spotify for the missing songs.")

                    target_pid = self._spotify_playlist_id
                    if mode == "new":
                        pl_title = new_name.strip() or "Merged Playlist"
                        self._notify_progress(55, 100, f"Creating new Spotify playlist '{pl_title}'...")
                        target_pid = self.spotify.create_playlist(pl_title)

                    self._notify_progress(60, 100, f"Adding {len(sp_uris)} tracks to Spotify playlist...")
                    added = self.spotify.add_tracks(
                        target_pid,
                        sp_uris,
                        progress_callback=lambda cur, tot, msg: self._notify_progress(
                            int(60 + (cur / tot) * 35), 100, msg
                        )
                    )
                    logger.info(f"Successfully added {added} songs to Spotify playlist ({target_pid})!")

            self._notify_progress(100, 100, "Merge completed successfully!")
            if self._window:
                self._window.evaluate_js("window.onMergeSuccess('Playlists merged successfully!')")

        except Exception as e:
            logger.error(f"Merge operation failed: {e}")
            if self._window:
                err_msg = str(e).replace("'", "\\'")
                self._window.evaluate_js(f"window.onMergeError('{err_msg}')")

    def _notify_progress(self, percent: int, total: int, status_text: str):
        if self._window:
            safe_text = status_text.replace("'", "\\'")
            self._window.evaluate_js(f"window.onProgressUpdate({percent}, {total}, '{safe_text}')")

    # -------------------------------------------------------------
    # Logging & System Actions
    # -------------------------------------------------------------
    def get_logs(self) -> List[str]:
        return get_recent_logs(100)

    def clear_all_logs(self):
        clear_logs()
        return {"status": "ok"}

    def copy_logs(self):
        logs = get_recent_logs(200)
        text = "\n".join(logs)
        _copy_to_windows_clipboard(text)
        logger.info(f"Copied {len(logs)} log entries to clipboard.")
        return {"status": "ok", "count": len(logs)}


def main():
    api = SyncAppApi()
    window = webview.create_window(
        title="Spotify <-> YouTube Music Merger",
        html=DASHBOARD_HTML,
        js_api=api,
        width=1050,
        height=780,
        min_size=(800, 600),
        background_color="#0F0F1A"
    )
    api.set_window(window)
    webview.start(debug=False)


if __name__ == "__main__":
    main()
