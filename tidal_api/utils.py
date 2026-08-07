def format_track_data(track, source_track_id=None):
    """
    Format a track object into a standardized dictionary.
    
    Args:
        track: TIDAL track object
        source_track_id: Optional ID of the track that led to this recommendation
        
    Returns:
        Dictionary with standardized track information
    """
    release_date = getattr(track, 'tidal_release_date', None)
    # When a track comes from a favourites/collection listing, tidalapi populates
    # user_date_added/date_added from the item's `created` field (the date the user
    # saved it). It's None for tracks fetched outside a collection context.
    date_added = getattr(track, 'user_date_added', None) or getattr(track, 'date_added', None)

    album = getattr(track, 'album', None)

    # Album cover art. tidalapi's Album.image(size) builds a resources.tidal.com
    # URL from the album's cover UUID (valid sizes: 80/160/320/640/1280/origin).
    cover_url = None
    try:
        if album is not None and getattr(album, 'cover', None):
            cover_url = album.image(640)
    except Exception:
        cover_url = None

    track_data = {
        "id": track.id,
        "title": track.name,
        "artist": track.artist.name if hasattr(track.artist, 'name') else "Unknown",
        "artists": [a.name for a in track.artists] if getattr(track, 'artists', None) else [],
        # IDs let us build artist/album-graph features and re-fetch art locally later.
        "artist_id": str(track.artist.id) if getattr(track.artist, 'id', None) else None,
        "artist_ids": [str(a.id) for a in track.artists if getattr(a, 'id', None)] if getattr(track, 'artists', None) else [],
        "album": album.name if hasattr(album, 'name') else "Unknown",
        "album_id": str(album.id) if (album is not None and getattr(album, 'id', None)) else None,
        "cover_url": cover_url,
        "track_number": getattr(track, 'track_num', None),
        "disc_number": getattr(track, 'volume_num', None),
        "duration": track.duration if hasattr(track, 'duration') else 0,
        "explicit": getattr(track, 'explicit', False),
        "popularity": getattr(track, 'popularity', None),
        "audio_quality": getattr(track, 'audio_quality', None),
        "audio_modes": getattr(track, 'audio_modes', None),
        "isrc": getattr(track, 'isrc', None),
        "copyright": getattr(track, 'copyright', None),
        "version": getattr(track, 'version', None),
        "release_date": release_date.isoformat() if release_date else None,
        "date_added": date_added.isoformat() if date_added else None,
        "url": f"https://tidal.com/browse/track/{track.id}?u"
    }

    # Audio analysis fields — only include when TIDAL has data for them
    bpm = getattr(track, 'bpm', None) or None
    key = getattr(track, 'key', None)
    key_scale = getattr(track, 'key_scale', None)
    peak = getattr(track, 'peak', None) or None
    replay_gain = getattr(track, 'replay_gain', None) or None

    if bpm is not None:
        track_data["bpm"] = bpm
    if key is not None:
        track_data["key"] = key
    if key_scale is not None:
        track_data["key_scale"] = key_scale
    if peak is not None:
        track_data["peak"] = peak
    if replay_gain is not None:
        track_data["replay_gain"] = replay_gain

    # Include source track ID if provided
    if source_track_id:
        track_data["source_track_id"] = source_track_id

    return track_data

def bound_limit(limit: int, max_n: int = 50) -> int:
    # Ensure limit is within reasonable bounds
    if limit < 1:
        limit = 1
    elif limit > max_n:
        limit = max_n
    print(f"Limit set to {limit} (max {max_n})")
    return limit


def fetch_all_items(fetch_func, max_items=None, page_size=100, start_offset=0):
    """
    Generic pagination helper to fetch all items from a paginated TIDAL API.

    Args:
        fetch_func: Callable that takes (limit, offset) and returns items
        max_items: Optional maximum number of items to fetch (None = fetch all)
        page_size: Number of items to fetch per page (default: 100)
        start_offset: Index of the first item to fetch (default: 0)

    Returns:
        List of all fetched items
    """
    all_items = []
    offset = start_offset

    while True:
        # Calculate how many items to fetch in this batch
        if max_items is not None:
            remaining = max_items - len(all_items)
            if remaining <= 0:
                break
            batch_size = min(page_size, remaining)
        else:
            batch_size = page_size

        # Fetch this batch
        try:
            items = fetch_func(limit=batch_size, offset=offset)

            # If no items returned or empty list, we've reached the end
            if not items:
                break

            all_items.extend(items)

            # If we got fewer items than requested, we've reached the end
            if len(items) < batch_size:
                break

            offset += len(items)

        except Exception as e:
            # If pagination fails, return what we have so far
            print(f"Pagination stopped at offset {offset}: {str(e)}")
            break

    return all_items
