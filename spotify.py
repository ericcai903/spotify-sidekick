"""
spotify.py — Spotify API helper functions using Spotipy.
"""

import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv

load_dotenv()

SCOPE = " ".join([
    "user-top-read",
    "user-read-recently-played",
    "user-read-private",
])


def get_spotify_client() -> spotipy.Spotify:
    """Authenticate and return a Spotify client."""
    auth_manager = SpotifyOAuth(
        client_id     = os.getenv("SPOTIPY_CLIENT_ID"),
        client_secret = os.getenv("SPOTIPY_CLIENT_SECRET"),
        redirect_uri  = os.getenv("SPOTIPY_REDIRECT_URI"),
        scope         = SCOPE,
        cache_path    = ".cache",
        open_browser  = True,
    )
    return spotipy.Spotify(auth_manager=auth_manager)


def get_top_tracks(sp: spotipy.Spotify, time_range: str = "medium_term", limit: int = 20) -> list:
    """Return top tracks as a list of dicts."""
    results = sp.current_user_top_tracks(limit=limit, time_range=time_range)
    tracks  = []
    items   = results.get("items", [])
    total   = len(items)
    for rank, item in enumerate(items, 1):
        tracks.append({
            "id"         : item.get("id", ""),
            "name"       : item.get("name", "Unknown"),
            "artist"     : ", ".join(a["name"] for a in item.get("artists", [])),
            "album"      : item.get("album", {}).get("name", "Unknown"),
            "rank_score" : total - rank + 1,
            "rank"       : rank,
            "url"        : item.get("external_urls", {}).get("spotify", ""),
        })
    return tracks


def get_top_artists(sp: spotipy.Spotify, time_range: str = "medium_term", limit: int = 20) -> list:
    """Return top artists as a list of dicts."""
    results = sp.current_user_top_artists(limit=limit, time_range=time_range)
    artists = []
    items   = results.get("items", [])
    total   = len(items)
    for rank, item in enumerate(items, 1):
        artists.append({
            "id"         : item.get("id", ""),
            "name"       : item.get("name", "Unknown"),
            "genres"     : item.get("genres", []),
            "popularity" : item.get("popularity", 0),
            "rank_score" : total - rank + 1,
            "rank"       : rank,
            "image"      : item.get("images", [{}])[0].get("url", "") if item.get("images") else "",
            "url"        : item.get("external_urls", {}).get("spotify", ""),
        })
    return artists


def get_recently_played(sp: spotipy.Spotify, limit: int = 50) -> list:
    """Return recently played tracks."""
    results = sp.current_user_recently_played(limit=limit)
    tracks  = []
    for item in results.get("items", []):
        track = item["track"]
        tracks.append({
            "id"        : track["id"],
            "name"      : track["name"],
            "artist"    : ", ".join(a["name"] for a in track["artists"]),
            "album"     : track["album"]["name"],
            "played_at" : item["played_at"],
            "url"       : track["external_urls"]["spotify"],
        })
    return tracks


def get_audio_features(sp: spotipy.Spotify, track_ids: list) -> list:
    """Return audio features for a list of track IDs."""
    features = []
    # API allows max 100 IDs per request
    for i in range(0, len(track_ids), 100):
        batch   = track_ids[i:i + 100]
        results = sp.audio_features(batch)
        for f in results:
            if f:
                features.append({
                    "danceability"    : f["danceability"],
                    "energy"          : f["energy"],
                    "valence"         : f["valence"],
                    "acousticness"    : f["acousticness"],
                    "instrumentalness": f["instrumentalness"],
                    "speechiness"     : f["speechiness"],
                    "tempo"           : f["tempo"],
                    "loudness"        : f["loudness"],
                })
    return features
