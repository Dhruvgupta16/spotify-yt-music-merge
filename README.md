<div align="center">
  <img src="assets/logo.png" width="130" alt="Spotify to YouTube Music Synchronizer Logo" style="border-radius: 50%;">
  
  # Spotify ⇄ YouTube Music Synchronizer
  
  **A lightning-fast, privacy-first desktop application to transfer, compare, deduplicate, and master-merge your Spotify and YouTube Music playlists.**

  [![Release](https://img.shields.io/badge/release-v1.0.0-1db954?style=for-the-badge&logo=github)](https://github.com/Dhruvgupta16/spotify-yt-music-merge/releases)
  [![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078d4?style=for-the-badge&logo=windows)](https://github.com/Dhruvgupta16/spotify-yt-music-merge/releases)
  [![Safety](https://img.shields.io/badge/safety-100%25%20Non--Destructive-10b981?style=for-the-badge&logo=shield)](https://github.com/Dhruvgupta16/spotify-yt-music-merge)
  [![License](https://img.shields.io/badge/license-MIT-purple?style=for-the-badge)](LICENSE)

</div>

---

## 💡 Why This Tool Exists

Most commercial playlist transfer tools (like Soundiiz or TuneMyMusic):
- 🚫 **Lock you behind paywalls** if your playlist has more than 500 songs.
- 🚫 **Charge recurring monthly subscriptions** just to sync your music.
- 🚫 **Upload your account credentials and personal tokens** to third-party cloud servers.
- 🚫 **Crash or timeout** on large playlists (1,500+ songs).

**Spotify ⇄ YouTube Music Synchronizer** runs **100% locally on your computer**:
- 🟢 **Completely Free & Open Source:** No song limits, no paywalls, no subscriptions.
- 🟢 **Strict Non-Destructive Mode:** It **never** deletes, overwrites, or removes your existing songs or playlists.
- 🟢 **Blazing Fast Local Engine:** Bidirectionally matches 2,000+ songs in **under 0.2 seconds** using multi-variant fuzzy hash indexing.
- 🟢 **Tested on Huge Libraries:** Battle-tested on playlists with over 1,700+ songs without crashing or freezing.

---

## ✨ Key Features

### 🚀 1. Direct Transfer (Spotify → YouTube Music)
Have a Spotify playlist or your Liked Songs and want to recreate it on YouTube Music from scratch?
- Select your Spotify CSV export or link.
- Click **"Transfer Directly to YouTube Music"**.
- The app automatically creates a brand-new playlist on YouTube Music and populates all matched songs in batch uploads with live progress.

### 🔍 2. Bidirectional Playlist Comparison
Compare any Spotify playlist against any YouTube Music playlist:
- Instantly see exact metrics: **In Both**, **Missing in YouTube Music**, and **Missing in Spotify**.
- Smart matcher handles variations like `(feat. ...)`, `[Official Video]`, `(Inst.)`, `- Instrumental`, `(Slowed + Reverb)`, and bilingual/hyphenated track titles (e.g. `うっせぇわ - Usseewa`).
- **Set-Containment Guarantee:** Eliminates false-positive missing reports caused by duplicate tracks.

### 👑 3. Master Merged Playlist
Want one ultimate playlist that contains **all songs from both platforms combined**?
- Combines your existing YouTube tracks with all missing Spotify songs.
- Deduplicates identical entries.
- Automatically creates a playlist named with the exact count (e.g., `Master Merged Playlist (1,805 Songs)`).

### 📋 4. Post-Merge Unmerged Songs Report
At the end of any merge or direct transfer:
- Shows total tracks added and playlist destination.
- If any tracks could not be resolved on the destination catalog (e.g. regional licensing restrictions), an inspectable list displays their title and artist with a **1-click Copy Unmatched List** button.

### 💻 5. Real-Time Activity Console
- Displays live, color-coded audit logs (`INFO`, `WARN`, `ERROR`) with millisecond timestamps.
- High capacity buffer retaining up to **10,000 entries** (never cuts off).
- Hover over any log row to copy it directly, or click **"Copy All"** to share logs for debugging.

---

## ⚡ Quick Start for Beginners

### Step 1: Download & Launch
1. Download the latest standalone **`SpotifyToYTMusic-v1.0.0-windows-x64.zip`** from the [Releases](https://github.com/Dhruvgupta16/spotify-yt-music-merge/releases) page.
2. Extract the ZIP file anywhere on your computer.
3. Double-click **`SpotifyToYTMusic.exe`**. *(No Python, node, or command line required!)*

### Step 2: Sign In to YouTube Music
1. In the top bar, click the red **Sign In** button next to YouTube Music.
2. A secure popup opens to YouTube Music. Log into your Google account.
3. Once logged in, the window closes automatically, and the top bar will display your actual account name and channel handle (e.g., `Dhruv Gupta (@dhruvgupta)`).

### Step 3: Choose Your Workflow
* **Option A (Direct Transfer):** Click **Import CSV / JSON**, select your exported Spotify file, and click **Transfer Directly to YouTube Music**.
* **Option B (Compare & Merge):** Click **Compare & Master Merge**, enter your YouTube Music playlist link, compare the playlists, and execute your preferred merge action.

---

## 📂 Exporting Spotify Playlists with Exportify (Recommended)

Because Spotify's automated API heavily restricts bulk access to personal "Liked Songs", the fastest, most reliable way to sync your music is using **Exportify**:

1. Open **[https://exportify.net](https://exportify.net)** in your web browser.
2. Click **"Get Started"** and authorize with your Spotify account.
3. You will see a list of all your playlists and your **"Liked Songs"**.
4. Click the **Export** button next to your playlist to download `Liked_Songs.csv` (or `<Playlist_Name>.csv`).
5. In **Spotify ⇄ YouTube Music Synchronizer**, click **"Import CSV / JSON"** and choose your downloaded file.
6. All your songs (even 2,000+) load instantly in **0.05 seconds** with 100% complete metadata!

---

> [!NOTE]
> ### ⚠️ Direct Spotify Web Sign-In Notice (Beta)
> An in-app "Sign In" button is provided for Spotify, but please note that direct in-app login is currently in **Beta**:
> - Spotify employs aggressive bot detection (Cloudflare / Arkose Labs) that frequently blocks embedded webviews with: *"Oops! Something went wrong, please try again or check out our help area"*.
> - If your Spotify account was registered via Google OAuth (*"Continue with Google"*), entering your email into the standard password box triggers this block.
> - **Recommendation:** Use the [Exportify](#-exporting-spotify-playlists-with-exportify-recommended) CSV export method above. It is 100% free, takes 5 seconds, avoids all login hurdles, and gives you an offline backup of your music library.

---

## 🛠️ Building from Source

If you want to run or compile the project from source:

### Prerequisites
- Python 3.10 or 3.11
- Microsoft Edge WebView2 (pre-installed on Windows 10 / 11)

### Setup & Run
```bash
# Clone the repository
git clone https://github.com/Dhruvgupta16/spotify-yt-music-merge.git
cd spotify-yt-music-merge

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

### Compile Standalone Executable
```bash
# Builds the standalone distribution and root launcher with custom icon
build.bat
```
The compiled binary will be placed at `SpotifyToYTMusic.exe`.

---

## 🔒 Privacy & Safety Guarantee

- **No Remote Servers:** All matching and API communications occur directly between your computer and the official music service endpoints.
- **Strict Non-Destructive Mode:** The app only calls playlist creation and track append endpoints. It contains **zero** delete or overwrite routines.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
