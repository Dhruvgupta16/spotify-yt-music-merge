import csv
import json
import os
import re

DIR = r"C:\Users\dhruv\OneDrive\Desktop\Some things\personal projects\spotify to yt"
YT_JSON = os.path.join(DIR, "yt_tracks.json")
SPOTIFY_CSV = os.path.join(DIR, "Liked_Songs.csv")
OUTPUT_PLAN = os.path.join(DIR, "merged_plan.json")
OUTPUT_NEW_CSV = os.path.join(DIR, "spotify_tracks_to_add.csv")

def clean_text(text):
    if not text:
        return ""
    text = text.lower()
    # Remove content inside brackets / parentheses that usually indicate video/audio metadata
    text = re.sub(r"\((?:official\s*(?:video|audio|music\s*video|lyric\s*video|visualizer|hd)?|lyrics?|audio|visualizer|hd|4k)\)", "", text)
    text = re.sub(r"\[(?:official\s*(?:video|audio|music\s*video|lyric\s*video|visualizer|hd)?|lyrics?|audio|visualizer|hd|4k)\]", "", text)
    # Remove feat / ft
    text = re.sub(r"\(feat\.?[^\)]*\)", "", text)
    text = re.sub(r"\[feat\.?[^\]]*\]", "", text)
    text = re.sub(r"\bft\.?[^,\(\)\[\]]+", "", text)
    text = re.sub(r"\bfeat\.?[^,\(\)\[\]]+", "", text)
    # Remove remastered / deluxe / anniversary mentions
    text = re.sub(r"\((?:remastered|deluxe|bonus|anniversary|live)[^\)]*\)", "", text)
    text = re.sub(r"\[(?:remastered|deluxe|bonus|anniversary|live)[^\]]*\]", "", text)
    text = re.sub(r"-\s*(?:remastered|deluxe|live).*", "", text)
    # Remove common video words
    text = re.sub(r"\b(?:video|mv|ost|mv\b)\b", "", text)
    # Remove punctuation except letters and numbers
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())

def main():
    print(f"Loading YT tracks from {YT_JSON}...")
    with open(YT_JSON, "r", encoding="utf-8") as f:
        yt_tracks = json.load(f)
    print(f"Loaded {len(yt_tracks)} YT tracks.")

    # Build lookup index
    # We index by normalized title, and normalized (title, artist)
    yt_title_set = set()
    yt_title_artist_set = set()

    for idx, t in enumerate(yt_tracks):
        title = t.get("title", "")
        norm_title = clean_text(title)
        if norm_title:
            yt_title_set.add(norm_title)
            # Artists
            for a in t.get("artists", []):
                a_name = clean_text(a.get("name", ""))
                if a_name:
                    yt_title_artist_set.add((norm_title, a_name))

    print(f"Unique YT normalized titles: {len(yt_title_set)}")

    # Load Spotify Liked Songs
    spotify_tracks = []
    with open(SPOTIFY_CSV, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            spotify_tracks.append({
                "name": row.get("Track Name", "").strip(),
                "artists": [a.strip() for a in row.get("Artist Name(s)", "").replace(";", ",").split(",") if a.strip()],
                "album": row.get("Album Name", "").strip(),
                "isrc": row.get("ISRC", "").strip(),
                "uri": row.get("Track URI", "").strip(),
                "duration_ms": row.get("Duration (ms)", "").strip(),
            })

    print(f"Loaded {len(spotify_tracks)} Spotify Liked tracks.")

    matched = []
    to_add = []
    seen_in_to_add = set()

    for st in spotify_tracks:
        s_title_norm = clean_text(st["name"])
        s_artists_norm = [clean_text(a) for a in st["artists"] if clean_text(a)]

        is_match = False
        matched_reason = ""

        # Strategy 1: Title + any artist matches
        for a_norm in s_artists_norm:
            if (s_title_norm, a_norm) in yt_title_artist_set:
                is_match = True
                matched_reason = f"Title + Artist match ({a_norm})"
                break

        # Strategy 2: Exact normalized title match if title is fairly descriptive (e.g. > 4 chars)
        if not is_match and s_title_norm and s_title_norm in yt_title_set and len(s_title_norm) > 4:
            is_match = True
            matched_reason = "Title exact match"

        # Strategy 3: Substring match for Japanese / non-Latin titles (which often don't have spaces or match directly)
        if not is_match and s_title_norm:
            for yt_title in yt_title_set:
                if s_title_norm == yt_title or (len(s_title_norm) > 6 and s_title_norm in yt_title):
                    is_match = True
                    matched_reason = f"Title containment match: {yt_title}"
                    break

        if is_match:
            matched.append({
                "spotify_track": st,
                "reason": matched_reason
            })
        else:
            # Check if we already queued this song from Spotify
            key = (s_title_norm, tuple(s_artists_norm))
            if key not in seen_in_to_add:
                seen_in_to_add.add(key)
                to_add.append(st)

    print("\n--- Summary ---")
    print(f"Total YT Music Tracks (Preserved in exact order): {len(yt_tracks)}")
    print(f"Total Spotify Liked Tracks: {len(spotify_tracks)}")
    print(f"Spotify Tracks already present in YT Music: {len(matched)}")
    print(f"New Spotify Tracks to be appended: {len(to_add)}")
    print(f"Total Combined Playlist Size: {len(yt_tracks) + len(to_add)}")

    # Save to merged_plan.json
    plan = {
        "yt_tracks_count": len(yt_tracks),
        "spotify_liked_count": len(spotify_tracks),
        "matched_count": len(matched),
        "to_add_count": len(to_add),
        "total_final_count": len(yt_tracks) + len(to_add),
        "yt_tracks": yt_tracks,
        "spotify_to_add": to_add,
        "matched": matched
    }
    with open(OUTPUT_PLAN, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
    print(f"Saved full merge plan to {OUTPUT_PLAN}")

    # Save CSV of tracks to add for inspection
    with open(OUTPUT_NEW_CSV, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Track Name", "Artists", "Album", "ISRC", "Spotify URI"])
        for item in to_add:
            writer.writerow([item["name"], ", ".join(item["artists"]), item["album"], item["isrc"], item["uri"]])
    print(f"Saved tracks to add to {OUTPUT_NEW_CSV}")

if __name__ == "__main__":
    main()
