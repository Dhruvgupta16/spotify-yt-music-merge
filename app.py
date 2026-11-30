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
from src.auth import build_headers_from_cookies, save_headers, validate_headers
from src.spotify_client import SpotifyClient, extract_spotify_playlist_id, parse_spotify_file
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
        self._spotify_source_name: str = ""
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
        """Opens YouTube Music in a popup window to sign in."""
        threading.Thread(target=self._run_youtube_login_popup, daemon=True).start()

    def _run_youtube_login_popup(self):
        logger.info("Opening YouTube Music sign-in popup...")
        # Direct user to YouTube Music where their Google account or sign in is present
        login_url = "https://music.youtube.com/"

        try:
            self.yt_popup = webview.create_window(
                title="Sign in to YouTube Music",
                url=login_url,
                width=650,
                height=750,
                resizable=True,
                focus=True
            )
        except Exception as e:
            logger.error(f"Failed to open YouTube login popup: {e}")
            if self._window:
                self._window.evaluate_js(f"window.onAuthComplete('youtube', false, 'Could not open login window: {e}')")
            return

        completed = False
        for _ in range(300):  # Wait up to 5 minutes
            time.sleep(1.5)
            if not self.yt_popup:
                break
            try:
                curr_url = self.yt_popup.get_current_url() or ""
                cookies = self.yt_popup.get_cookies()
                cookie_dict = {}
                for sc in cookies:
                    try:
                        for k, morsel in sc.items():
                            cookie_dict[k] = morsel.value
                    except Exception:
                        pass

                # Ensure we are actually on music.youtube.com with login cookies
                sapisid = (
                    cookie_dict.get("__Secure-3PAPISID") or
                    cookie_dict.get("SAPISID") or
                    cookie_dict.get("__Secure-1PAPISID")
                )

                if "music.youtube.com" in curr_url and sapisid:
                    headers = build_headers_from_cookies(cookie_dict)
                    if headers:
                        # Validate live before assuming success
                        is_valid, acc_info, val_msg = validate_headers(headers)
                        if is_valid:
                            logger.info(f"Verified YouTube Music session: {val_msg}")
                            save_headers(headers, self.browser_auth_file)
                            self.youtube = YouTubeClient(self.browser_auth_file)
                            user_name = (acc_info or {}).get("accountName", "YouTube User")
                            completed = True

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
        """Opens Spotify Web Player in popup window to sign in."""
        threading.Thread(target=self._run_spotify_login_popup, daemon=True).start()

    def _run_spotify_login_popup(self):
        logger.info("Opening Spotify sign-in popup...")
        login_url = "https://accounts.spotify.com/en/login?continue=https%3A%2F%2Fopen.spotify.com%2F"

        try:
            self.sp_popup = webview.create_window(
                title="Sign in to Spotify",
                url=login_url,
                width=650,
                height=750,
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
            time.sleep(1.5)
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

                curr_url = self.sp_popup.get_current_url() or ""
                sp_dc = cookie_dict.get("sp_dc")

                if sp_dc or "open.spotify.com" in curr_url:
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
        """Safely loads playlists for authenticated accounts."""
        sp_pls = self.spotify.get_user_playlists() if self.spotify.is_authenticated() else []
        yt_pls = self.youtube.get_user_playlists() if self.youtube.is_authenticated() else []
        return {"spotify": sp_pls, "youtube": yt_pls}

    # -------------------------------------------------------------
    # Local File Import (CSV / JSON)
    # -------------------------------------------------------------
    def import_spotify_file(self) -> Dict[str, Any]:
        """Opens a Windows native file chooser dialog to import Spotify tracks from CSV or JSON."""
        if not self._window:
            return {"status": "error", "message": "Window not initialized"}

        file_types = (
            "Playlist files (*.csv;*.json)",
            "CSV files (*.csv)",
            "JSON files (*.json)",
            "All files (*.*)"
        )
        try:
            chosen = self._window.create_file_dialog(
                webview.OPEN_DIALOG,
                allow_multiple=False,
                file_types=file_types
            )
            if not chosen or not chosen[0]:
                return {"status": "cancelled"}

            file_path = chosen[0]
            tracks, pl_name = parse_spotify_file(file_path)
            if not tracks:
                return {"status": "error", "message": "No tracks found in the selected file."}

            self._spotify_tracks = tracks
            self._spotify_source_name = pl_name
            self._spotify_playlist_id = os.path.basename(file_path)

            logger.info(f"Imported {len(tracks)} tracks from {file_path}")
            return {
                "status": "ok",
                "filename": os.path.basename(file_path),
                "name": pl_name,
                "count": len(tracks),
                "sample": tracks[:5]
            }
        except Exception as e:
            logger.error(f"File import failed: {e}")
            return {"status": "error", "message": str(e)}

    # -------------------------------------------------------------
    # Browse / Preview Tracks
    # -------------------------------------------------------------
    def preview_spotify_tracks(self, input_val: str) -> Dict[str, Any]:
        """Fetches tracks from a Spotify URL or returns already loaded local file tracks."""
        input_val = (input_val or "").strip()

        # If already loaded from CSV and input matches filename or is empty
        if self._spotify_tracks and (not input_val or input_val == self._spotify_playlist_id):
            return {
                "status": "ok",
                "name": self._spotify_source_name or "Imported Tracks",
                "count": len(self._spotify_tracks),
                "tracks": [
                    {
                        "name": t.get("name", ""),
                        "artist": ", ".join(t.get("artists", [])) if isinstance(t.get("artists"), list) else str(t.get("artists", ""))
                    }
                    for t in self._spotify_tracks
                ]
            }

        if not input_val:
            return {"status": "error", "message": "Please enter a Spotify playlist link or import a CSV/JSON file."}

        try:
            tracks, pl_name = self.spotify.fetch_playlist_tracks(input_val)
            self._spotify_tracks = tracks
            self._spotify_source_name = pl_name
            self._spotify_playlist_id = extract_spotify_playlist_id(input_val)

            return {
                "status": "ok",
                "name": pl_name,
                "count": len(tracks),
                "tracks": [
                    {
                        "name": t.get("name", ""),
                        "artist": ", ".join(t.get("artists", [])) if isinstance(t.get("artists"), list) else str(t.get("artists", ""))
                    }
                    for t in tracks
                ]
            }
        except Exception as e:
            logger.error(f"Error previewing Spotify tracks: {e}")
            return {"status": "error", "message": str(e)}

    def preview_youtube_tracks(self, input_val: str) -> Dict[str, Any]:
        """Fetches tracks from a YouTube Music playlist link."""
        input_val = (input_val or "").strip()
        if not input_val:
            return {"status": "error", "message": "Please enter a YouTube Music playlist link."}

        try:
            tracks = self.youtube.fetch_playlist_tracks(input_val)
            self._yt_tracks = tracks
            self._yt_playlist_id = extract_youtube_playlist_id(input_val)

            return {
                "status": "ok",
                "count": len(tracks),
                "tracks": [
                    {
                        "name": t.get("title", ""),
                        "artist": ", ".join([a.get("name", "") for a in t.get("artists", [])]) if isinstance(t.get("artists"), list) else ""
                    }
                    for t in tracks
                ]
            }
        except Exception as e:
            logger.error(f"Error previewing YouTube tracks: {e}")
            return {"status": "error", "message": str(e)}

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

        # Check if we have loaded tracks or link
        has_sp = bool(self._spotify_tracks or sp_in)
        if not has_sp or not yt_in:
            if self._window:
                self._window.evaluate_js("window.onCompareError('Please provide both Spotify tracks (link or CSV) and a YouTube Music playlist link.')")
            return

        try:
            logger.info("=== Starting Playlist Comparison ===")

            # 1. Spotify tracks
            if self._spotify_tracks and (not sp_in or sp_in == self._spotify_playlist_id):
                sp_tracks = self._spotify_tracks
                logger.info(f"Using {len(sp_tracks)} tracks from local Spotify file.")
            else:
                self._notify_progress(10, 100, "Fetching tracks from Spotify playlist...")
                sp_tracks, pl_name = self.spotify.fetch_playlist_tracks(sp_in)
                self._spotify_tracks = sp_tracks
                self._spotify_source_name = pl_name
                self._spotify_playlist_id = extract_spotify_playlist_id(sp_in)

            # 2. YouTube tracks
            self._notify_progress(45, 100, f"Found {len(sp_tracks)} Spotify tracks. Fetching YouTube Music playlist...")
            yt_tracks = self.youtube.fetch_playlist_tracks(yt_in)
            self._yt_tracks = yt_tracks
            self._yt_playlist_id = extract_youtube_playlist_id(yt_in)

            # 3. Compare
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
            logger.error(f"Comparison failed: {e}", exc_info=True)
            if self._window:
                err_msg = json.dumps(str(e))
                self._window.evaluate_js(f"window.onCompareError({err_msg})")

    # -------------------------------------------------------------
    # Merging Logic (Strictly Non-Destructive)
    # -------------------------------------------------------------
    def start_merge(self, direction: str, mode: str, new_name: str, selected_tracks: Optional[List[int]] = None):
        """
        Executes merge in a background thread:
        - direction: 'to_youtube' | 'to_spotify' | 'both_ways'
        - mode: 'new' (create merged playlist) | 'existing' (append to existing)
        NOTE: Never deletes any tracks or playlists.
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
            logger.info(f"=== Starting Non-Destructive Merge: direction={direction}, mode={mode} ===")
            self._notify_progress(0, 100, "Starting merge process...")
            unresolved_tracks: List[Dict[str, Any]] = []
            final_pl_title = ""
            final_target_pid = ""
            final_total_tracks = 0
            total_added = 0

            # ---------------------------------------------------------
            # 1. Merge missing songs INTO YouTube Music (or Master YouTube)
            # ---------------------------------------------------------
            if direction in ("to_youtube", "master_youtube", "both_ways"):
                if not self.youtube.is_authenticated():
                    raise RuntimeError("Please sign in to YouTube Music before creating or modifying YouTube playlists.")

                missing_in_yt = self._last_comparison.get("only_in_spotify", [])
                if selected_indices is not None and direction == "to_youtube":
                    missing_in_yt = [missing_in_yt[i] for i in selected_indices if i < len(missing_in_yt)]

                resolved_new_vids = []
                if missing_in_yt:
                    prefix = "[Step 1/2] " if direction == "master_youtube" else ""
                    logger.info(f"{prefix}Resolving {len(missing_in_yt)} songs to YouTube Music video IDs...")
                    self._notify_progress(5, 100, f"{prefix}Searching YouTube for {len(missing_in_yt)} missing songs...")

                    for idx, t in enumerate(missing_in_yt, 1):
                        title = t.get("name", "")
                        artists = t.get("artists", [])
                        vid = self.youtube.search_video_id(title, artists)
                        if vid:
                            resolved_new_vids.append(vid)
                            logger.info(f"{prefix}[{idx}/{len(missing_in_yt)}] Found YouTube match for: {title}")
                        else:
                            unresolved_tracks.append({
                                "title": title,
                                "artists": ", ".join(artists) if isinstance(artists, list) else str(artists),
                                "platform": "YouTube Music"
                            })
                            logger.warning(f"{prefix}[{idx}/{len(missing_in_yt)}] No YouTube match found for: {title}")

                        pct = int(5 + (idx / len(missing_in_yt)) * 45)
                        self._notify_progress(pct, 100, f"{prefix}Found match for {idx}/{len(missing_in_yt)} songs...")
                else:
                    logger.info("No missing tracks to search for YouTube Music.")

                # If Master Playlist mode: combine all existing YouTube tracks + newly resolved missing tracks
                if direction == "master_youtube":
                    existing_vids = [t.get("videoId") for t in (self._yt_tracks or []) if t.get("videoId")]
                    total_expected = len(existing_vids) + len(resolved_new_vids)
                    logger.info(f"=== [Step 2/2] Combining {len(existing_vids)} existing YouTube tracks with {len(resolved_new_vids)} resolved Spotify tracks ({total_expected} total tracks) ===")

                    seen_vids = set()
                    final_vids = []
                    for v in (existing_vids + resolved_new_vids):
                        if v and v not in seen_vids:
                            seen_vids.add(v)
                            final_vids.append(v)

                    if not final_vids:
                        raise RuntimeError("No tracks available to build YouTube Master Playlist.")

                    final_total_tracks = len(final_vids)
                    raw_name = new_name.strip()
                    if not raw_name or raw_name == "Master Merged Playlist":
                        pl_title = f"Master Merged Playlist ({len(final_vids)} Songs)"
                    elif not re.search(r"\(\d+\s*songs?\)", raw_name, re.IGNORECASE):
                        pl_title = f"{raw_name} ({len(final_vids)} Songs)"
                    else:
                        pl_title = raw_name

                    final_pl_title = pl_title
                    self._notify_progress(55, 100, f"[Step 2/2] Creating Master YouTube Music playlist '{pl_title}'...")
                    target_pid = self.youtube.create_playlist(pl_title, description="Complete Master Merged Playlist combining Spotify and YouTube Music")
                    final_target_pid = target_pid

                    self._notify_progress(60, 100, f"[Step 2/2] Adding all {len(final_vids)} combined tracks to Master YouTube Music playlist...")
                    added = self.youtube.add_tracks(
                        target_pid,
                        final_vids,
                        progress_callback=lambda cur, tot, msg: self._notify_progress(
                            int(60 + (cur / tot) * 38), 100, f"[Step 2/2] Added {cur}/{tot} tracks to Master YouTube playlist..."
                        )
                    )
                    total_added += added
                    logger.info(f"Successfully created Master YouTube playlist '{pl_title}' ({target_pid}) with {added} songs!")

                else:
                    # Standard to_youtube or both_ways: only append missing
                    if not resolved_new_vids:
                        logger.info("No new tracks to add to YouTube Music.")
                    else:
                        target_pid = self._yt_playlist_id
                        if mode == "new":
                            pl_title = new_name.strip() or "Merged Playlist"
                            self._notify_progress(55, 100, f"Creating new YouTube Music playlist '{pl_title}'...")
                            target_pid = self.youtube.create_playlist(pl_title)

                        final_target_pid = target_pid
                        final_total_tracks = len(resolved_new_vids)
                        self._notify_progress(60, 100, f"Adding {len(resolved_new_vids)} tracks to YouTube Music...")
                        added = self.youtube.add_tracks(
                            target_pid,
                            resolved_new_vids,
                            progress_callback=lambda cur, tot, msg: self._notify_progress(
                                int(60 + (cur / tot) * 35), 100, msg
                            )
                        )
                        total_added += added
                        logger.info(f"Successfully added {added} songs to YouTube Music playlist ({target_pid})!")

            # ---------------------------------------------------------
            # 2. Merge missing songs INTO Spotify (or Master Spotify)
            # ---------------------------------------------------------
            if direction in ("to_spotify", "master_spotify", "both_ways"):
                if not self.spotify.is_authenticated():
                    raise RuntimeError("Please sign in to Spotify before modifying or creating Spotify playlists.")

                missing_in_sp = self._last_comparison.get("only_in_yt", [])
                if selected_indices is not None and direction == "to_spotify":
                    missing_in_sp = [missing_in_sp[i] for i in selected_indices if i < len(missing_in_sp)]

                resolved_sp_uris = []
                if missing_in_sp:
                    logger.info(f"Searching Spotify for {len(missing_in_sp)} missing tracks...")
                    self._notify_progress(10, 100, f"Searching Spotify for {len(missing_in_sp)} songs...")

                    for idx, t in enumerate(missing_in_sp, 1):
                        title = t.get("title", "")
                        artists = [a.get("name", "") if isinstance(a, dict) else str(a) for a in t.get("artists", [])]
                        uri = self.spotify.search_track(title, artists)
                        if uri:
                            resolved_sp_uris.append(uri)
                            logger.info(f"[{idx}/{len(missing_in_sp)}] Found Spotify match for: {title}")
                        else:
                            unresolved_tracks.append({
                                "title": title,
                                "artists": ", ".join(artists),
                                "platform": "Spotify"
                            })
                            logger.warning(f"[{idx}/{len(missing_in_sp)}] No Spotify match found for: {title}")

                        pct = int(10 + (idx / len(missing_in_sp)) * 40)
                        self._notify_progress(pct, 100, f"Found Spotify match for {idx}/{len(missing_in_sp)} songs...")
                else:
                    logger.info("No missing tracks to search for Spotify.")

                # Master Spotify mode
                if direction == "master_spotify":
                    existing_uris = [t.get("uri") for t in (self._spotify_tracks or []) if t.get("uri")]
                    seen_uris = set()
                    final_uris = []
                    for u in (existing_uris + resolved_sp_uris):
                        if u and u not in seen_uris:
                            seen_uris.add(u)
                            final_uris.append(u)

                    if not final_uris:
                        raise RuntimeError("No tracks available to build Spotify Master Playlist.")

                    final_total_tracks = len(final_uris)
                    raw_name = new_name.strip()
                    if not raw_name or raw_name == "Master Merged Playlist":
                        pl_title = f"Master Merged Playlist ({len(final_uris)} Songs)"
                    elif not re.search(r"\(\d+\s*songs?\)", raw_name, re.IGNORECASE):
                        pl_title = f"{raw_name} ({len(final_uris)} Songs)"
                    else:
                        pl_title = raw_name

                    final_pl_title = pl_title
                    self._notify_progress(55, 100, f"Creating Master Spotify playlist '{pl_title}'...")
                    target_pid = self.spotify.create_playlist(pl_title, description="Complete Master Merged Playlist combining Spotify and YouTube Music")
                    final_target_pid = target_pid

                    self._notify_progress(60, 100, f"Adding {len(final_uris)} tracks to Master Spotify playlist...")
                    added = self.spotify.add_tracks(
                        target_pid,
                        final_uris,
                        progress_callback=lambda cur, tot, msg: self._notify_progress(
                            int(60 + (cur / tot) * 35), 100, msg
                        )
                    )
                    total_added += added
                    logger.info(f"Successfully created Master Spotify playlist '{pl_title}' ({target_pid}) with {added} songs!")

                else:
                    if not resolved_sp_uris:
                        logger.info("No new tracks to add to Spotify.")
                    else:
                        target_pid = self._spotify_playlist_id
                        if mode == "new":
                            pl_title = new_name.strip() or "Merged Playlist"
                            self._notify_progress(55, 100, f"Creating new Spotify playlist '{pl_title}'...")
                            target_pid = self.spotify.create_playlist(pl_title)

                        final_target_pid = target_pid
                        final_total_tracks = len(resolved_sp_uris)
                        self._notify_progress(60, 100, f"Adding {len(resolved_sp_uris)} tracks to Spotify playlist...")
                        added = self.spotify.add_tracks(
                            target_pid,
                            resolved_sp_uris,
                            progress_callback=lambda cur, tot, msg: self._notify_progress(
                                int(60 + (cur / tot) * 35), 100, msg
                            )
                        )
                        total_added += added
                        logger.info(f"Successfully added {added} songs to Spotify playlist ({target_pid})!")

            self._notify_progress(100, 100, f"Merge completed! Added {total_added} songs.")
            summary = {
                "total_tracks": final_total_tracks or total_added,
                "added_count": total_added,
                "unresolved_count": len(unresolved_tracks),
                "unresolved_tracks": unresolved_tracks,
                "playlist_title": final_pl_title,
                "playlist_id": final_target_pid,
                "direction": direction,
                "destination": "YouTube Music" if "youtube" in direction else "Spotify"
            }
            if self._window:
                summary_json = json.dumps(summary)
                self._window.evaluate_js(f"window.onMergeSuccess({summary_json})")

        except Exception as e:
            logger.error(f"Merge operation failed: {e}", exc_info=True)
            if self._window:
                err_msg = json.dumps(str(e))
                self._window.evaluate_js(f"window.onMergeError({err_msg})")

    def start_direct_transfer(self, sp_in: str, new_name: str):
        """
        Direct 1-click transfer: Converts/transfers an entire Spotify playlist directly
        into a brand-new YouTube Music playlist without requiring an existing YouTube playlist.
        """
        threading.Thread(
            target=self._run_direct_transfer,
            args=(sp_in, new_name),
            daemon=True,
        ).start()

    def _run_direct_transfer(self, sp_in: str, new_name: str):
        sp_in = (sp_in or "").strip()
        try:
            if not self.youtube.is_authenticated():
                raise RuntimeError("Please sign in to YouTube Music before transferring playlists.")

            # Load Spotify tracks
            if self._spotify_tracks and (not sp_in or sp_in == self._spotify_playlist_id or sp_in == self._spotify_source_name):
                sp_tracks = self._spotify_tracks
                pl_name = self._spotify_source_name or "Spotify Playlist"
            elif sp_in:
                self._notify_progress(5, 100, "Loading Spotify tracks...")
                sp_tracks, pl_name = self.spotify.fetch_playlist_tracks(sp_in)
                self._spotify_tracks = sp_tracks
                self._spotify_source_name = pl_name
            else:
                raise RuntimeError("Please provide a Spotify playlist link or import a CSV/JSON file.")

            if not sp_tracks:
                raise RuntimeError("No tracks found in the selected Spotify playlist.")

            logger.info(f"=== Starting Direct Transfer: Spotify '{pl_name}' ({len(sp_tracks)} tracks) -> YouTube Music ===")
            self._notify_progress(10, 100, f"Resolving {len(sp_tracks)} tracks to YouTube Music...")

            resolved_vids = []
            unresolved_tracks = []

            for idx, t in enumerate(sp_tracks, 1):
                title = t.get("name", "")
                artists = t.get("artists", [])
                vid = self.youtube.search_video_id(title, artists)
                if vid:
                    resolved_vids.append(vid)
                    logger.info(f"[{idx}/{len(sp_tracks)}] Found YouTube match for: {title}")
                else:
                    unresolved_tracks.append({
                        "title": title,
                        "artists": ", ".join(artists) if isinstance(artists, list) else str(artists),
                        "platform": "YouTube Music"
                    })
                    logger.warning(f"[{idx}/{len(sp_tracks)}] No YouTube match found for: {title}")

                pct = int(10 + (idx / len(sp_tracks)) * 50)
                self._notify_progress(pct, 100, f"Resolved {idx}/{len(sp_tracks)} tracks...")

            if not resolved_vids:
                raise RuntimeError("Could not resolve any tracks to YouTube Music.")

            raw_name = (new_name or "").strip()
            if not raw_name:
                pl_title = f"{pl_name} ({len(resolved_vids)} Songs)"
            elif not re.search(r"\(\d+\s*songs?\)", raw_name, re.IGNORECASE):
                pl_title = f"{raw_name} ({len(resolved_vids)} Songs)"
            else:
                pl_title = raw_name

            self._notify_progress(65, 100, f"Creating YouTube Music playlist '{pl_title}'...")
            target_pid = self.youtube.create_playlist(
                pl_title,
                description=f"Transferred from Spotify ({pl_name}) via Spotify & YouTube Music Synchronizer"
            )

            self._notify_progress(70, 100, f"Adding {len(resolved_vids)} tracks to YouTube Music playlist...")
            added = self.youtube.add_tracks(
                target_pid,
                resolved_vids,
                progress_callback=lambda cur, tot, msg: self._notify_progress(
                    int(70 + (cur / tot) * 28), 100, f"Added {cur}/{tot} tracks to YouTube Music playlist..."
                )
            )

            self._notify_progress(100, 100, f"Transfer completed! Added {added} songs.")
            summary = {
                "total_tracks": len(resolved_vids),
                "added_count": added,
                "unresolved_count": len(unresolved_tracks),
                "unresolved_tracks": unresolved_tracks,
                "playlist_title": pl_title,
                "playlist_id": target_pid,
                "direction": "direct_transfer",
                "destination": "YouTube Music"
            }
            if self._window:
                summary_json = json.dumps(summary)
                self._window.evaluate_js(f"window.onMergeSuccess({summary_json})")

        except Exception as e:
            logger.error(f"Direct transfer failed: {e}", exc_info=True)
            if self._window:
                err_msg = json.dumps(str(e))
                self._window.evaluate_js(f"window.onMergeError({err_msg})")

    def _notify_progress(self, percent: int, total: int, status_text: str):
        if self._window:
            safe_text = json.dumps(str(status_text))
            self._window.evaluate_js(f"window.onProgressUpdate({percent}, {total}, {safe_text})")

    # -------------------------------------------------------------
    # Logging & System Actions
    # -------------------------------------------------------------
    def get_logs(self) -> List[str]:
        return get_recent_logs(10000)

    def clear_all_logs(self):
        clear_logs()
        return {"status": "ok"}

    def copy_single_log(self, text: str) -> Dict[str, Any]:
        _copy_to_windows_clipboard(text)
        return {"status": "ok"}

    def copy_logs(self):
        logs = get_recent_logs(10000)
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
        width=1080,
        height=820,
        min_size=(850, 650),
        background_color="#0F0F1A"
    )
    api.set_window(window)
    webview.start(debug=False)


if __name__ == "__main__":
    main()
