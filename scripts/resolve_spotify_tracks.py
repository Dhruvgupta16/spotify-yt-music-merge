import json
import os
import time
from ytmusicapi import YTMusic

DIR = r"C:\Users\dhruv\OneDrive\Desktop\Some things\personal projects\spotify to yt"
PLAN_PATH = os.path.join(DIR, "merged_plan.json")
RESOLVED_PATH = os.path.join(DIR, "final_playlist_tracks.json")

def main():
    with open(PLAN_PATH, "r", encoding="utf-8") as f:
        plan = json.load(f)

    yt_tracks = plan.get("yt_tracks", [])
    spotify_to_add = plan.get("spotify_to_add", [])

    print(f"Original YT tracks: {len(yt_tracks)}")
    print(f"Spotify tracks to resolve: {len(spotify_to_add)}")

    yt = YTMusic()
    resolved_spotify = []
    unresolved_spotify = []

    for i, track in enumerate(spotify_to_add, 1):
        name = track.get("name", "")
        artists = track.get("artists", [])
        artist_str = " ".join(artists[:2])
        query = f"{name} {artist_str}".strip()

        video_id = None
        matched_title = ""
        matched_artists = []

        try:
            # 1. Search with songs filter
            results = yt.search(query, filter="songs")
            if not results:
                # 2. Fallback to general search
                results = yt.search(query)

            if results:
                first = results[0]
                video_id = first.get("videoId")
                matched_title = first.get("title", "")
                matched_artists = [a.get("name", "") for a in first.get("artists", [])]
        except Exception as e:
            print(f"[{i}/{len(spotify_to_add)}] Error searching '{query}': {e}")
            time.sleep(1)

        if video_id:
            resolved_track = {
                "spotify_name": name,
                "spotify_artists": artists,
                "videoId": video_id,
                "matched_title": matched_title,
                "matched_artists": matched_artists,
                "source": "spotify"
            }
            resolved_spotify.append(resolved_track)
            print(f"[{i}/{len(spotify_to_add)}] Matched: {name} -> {matched_title} ({video_id})")
        else:
            unresolved_spotify.append(track)
            print(f"[{i}/{len(spotify_to_add)}] NOT FOUND: {query}")

        time.sleep(0.15)

    print("\n--- Resolution Results ---")
    print(f"Total to resolve: {len(spotify_to_add)}")
    print(f"Successfully resolved: {len(resolved_spotify)}")
    print(f"Failed to resolve: {len(unresolved_spotify)}")

    # Combine: First YT tracks (exact order), then resolved Spotify tracks
    final_tracks = []
    for t in yt_tracks:
        vid = t.get("videoId")
        if vid:
            final_tracks.append({
                "videoId": vid,
                "title": t.get("title"),
                "artists": [a.get("name") for a in t.get("artists", []) if a.get("name")],
                "source": "yt_music"
            })

    for t in resolved_spotify:
        final_tracks.append({
            "videoId": t["videoId"],
            "title": t["matched_title"],
            "artists": t["matched_artists"],
            "source": "spotify_liked"
        })

    print(f"Final ordered track count: {len(final_tracks)} (Original YT: {len(yt_tracks)} + Added Spotify: {len(resolved_spotify)})")

    out_data = {
        "summary": {
            "original_yt_count": len(yt_tracks),
            "added_spotify_count": len(resolved_spotify),
            "unresolved_spotify_count": len(unresolved_spotify),
            "total_final_count": len(final_tracks)
        },
        "final_ordered_tracks": final_tracks,
        "unresolved_tracks": unresolved_spotify
    }

    with open(RESOLVED_PATH, "w", encoding="utf-8") as f:
        json.dump(out_data, f, ensure_ascii=False, indent=2)

    print(f"Saved complete resolved list to {RESOLVED_PATH}")

if __name__ == "__main__":
    main()
