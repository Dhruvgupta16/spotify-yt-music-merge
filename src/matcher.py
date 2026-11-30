import re
import time
from typing import List, Dict, Any, Tuple, Optional
from ytmusicapi import YTMusic

def clean_title(text: str) -> str:
    """
    Normalizes a song title by removing metadata brackets, features, and non-alphanumeric chars.
    """
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r"\((?:official\s*(?:video|audio|music\s*video|lyric\s*video|visualizer|hd)?|lyrics?|audio|visualizer|hd|4k)\)", "", text)
    text = re.sub(r"\[(?:official\s*(?:video|audio|music\s*video|lyric\s*video|visualizer|hd)?|lyrics?|audio|visualizer|hd|4k)\]", "", text)
    text = re.sub(r"\(feat\.?[^\)]*\)", "", text)
    text = re.sub(r"\[feat\.?[^\]]*\]", "", text)
    text = re.sub(r"\bft\.?[^,\(\)\[\]]+", "", text)
    text = re.sub(r"\bfeat\.?[^,\(\)\[\]]+", "", text)
    text = re.sub(r"\((?:remastered|deluxe|bonus|anniversary|live)[^\)]*\)", "", text)
    text = re.sub(r"\[(?:remastered|deluxe|bonus|anniversary|live)[^\]]*\]", "", text)
    text = re.sub(r"-\s*(?:remastered|deluxe|live).*", "", text)
    text = re.sub(r"\b(?:video|mv|ost)\b", "", text)
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())

def deduplicate_tracks(yt_tracks: List[Dict[str, Any]], spotify_tracks: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Compares Spotify tracks against YouTube tracks.
    Returns (matched_duplicates, new_spotify_tracks).
    """
    yt_title_set = set()
    yt_pair_set = set()

    for t in yt_tracks:
        title_norm = clean_title(t.get("title", ""))
        if title_norm:
            yt_title_set.add(title_norm)
            for a in t.get("artists", []):
                a_norm = clean_title(a.get("name", ""))
                if a_norm:
                    yt_pair_set.add((title_norm, a_norm))

    matched = []
    to_add = []
    seen_in_to_add = set()

    for st in spotify_tracks:
        s_title_norm = clean_title(st.get("name", ""))
        s_artists_norm = [clean_title(a) for a in st.get("artists", []) if clean_title(a)]

        is_match = False
        for a_norm in s_artists_norm:
            if (s_title_norm, a_norm) in yt_pair_set:
                is_match = True
                break

        if not is_match and s_title_norm and s_title_norm in yt_title_set and len(s_title_norm) > 4:
            is_match = True

        if is_match:
            matched.append(st)
        else:
            key = (s_title_norm, tuple(s_artists_norm))
            if key not in seen_in_to_add:
                seen_in_to_add.add(key)
                to_add.append(st)

    return matched, to_add

def resolve_tracks_to_video_ids(tracks_to_resolve: List[Dict[str, Any]], yt_client: Optional[YTMusic] = None, progress_cb=None) -> List[Dict[str, Any]]:
    """
    Searches YouTube Music for matching video IDs for new tracks.
    """
    if yt_client is None:
        yt_client = YTMusic()

    resolved = []
    for idx, track in enumerate(tracks_to_resolve, 1):
        name = track.get("name", "")
        artists = track.get("artists", [])
        query = f"{name} {' '.join(artists[:2])}".strip()

        video_id = None
        matched_title = name

        try:
            results = yt_client.search(query, filter="songs")
            if not results:
                results = yt_client.search(query)

            if results:
                first = results[0]
                video_id = first.get("videoId")
                matched_title = first.get("title", name)
        except Exception:
            time.sleep(1)

        if video_id:
            resolved.append({
                "videoId": video_id,
                "title": matched_title,
                "artists": artists,
                "source": "spotify"
            })

        if progress_cb:
            progress_cb(idx, len(tracks_to_resolve), name)

        time.sleep(0.1)

    return resolved
