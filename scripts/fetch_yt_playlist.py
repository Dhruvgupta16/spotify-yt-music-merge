import json
import time
from ytmusicapi import YTMusic
from ytmusicapi.navigation import nav
from ytmusicapi.parsers.playlists import parse_playlist_items

def fetch_all_yt_playlist_tracks(playlist_id):
    yt = YTMusic()
    browse_id = "VL" + playlist_id if not playlist_id.startswith("VL") else playlist_id
    body = {"browseId": browse_id}
    response = yt._send_request("browse", body)

    section_list = nav(response, ["contents", "twoColumnBrowseResultsRenderer", "secondaryContents", "sectionListRenderer"])
    content_data = nav(section_list, ["contents", 0, "musicPlaylistShelfRenderer"])

    all_tracks = []
    contents = content_data.get("contents", [])

    token = None
    if contents:
        if "continuationItemRenderer" in contents[-1]:
            token = nav(contents[-1], ["continuationItemRenderer", "continuationEndpoint", "continuationCommand", "token"], True)
            item_contents = contents[:-1]
        else:
            item_contents = contents
        all_tracks.extend(parse_playlist_items(item_contents))

    print(f"Initial batch fetched: {len(all_tracks)} tracks. Next token: {bool(token)}")

    batch = 1
    while token:
        time.sleep(0.3)
        res = yt._send_request("browse", {}, additionalParams="&continuation=" + token)
        actions = res.get("onResponseReceivedActions", [])
        continuation_items = []
        for action in actions:
            if "appendContinuationItemsAction" in action:
                continuation_items = action["appendContinuationItemsAction"].get("continuationItems", [])
                break

        if not continuation_items:
            print("No continuation items found, breaking.")
            break

        token = None
        if "continuationItemRenderer" in continuation_items[-1]:
            token = nav(continuation_items[-1], ["continuationItemRenderer", "continuationEndpoint", "continuationCommand", "token"], True)
            items_to_parse = continuation_items[:-1]
        else:
            items_to_parse = continuation_items

        parsed = parse_playlist_items(items_to_parse)
        all_tracks.extend(parsed)
        batch += 1
        print(f"Batch {batch}: added {len(parsed)} tracks (Total so far: {len(all_tracks)})")

    return all_tracks

if __name__ == "__main__":
    playlist_id = "PLIwTHJ5bnRjMtBYJ7cPUbRiPJF-vGsEG6"
    tracks = fetch_all_yt_playlist_tracks(playlist_id)
    print(f"Done! Successfully fetched {len(tracks)} tracks.")
    
    # Save to file
    out_path = r"C:\Users\dhruv\OneDrive\Desktop\Some things\personal projects\spotify to yt\yt_tracks.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(tracks, f, ensure_ascii=False, indent=2)
    print(f"Saved tracks to {out_path}")
