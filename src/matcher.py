import re
import time
from typing import List, Dict, Any, Tuple, Optional, Set
from difflib import SequenceMatcher
from ytmusicapi import YTMusic
from src.logger import get_logger

logger = get_logger()


def clean_title(text: str) -> str:
    """
    Normalizes a song title by removing metadata brackets, features, and non-alphanumeric chars.
    Handles (with ...), (feat ...), [official ...], and remaster tags.
    """
    if not text:
        return ""
    text = text.lower()

    # Strip (with ...), (feat ...), (featuring ...), (prod. by ...), [with ...]
    text = re.sub(r"[\(\[](?:with|feat\.?|featuring|prod\.?\s*by)[^\)\]]*[\)\]]", "", text)

    # Strip (official ...), [official ...], lyrics, audio, visualizer, video
    text = re.sub(
        r"[\(\[](?:official\s*(?:video|audio|music\s*video|lyric\s*video|visualizer|hd)?|lyrics?|audio|visualizer|hd|4k|mv|ost)[\)\]]",
        "",
        text
    )

    # Strip (remastered ...), [remastered ...], - remastered
    text = re.sub(
        r"[\(\[](?:remastered|remaster|deluxe|bonus|anniversary|live|radio\s*edit|slowed|reverb)[^\)\]]*[\)\]]",
        "",
        text
    )
    text = re.sub(r"-\s*(?:remastered|remaster|deluxe|live|radio\s*edit).*", "", text)
    text = re.sub(r"\b(?:video|mv|ost|audio)\b", "", text)

    # Non-alphanumeric to spaces
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


def extract_artists_set(raw_artists: Any) -> Set[str]:
    """Extracts a set of normalized artist names from strings, lists, or dicts."""
    if not raw_artists:
        return set()

    names = []
    if isinstance(raw_artists, list):
        for a in raw_artists:
            if isinstance(a, dict):
                names.append(a.get("name", ""))
            else:
                names.append(str(a))
    elif isinstance(raw_artists, str):
        names.append(raw_artists)

    res = set()
    for n in names:
        # Split on commas, &, x, feat., with, slashes, semicolons
        parts = re.split(r",|\s*&\s*|\s*;\s*|\s*/\s*|\s+feat\.?\s+|\s+with\s+|\s+x\s+", n, flags=re.IGNORECASE)
        for p in parts:
            cleaned = clean_title(p)
            if cleaned and len(cleaned) > 1:
                res.add(cleaned)
    return res


def is_track_match(t1_name: str, t1_artists: Any, t2_name: str, t2_artists: Any) -> bool:
    """
    Determines if two tracks from different services refer to the same song.
    Handles variations like 'STAY (with Justin Bieber)' vs 'STAY'.
    """
    c1 = clean_title(t1_name)
    c2 = clean_title(t2_name)
    if not c1 or not c2:
        return False

    a1 = extract_artists_set(t1_artists)
    a2 = extract_artists_set(t2_artists)
    common_artists = a1.intersection(a2)

    # 1. Exact clean title match
    if c1 == c2:
        # If artists match, or neither has artists, or title is distinct enough (>= 4 chars)
        if common_artists or not a1 or not a2 or len(c1) >= 4:
            return True

    # 2. Substring or fuzzy title match when primary artists overlap
    if common_artists:
        if c1 in c2 or c2 in c1:
            return True
        if SequenceMatcher(None, c1, c2).ratio() >= 0.80:
            return True

    return False


def deduplicate_tracks(yt_tracks: List[Dict[str, Any]], spotify_tracks: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Compares Spotify tracks against YouTube tracks.
    Returns (matched_in_both, missing_in_yt).
    """
    matched = []
    missing_in_yt = []

    for st in spotify_tracks:
        s_title = st.get("name", "")
        s_artists = st.get("artists", [])

        found = False
        for yt in yt_tracks:
            y_title = yt.get("title", "")
            y_artists = yt.get("artists", [])
            if is_track_match(s_title, s_artists, y_title, y_artists):
                found = True
                break

        if found:
            matched.append(st)
        else:
            missing_in_yt.append(st)

    return matched, missing_in_yt


def compare_playlists(
    spotify_tracks: List[Dict[str, Any]],
    yt_tracks: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Bidirectionally compares a Spotify playlist and a YouTube Music playlist.
    Uses smart normalization so titles with '(with Justin Bieber)' correctly match.
    """
    matched_both, only_in_spotify = deduplicate_tracks(yt_tracks, spotify_tracks)

    # Now find tracks in YT that are missing from Spotify
    only_in_yt = []
    for yt in yt_tracks:
        y_title = yt.get("title", "")
        y_artists = yt.get("artists", [])

        found = False
        for st in spotify_tracks:
            s_title = st.get("name", "")
            s_artists = st.get("artists", [])
            if is_track_match(s_title, s_artists, y_title, y_artists):
                found = True
                break

        if not found:
            only_in_yt.append(yt)

    return {
        "spotify_count": len(spotify_tracks),
        "yt_count": len(yt_tracks),
        "both_count": len(matched_both),
        "only_in_spotify": only_in_spotify,
        "only_in_yt": only_in_yt,
    }
