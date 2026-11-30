import csv
import time
from typing import List, Dict, Any, Optional
from ytmusicapi import YTMusic
from ytmusicapi.navigation import nav
from ytmusicapi.parsers.playlists import parse_playlist_items

def fetch_youtube_playlist(playlist_id: str, yt_client: Optional[YTMusic] = None) -> List[Dict[str, Any]]:
    """
    Fetches all tracks from a YouTube playlist in exact order, handling continuations.
    """
    if yt_client is None:
        yt_client = YTMusic()

    browse_id = "VL" + playlist_id if not playlist_id.startswith("VL") else playlist_id
    body = {"browseId": browse_id}
    response = yt_client._send_request("browse", body)

    section_list = nav(response, ["contents", "twoColumnBrowseResultsRenderer", "secondaryContents", "sectionListRenderer"])
    content_data = nav(section_list, ["contents", 0, "musicPlaylistShelfRenderer"])

    all_tracks = []
    contents = content_data.get("contents", [])

    token = None
    if contents:
        if "continuationItemRenderer" in contents[-1]:
            token = nav(contents[-1], ["continuationItemRenderer", "continuationEndpoint", "continuationCommand", "token"], True)
            items_to_parse = contents[:-1]
        else:
            items_to_parse = contents
        all_tracks.extend(parse_playlist_items(items_to_parse))

    while token:
        time.sleep(0.2)
        res = yt_client._send_request("browse", {}, additionalParams="&continuation=" + token)
        actions = res.get("onResponseReceivedActions", [])
        continuation_items = []
        for action in actions:
            if "appendContinuationItemsAction" in action:
                continuation_items = action["appendContinuationItemsAction"].get("continuationItems", [])
                break

        if not continuation_items:
            break

        token = None
        if "continuationItemRenderer" in continuation_items[-1]:
            token = nav(continuation_items[-1], ["continuationItemRenderer", "continuationEndpoint", "continuationCommand", "token"], True)
            items_to_parse = continuation_items[:-1]
        else:
            items_to_parse = continuation_items

        parsed = parse_playlist_items(items_to_parse)
        all_tracks.extend(parsed)

    return all_tracks

def load_spotify_csv(filepath: str) -> List[Dict[str, Any]]:
    """
    Parses a Spotify playlist export CSV (e.g. from Exportify).
    """
    tracks = []
    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get("Track Name", "").strip()
            artists = [a.strip() for a in row.get("Artist Name(s)", "").replace(";", ",").split(",") if a.strip()]
            album = row.get("Album Name", "").strip()
            if name:
                tracks.append({
                    "name": name,
                    "artists": artists,
                    "album": album,
                    "isrc": row.get("ISRC", "").strip(),
                    "uri": row.get("Track URI", "").strip()
                })
    return tracks
