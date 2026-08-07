from types import SimpleNamespace
from unittest.mock import patch

from mcp_server.tools.playlists import get_playlist_tracks as get_playlist_tracks_tool
from tidal_api.routes.playlists import get_tracks_from_playlist


class FakePlaylist:
    def __init__(self, track_count):
        self.id = "playlist-1"
        self.num_tracks = track_count
        self.tracks = [SimpleNamespace(id=index) for index in range(track_count)]
        self.calls = []

    def items(self, limit, offset):
        self.calls.append((limit, offset))
        return self.tracks[offset:offset + limit]


def test_playlist_route_fetches_requested_page_and_returns_continuation_metadata():
    playlist = FakePlaylist(250)
    session = SimpleNamespace(playlist=lambda playlist_id: playlist)

    with patch("tidal_api.routes.playlists.format_track_data", side_effect=lambda track: {"id": track.id}):
        result, status = get_tracks_from_playlist(session, "playlist-1", limit=150, offset=100)

    assert status == 200
    assert playlist.calls == [(100, 100), (50, 200)]
    assert [track["id"] for track in result["tracks"]] == list(range(100, 250))
    assert result["total_tracks"] == 150
    assert result["total_track_count"] == 250
    assert result["offset"] == 100
    assert result["next_offset"] is None
    assert result["has_more"] is False


def test_playlist_route_reports_next_offset_when_more_tracks_exist():
    playlist = FakePlaylist(250)
    session = SimpleNamespace(playlist=lambda playlist_id: playlist)

    with patch("tidal_api.routes.playlists.format_track_data", side_effect=lambda track: {"id": track.id}):
        result, status = get_tracks_from_playlist(session, "playlist-1", limit=100, offset=0)

    assert status == 200
    assert result["total_track_count"] == 250
    assert result["next_offset"] == 100
    assert result["has_more"] is True


def test_mcp_tool_forwards_offset_and_exposes_pagination_metadata():
    calls = []

    def request(endpoint, params):
        calls.append((endpoint, params))
        return {
            "status": "success",
            "data": {
                "tracks": [{"id": 100}],
                "total_tracks": 1,
                "total_track_count": 250,
                "offset": 100,
                "next_offset": 101,
                "has_more": True,
            },
        }

    result = get_playlist_tracks_tool(request, "playlist-1", limit=1, offset=100)

    assert calls == [("/api/playlists/playlist-1/tracks", {"limit": 1, "offset": 100})]
    assert result == {
        "status": "success",
        "tracks": [{"id": 100}],
        "track_count": 1,
        "total_track_count": 250,
        "offset": 100,
        "next_offset": 101,
        "has_more": True,
    }
