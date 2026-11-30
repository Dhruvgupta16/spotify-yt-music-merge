# 🎵 Spotify to YouTube Music Syncer & App Architecture

A zero-friction, user-friendly desktop application to merge your Spotify Liked Songs and YouTube Music playlists with smart deduplication and custom priority ordering.

---

## ⚡ 1-Click Launch (Zero DevTools / No Inspect Element)

To run the app right now:
1. Double-click **`run.bat`** (or execute `python app.py` from this folder).
2. A desktop window will open displaying your prepared track statistics:
   - **1,697 tracks** preserved from your existing YouTube playlist.
   - **1,671 Spotify Liked songs** analyzed.
   - **1,489 duplicate songs** skipped.
   - **181 new tracks** resolved to YouTube video IDs.
   - **1,863 total songs** in the final merged playlist.
3. Click **"Sign In with YouTube"**:
   - The app navigates directly to YouTube Music inside the window.
   - Simply sign in to your Google Account.
   - The app **automatically detects your login session** in the background, securely saves your credentials, and returns to the dashboard.
4. Click **"Build & Sync Merged Playlist"**:
   - Watch the real-time progress bar as it batches and uploads all 1,863 songs in priority order.
   - Once complete, click the direct link to open your new playlist on YouTube Music!

---

## 🚀 Releasing This as a Public App (Production Roadmap)

If you plan to publish this software as a commercial or open-source product for end users, here is how the production architecture should be designed:

### Architecture A: Standalone Desktop App (Windows / macOS / Linux)
- **Engine**: Python + `pywebview` (Edge WebView2 on Windows, WebKit on macOS) or **Tauri / Electron**.
- **Packaging into a `.exe` (Zero Python needed for users)**:
  ```bash
  pip install pyinstaller
  pyinstaller --noconsole --onefile --icon=icon.ico app.py
  ```
  This packages the entire Python runtime, dependencies, and GUI into a single standalone `.exe` file that users can double-click and run immediately without installing Python.
- **In-App Spotify Connection**:
  Instead of asking users for a CSV export, integrate Spotify OAuth 2.0:
  ```python
  # Using spotipy
  import spotipy
  from spotipy.oauth2 import SpotifyOAuth

  sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
      client_id="YOUR_SPOTIFY_CLIENT_ID",
      client_secret="YOUR_SPOTIFY_CLIENT_SECRET",
      redirect_uri="http://localhost:8888/callback",
      scope="user-library-read playlist-read-private"
  ))
  # Pulls liked songs directly from Spotify API
  results = sp.current_user_saved_tracks(limit=50)
  ```

---

### Architecture B: Web SaaS (e.g. TuneMyMusic / Soundiiz style)
If you deploy this as a website (React/Next.js frontend + FastAPI/Node backend):
1. **Google OAuth 2.0**:
   - Register a project on [Google Cloud Console](https://console.cloud.google.com).
   - Add the YouTube Data API v3.
   - Provide a standard "Sign in with Google" button with OAuth scope:
     `https://www.googleapis.com/auth/youtube`
   - User grants permission in 1 click; your backend stores the `refresh_token`.
2. **Spotify OAuth 2.0**:
   - Provide a "Connect Spotify" button with scope `user-library-read`.
3. **Server-Side Queue (Celery / BullMQ / Redis)**:
   - When a user clicks "Sync", a background worker fetches both libraries, runs the deduplication algorithm, and syncs the playlist asynchronously.
