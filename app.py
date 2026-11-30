import os
import sys
import json
import time
import threading
import webview
from ytmusicapi import YTMusic

from src.auth import cookies_to_headers, save_headers, load_headers
from src.syncer import create_and_populate_playlist
from src.ui import DASHBOARD_HTML

DIR = os.path.dirname(os.path.abspath(__file__))
BROWSER_JSON = os.path.join(DIR, "browser.json")
TRACKS_JSON = os.path.join(DIR, "final_playlist_tracks.json")

class SyncAppApi:
    def __init__(self, window):
        self.window = window
        self.checking_auth = False
        self.authenticated = False
        self.check_existing_auth()

    def check_existing_auth(self):
        headers = load_headers(BROWSER_JSON)
        if headers:
            try:
                YTMusic(headers)
                self.authenticated = True
            except Exception:
                self.authenticated = False

    def get_stats(self):
        if os.path.exists(TRACKS_JSON):
            try:
                with open(TRACKS_JSON, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return {
                    "authenticated": self.authenticated,
                    "summary": data.get("summary", {}),
                    "total": len(data.get("final_ordered_tracks", []))
                }
            except Exception:
                pass
        return {"authenticated": self.authenticated, "summary": {}, "total": 0}

    def start_login(self):
        self.window.load_url("https://music.youtube.com")
        self.checking_auth = True
        threading.Thread(target=self._monitor_auth, daemon=True).start()
        return {"status": "login_started"}

    def _monitor_auth(self):
        while self.checking_auth:
            time.sleep(1.5)
            try:
                cookies = self.window.get_cookies()
                headers = cookies_to_headers(cookies)
                if headers:
                    save_headers(headers, BROWSER_JSON)
                    self.authenticated = True
                    self.checking_auth = False
                    self.window.load_html(DASHBOARD_HTML)
                    break
            except Exception:
                pass

    def start_sync(self, playlist_name, privacy):
        threading.Thread(target=self._run_sync, args=(playlist_name, privacy), daemon=True).start()
        return {"status": "sync_started"}

    def _run_sync(self, playlist_name, privacy):
        try:
            if not os.path.exists(BROWSER_JSON):
                self._update_progress(0, "Error: Not signed in.", error=True)
                return

            yt = YTMusic(BROWSER_JSON)

            with open(TRACKS_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)

            tracks = data.get("final_ordered_tracks", [])
            video_ids = [t["videoId"] for t in tracks if t.get("videoId")]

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
            self._update_progress(100, "Completed!", completed=True, playlist_url=playlist_url)

        except Exception as e:
            self._update_progress(0, f"Error: {str(e)}", error=True)

    def _update_progress(self, pct, status_text, completed=False, error=False, playlist_url=""):
        js = f"window.updateProgress({pct}, '{status_text}', {str(completed).lower()}, {str(error).lower()}, '{playlist_url}');"
        self.window.evaluate_js(js)

def main():
    window = webview.create_window(
        title="Spotify to YouTube Music Syncer",
        html=DASHBOARD_HTML,
        width=740,
        height=720,
        resizable=True
    )
    api = SyncAppApi(window)
    window.js_api = api
    webview.start(debug=False)

if __name__ == "__main__":
    main()
