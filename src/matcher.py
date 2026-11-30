import re
import time
from typing import List, Dict, Any, Tuple, Optional, Set
from difflib import SequenceMatcher
from ytmusicapi import YTMusic
from src.logger import get_logger

logger = get_logger()


def clean_title(text: str) -> str:
    """
    Normalizes a song title by removing metadata brackets, features, version tags, and punctuation.
    Handles (with ...), (feat ...), [official ...], (inst.), and speed/remaster tags.
    """
    if not text:
        return ""
    text = text.lower()

    # Strip bracketed features: (with ...), (feat ...), [featuring ...], (prod. by ...)
    text = re.sub(r"[\(\[](?:with|feat\.?|featuring|prod\.?\s*by|ft\.?)[^\)\]]*[\)\]]", "", text)

    # Strip (official ...), [official ...], lyrics, audio, visualizer, video
    text = re.sub(
        r"[\(\[](?:official\s*(?:video|audio|music\s*video|lyric\s*video|visualizer|hd)?|lyrics?|audio|visualizer|hd|4k|mv|ost)[\)\]]",
        "",
        text
    )

    # Strip (remastered ...), [remastered ...], (inst.), (fast), (slowed + reverb)
    text = re.sub(
        r"[\(\[](?:remastered|remaster|deluxe|bonus|anniversary|live|radio\s*edit|slowed|reverb|instrumental|inst\.?|fast|version|super\s*slowed)[^\)\]]*[\)\]]",
        "",
        text
    )

    # Strip trailing - tags (- remastered, - instrumental, - live, etc.)
    text = re.sub(r"-\s*(?:remastered|remaster|deluxe|live|radio\s*edit|slowed|reverb|instrumental|inst|fast|official|music\s*video).*", "", text)

    # Strip bare feat./featuring/prod./ft.
    text = re.sub(r"\b(?:feat\.?|featuring|prod\.?\s*by|ft\.?)\s+.*", "", text)

    # Strip bare visualizer/audio/video/mv words
    text = re.sub(r"\b(?:official\s*video|official\s*audio|visualizer|audio|video|mv|ost)\b", "", text)

    # Non-alphanumeric to spaces
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


def get_title_variants(raw_title: str) -> Set[str]:
    """
    Returns title variants for multi-language, bilingual, or hyphen-separated song titles.
    e.g., 'うっせぇわ - Usseewa' -> {'うっせぇわ usseewa', 'うっせぇわ', 'usseewa'}.
    """
    variants = set()
    c = clean_title(raw_title)
    if c:
        variants.add(c)
    # Split on -, /, :, or |
    for part in re.split(r"[-/:|]", raw_title):
        cp = clean_title(part)
        if cp and len(cp) >= 2:
            variants.add(cp)
    return variants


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
    Features multi-variant title matching, artist-intersection pruning, and set-containment
    guarantees so duplicate playlist entries (e.g. Roommates) are never falsely classified
    as missing.
    """
    t0 = time.time()

    # Pre-process titles, variants, and artists
    sp_prep = [
        (i, st, get_title_variants(st.get("name", "")), clean_title(st.get("name", "")), extract_artists_set(st.get("artists", [])))
        for i, st in enumerate(spotify_tracks)
    ]
    yt_prep = [
        (j, yt, get_title_variants(yt.get("title", "")), clean_title(yt.get("title", "")), extract_artists_set(yt.get("artists", [])))
        for j, yt in enumerate(yt_tracks)
    ]

    # Index YouTube by title variants and artists
    yt_by_variant: Dict[str, List[int]] = {}
    yt_by_artist: Dict[str, List[int]] = {}
    for j, yt, y_variants, y_main, y_artists in yt_prep:
        for v in y_variants:
            yt_by_variant.setdefault(v, []).append(j)
        for a in y_artists:
            yt_by_artist.setdefault(a, []).append(j)

    matched_sp_indices: Set[int] = set()
    matched_yt_indices: Set[int] = set()

    # Phase 1: Multi-variant Title Hash Match (O(1) lookup per variant)
    for i, st, s_variants, s_main, s_artists in sp_prep:
        candidate_yt: Set[int] = set()
        for v in s_variants:
            for j in yt_by_variant.get(v, []):
                if j not in matched_yt_indices:
                    candidate_yt.add(j)

        if not candidate_yt:
            continue

        # Sort candidate matches prioritizing shared artist intersection
        c_sorted = sorted(list(candidate_yt), key=lambda j: len(s_artists.intersection(yt_prep[j][4])), reverse=True)
        for j in c_sorted:
            _, yt, y_variants, y_main, y_artists = yt_prep[j]
            common = s_artists.intersection(y_artists)
            if common or (not s_artists and not y_artists):
                matched_sp_indices.add(i)
                matched_yt_indices.add(j)
                break
            elif not common and len(s_main.split()) >= 3 and len(s_main) >= 14:
                matched_sp_indices.add(i)
                matched_yt_indices.add(j)
                break

    # Phase 2: Fuzzy / Substring Match for remaining unmatched, scoped to shared artist candidates
    for i, st, s_variants, s_main, s_artists in sp_prep:
        if i in matched_sp_indices or not s_main or not s_artists:
            continue

        candidate_indices: Set[int] = set()
        for a in s_artists:
            for j in yt_by_artist.get(a, []):
                if j not in matched_yt_indices:
                    candidate_indices.add(j)

        for j in candidate_indices:
            _, yt, y_variants, y_main, y_artists = yt_prep[j]
            if j in matched_yt_indices:
                continue
            # Substring containment
            if s_main in y_main or y_main in s_main:
                matched_sp_indices.add(i)
                matched_yt_indices.add(j)
                break
            # SequenceMatcher ratio
            if SequenceMatcher(None, s_main, y_main).ratio() >= 0.78:
                matched_sp_indices.add(i)
                matched_yt_indices.add(j)
                break

    # Phase 3: Set-Containment Verification
    # If a track's title & artist already exist anywhere in the other platform's playlist,
    # it is ALREADY PRESENT on that platform and cannot be categorized as "missing".
    sp_known_signatures: Set[Tuple[str, str]] = set()
    for i, st, s_variants, s_main, s_artists in sp_prep:
        for v in s_variants:
            for a in s_artists:
                sp_known_signatures.add((v, a))
            sp_known_signatures.add((v, ""))

    yt_known_signatures: Set[Tuple[str, str]] = set()
    for j, yt, y_variants, y_main, y_artists in yt_prep:
        for v in y_variants:
            for a in y_artists:
                yt_known_signatures.add((v, a))
            yt_known_signatures.add((v, ""))

    # Build unique Missing in YouTube list
    seen_missing_sp_keys = set()
    only_in_spotify: List[Dict[str, Any]] = []
    for i, st, s_variants, s_main, s_artists in sp_prep:
        if i in matched_sp_indices:
            continue
        covered = False
        for v in s_variants:
            for a in s_artists:
                if (v, a) in yt_known_signatures:
                    covered = True
                    break
            if not covered and (v, "") in yt_known_signatures and len(v) >= 12:
                covered = True
            if covered:
                break
        if not covered:
            dedupe_key = (s_main, tuple(sorted(s_artists)))
            if dedupe_key not in seen_missing_sp_keys:
                seen_missing_sp_keys.add(dedupe_key)
                only_in_spotify.append(st)

    # Build unique Missing in Spotify list
    seen_missing_yt_keys = set()
    only_in_yt: List[Dict[str, Any]] = []
    for j, yt, y_variants, y_main, y_artists in yt_prep:
        if j in matched_yt_indices:
            continue
        covered = False
        for v in y_variants:
            for a in y_artists:
                if (v, a) in sp_known_signatures:
                    covered = True
                    break
            if not covered and (v, "") in sp_known_signatures and len(v) >= 12:
                covered = True
            if covered:
                break
        if not covered:
            dedupe_key = (y_main, tuple(sorted(y_artists)))
            if dedupe_key not in seen_missing_yt_keys:
                seen_missing_yt_keys.add(dedupe_key)
                only_in_yt.append(yt)

    matched_both = [st for i, st in enumerate(spotify_tracks) if i in matched_sp_indices]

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
