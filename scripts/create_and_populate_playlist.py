import json
import os
import time
from ytmusicapi import YTMusic
from ytmusicapi.auth.browser import setup_browser

DIR = r"C:\Users\dhruv\OneDrive\Desktop\Some things\personal projects\spotify to yt"
HEADERS_FILE = os.path.join(DIR, "headers.txt")
BROWSER_JSON = os.path.join(DIR, "browser.json")
TRACKS_JSON = os.path.join(DIR, "final_playlist_tracks.json")

def prepare_auth():
    if not os.path.exists(HEADERS_FILE):
        print(f"Error: {HEADERS_FILE} not found. Please paste your request headers into it.")
        return False
    
    with open(HEADERS_FILE, "r", encoding="utf-8") as f:
        raw_headers = f.read().strip()
    
    if not raw_headers:
        print(f"Error: {HEADERS_FILE} is empty.")
        return False

    try:
        setup_browser(filepath=BROWSER_JSON, headers_raw=raw_headers)
        print(f"Successfully generated authentication config at {BROWSER_JSON}!")
        return True
    except Exception as e:
        print(f"Failed to parse headers: {e}")
        return False

def build_playlist(playlist_name="Master Library (YT + Spotify)", privacy="UNLISTED"):
    if not os.path.exists(BROWSER_JSON):
        if not prepare_auth():
            return

    yt = YTMusic(BROWSER_JSON)

    with open(TRACKS_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    all_tracks = data.get("final_ordered_tracks", [])
    all_video_ids = [t["videoId"] for t in all_tracks if t.get("videoId")]

    print(f"Total video IDs to add: {len(all_video_ids)}")
    print(f"Creating new playlist '{playlist_name}' ({privacy})...")

    # Step 1: Create playlist with first batch (e.g. 50 songs)
    batch_size = 50
    first_batch = all_video_ids[:batch_size]
    remaining_ids = all_video_ids[batch_size:]

    description = f"Merged playlist generated from original YT playlist (1,697 tracks) + Spotify Liked Songs (181 tracks). Total: {len(all_video_ids)} tracks."
    playlist_id = yt.create_playlist(playlist_name, description, privacy_status=privacy, video_ids=first_batch)
    print(f"Playlist created successfully! ID: {playlist_id}")
    print(f"URL: https://music.youtube.com/playlist?list={playlist_id}")

    # Step 2: Add remaining tracks in batches
    for i in range(0, len(remaining_ids), batch_size):
        chunk = remaining_ids[i:i + batch_size]
        current_num = batch_size + i + len(chunk)
        print(f"Adding tracks {batch_size + i + 1} to {current_num} of {len(all_video_ids)}...")
        try:
            yt.add_playlist_items(playlist_id, chunk, duplicates=True)
        except Exception as e:
            print(f"Warning on batch {i}: {e}. Retrying in 2 seconds...")
            time.sleep(2)
            yt.add_playlist_items(playlist_id, chunk, duplicates=True)
        time.sleep(0.5)

    print("\n--- ALL DONE! ---")
    print(f"New playlist is live with all {len(all_video_ids)} tracks in order!")
    print(f"Link: https://music.youtube.com/playlist?list={playlist_id}")

if __name__ == "__main__":
    import sys
    name = sys.argv[1] if len(sys.argv) > 1 else "Master Library (YT + Spotify)"
    build_playlist(playlist_name=name)
