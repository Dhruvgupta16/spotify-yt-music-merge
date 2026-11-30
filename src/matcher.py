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


def compare_playlists(
    spotify_tracks: List[Dict[str, Any]],
    yt_tracks: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    High-performance bidirectional comparison between Spotify and YouTube Music playlists.
    Uses hash indexing and candidate pruning to compare 2,000+ songs in under 0.2 seconds
    instead of minutes.
    """
    t0 = time.time()

    # Pre-process titles and artists once
    sp_prep = [
        (i, st, clean_title(st.get("name", "")), extract_artists_set(st.get("artists", [])))
        for i, st in enumerate(spotify_tracks)
    ]
    yt_prep = [
        (j, yt, clean_title(yt.get("title", "")), extract_artists_set(yt.get("artists", [])))
        for j, yt in enumerate(yt_tracks)
    ]

    # Build hash indices for YouTube tracks
    yt_by_title: Dict[str, List[Tuple]] = {}
    yt_by_artist: Dict[str, List[Tuple]] = {}

    for item in yt_prep:
        j, yt, c_title, a_set = item
        if c_title:
            yt_by_title.setdefault(c_title, []).append(item)
        for a in a_set:
            yt_by_artist.setdefault(a, []).append(item)

    matched_sp_indices: Set[int] = set()
    matched_yt_indices: Set[int] = set()

    # Phase 1: Direct Clean Title Hash Match (O(1) lookup per track)
    for i, st, s_clean, s_artists in sp_prep:
        if not s_clean:
            continue
        candidates = yt_by_title.get(s_clean, [])
        # Prioritize candidates that share artists with this track
        if len(candidates) > 1 and s_artists:
            candidates = sorted(candidates, key=lambda c: len(s_artists.intersection(c[3])), reverse=True)

        for j, yt, y_clean, y_artists in candidates:
            if j not in matched_yt_indices:
                common = s_artists.intersection(y_artists)
                # Matches if artist overlaps or if neither has artists
                if common or (not s_artists and not y_artists):
                    matched_sp_indices.add(i)
                    matched_yt_indices.add(j)
                    break
                # Only match different artists if title is distinctive and long
                elif not common and len(s_clean.split()) >= 3 and len(s_clean) >= 14:
                    matched_sp_indices.add(i)
                    matched_yt_indices.add(j)
                    break

    # Phase 2: Fuzzy / Substring Match for remaining unmatched, scoped to shared artist candidates
    for i, st, s_clean, s_artists in sp_prep:
        if i in matched_sp_indices or not s_clean or not s_artists:
            continue

        # Look only at YouTube tracks that share at least one artist
        candidate_indices: Set[int] = set()
        for a in s_artists:
            for y_item in yt_by_artist.get(a, []):
                j = y_item[0]
                if j not in matched_yt_indices:
                    candidate_indices.add(j)

        for j in candidate_indices:
            _, yt, y_clean, y_artists = yt_prep[j]
            if j in matched_yt_indices:
                continue
            if s_clean in y_clean or y_clean in s_clean:
                matched_sp_indices.add(i)
                matched_yt_indices.add(j)
                break
            if SequenceMatcher(None, s_clean, y_clean).ratio() >= 0.80:
                matched_sp_indices.add(i)
                matched_yt_indices.add(j)
                break

    # Build results bidirectionally
    matched_both = [st for i, st in enumerate(spotify_tracks) if i in matched_sp_indices]
    only_in_spotify = [st for i, st in enumerate(spotify_tracks) if i not in matched_sp_indices]
    only_in_yt = [yt for j, yt in enumerate(yt_tracks) if j not in matched_yt_indices]

    elapsed = time.time() - t0
    logger.info(
        f"Compared {len(spotify_tracks)} Spotify & {len(yt_tracks)} YouTube tracks in {elapsed:.3f}s. "
        f"Matched: {len(matched_both)}, Missing in YT: {len(only_in_spotify)}, Missing in Spotify: {len(only_in_yt)}"
    )

    return {
        "spotify_count": len(spotify_tracks),
        "yt_count": len(yt_tracks),
        "both_count": len(matched_both),
        "only_in_spotify": only_in_spotify,
        "only_in_yt": only_in_yt,
    }


def deduplicate_tracks(yt_tracks: List[Dict[str, Any]], spotify_tracks: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Compatibility wrapper around compare_playlists."""
    res = compare_playlists(spotify_tracks, yt_tracks)
    matched = [st for st in spotify_tracks if st not in res["only_in_spotify"]]
    return matched, res["only_in_spotify"]
