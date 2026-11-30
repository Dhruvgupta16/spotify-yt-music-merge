import os
import sys
import argparse
import json
from ytmusicapi import YTMusic
from src.logger import setup_logger, get_logger
from src.extractor import fetch_youtube_playlist, load_spotify_csv
from src.matcher import deduplicate_tracks, resolve_tracks_to_video_ids
from src.syncer import create_and_populate_playlist

logger = setup_logger()

def main():
    parser = argparse.ArgumentParser(description="Merge YouTube Music and Spotify Liked Songs with priority deduplication.")
    parser.add_argument("--yt-playlist", required=True, help="YouTube playlist ID or URL to prioritize")
    parser.add_argument("--spotify-csv", required=True, help="Path to exported Spotify Liked Songs CSV")
    parser.add_argument("--name", default="Master Library (YT + Spotify)", help="Name for new playlist")
    parser.add_argument("--privacy", default="UNLISTED", choices=["PUBLIC", "UNLISTED", "PRIVATE"], help="Playlist privacy")
    parser.add_argument("--auth", default="browser.json", help="Path to ytmusicapi browser.json auth file")

    args = parser.parse_args()

    logger.info("=== Starting CLI Syncer ===")
    playlist_id = args.yt_playlist
    if "list=" in playlist_id:
        playlist_id = playlist_id.split("list=")[1].split("&")[0]

    logger.info(f"Fetching YouTube playlist: {playlist_id}")
    yt_tracks = fetch_youtube_playlist(playlist_id)
    logger.info(f"Found {len(yt_tracks)} tracks in YouTube playlist.")

    logger.info(f"Loading Spotify CSV from {args.spotify_csv}...")
    spotify_tracks = load_spotify_csv(args.spotify_csv)
    logger.info(f"Loaded {len(spotify_tracks)} Spotify tracks.")

    logger.info("Deduplicating tracks...")
    matched, to_add = deduplicate_tracks(yt_tracks, spotify_tracks)
    logger.info(f"Duplicates identified: {len(matched)}")
    logger.info(f"New unique Spotify tracks to add: {len(to_add)}")

    yt_client = YTMusic(args.auth) if os.path.exists(args.auth) else YTMusic()

    logger.info(f"Resolving {len(to_add)} tracks to YouTube Music video IDs...")
    resolved_spotify = resolve_tracks_to_video_ids(to_add, yt_client=yt_client)

    all_video_ids = [t["videoId"] for t in yt_tracks if t.get("videoId")]
    all_video_ids.extend([t["videoId"] for t in resolved_spotify if t.get("videoId")])

    logger.info(f"Total video IDs to sync: {len(all_video_ids)}")

    if not os.path.exists(args.auth):
        err = f"Auth file '{args.auth}' not found. Please provide valid credentials to create the playlist."
        logger.error(err)
        print(err)
        sys.exit(1)

    auth_client = YTMusic(args.auth)
    created_id = create_and_populate_playlist(
        auth_client,
        args.name,
        args.privacy,
        all_video_ids,
        progress_callback=lambda curr, total, msg: print(f"[{curr}/{total}] {msg}")
    )

    logger.info(f"Done! Playlist created: https://music.youtube.com/playlist?list={created_id}")
    print(f"\nDone! Playlist created: https://music.youtube.com/playlist?list={created_id}")

if __name__ == "__main__":
    main()
