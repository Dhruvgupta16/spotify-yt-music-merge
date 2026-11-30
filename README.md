# 🎵 Spotify to YouTube Music Syncer

A modern, user-friendly desktop application to merge your Spotify Liked Songs and YouTube Music playlists with smart deduplication, priority ordering, and live real-time logging.

---

## ⚡ 1-Click Launch (Zero DevTools / No Inspect Element / No Headers)

1. Double-click **`SpotifyToYTMusic.exe`** (or run `run.bat`).
2. The app **automatically detects your signed-in YouTube Music session** from your browser in 1 click!
3. Click **"⚡ Build & Sync Merged Playlist (1,863 Tracks)"**.
4. Watch the progress bar as your songs are uploaded in priority batches, and open your playlist with 1 click when finished.

---

## 📋 Real-Time Logging System

Logs are essential for monitoring progress, tracking batch uploads, and debugging issues:
- **File Logs**: Written to `logs/app.log` (automatically rotates up to 5MB with 3 backup files).
- **In-App Console**: Click **"📋 Show Live Logs"** inside the app to view color-coded (`INFO`, `WARNING`, `ERROR`) events live as they happen.
- **Copy Logs**: Use the "Copy Logs" button to copy the entire session history to your clipboard for easy sharing.

---

## 📦 Building the Executable

To recompile the application into a standalone Windows `.exe` at any time:
```bash
build.bat
```
The compiled application will be placed directly in the project root folder as `SpotifyToYTMusic.exe`.

---

## 🏷️ GitHub Releases & Workflow

A GitHub Actions workflow is configured at `.github/workflows/release.yml`.

> [!IMPORTANT]
> **Safety Notice:** Releases are gated and never published automatically. New releases or updates are only published after explicit testing and user permission.
