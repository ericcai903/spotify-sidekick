"""
personality.py — Generates a music personality type using Claude AI.
"""

import os
import anthropic
from dotenv import load_dotenv

load_dotenv()

def generate_personality(top_artists: list, top_tracks: list, top_genres: list, peak_hour: int) -> dict:
    """
    Takes Spotify data and returns an AI-generated music personality.
    """

    # Format the hour nicely
    if peak_hour == 0:
        hour_str = "midnight"
    elif peak_hour < 12:
        hour_str = f"{peak_hour}am"
    elif peak_hour == 12:
        hour_str = "noon"
    else:
        hour_str = f"{peak_hour - 12}pm"

    # Build the prompt
    artist_names  = ", ".join([a["name"] for a in top_artists[:10]])
    track_names   = ", ".join([t["name"] for t in top_tracks[:10]])
    genre_names   = ", ".join(top_genres[:8]) if top_genres else "unknown genres"

    prompt = f"""You are analyzing someone's Spotify listening data to generate a fun, creative music personality type.

Here is their data:
- Top artists: {artist_names}
- Top tracks: {track_names}
- Top genres: {genre_names}
- Peak listening hour: {hour_str}

Generate a music personality profile with exactly this structure:

TITLE: [A creative 2-4 word personality title, e.g. "The Nocturnal Rage Architect"]
DESCRIPTION: [2-3 sentences describing their music personality in a fun, insightful way. Reference their actual artists and genres. Be specific, not generic.]
SUPERPOWER: [One sentence describing their music superpower, e.g. "You can find the perfect aggressive track for any situation."]
WEAKNESS: [One sentence about their music weakness, e.g. "You probably can't recommend music to people who like pop."]
SPIRIT_ARTIST: [Just the name of one artist from their list who best represents their personality]

Be creative, specific, and a little edgy. Don't be generic or boring."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = message.content[0].text

    # Parse the response
    result = {
        "title"        : "",
        "description"  : "",
        "superpower"   : "",
        "weakness"     : "",
        "spirit_artist": "",
        "raw"          : raw
    }

    for line in raw.split("\n"):
        if line.startswith("TITLE:"):
            result["title"] = line.replace("TITLE:", "").strip()
        elif line.startswith("DESCRIPTION:"):
            result["description"] = line.replace("DESCRIPTION:", "").strip()
        elif line.startswith("SUPERPOWER:"):
            result["superpower"] = line.replace("SUPERPOWER:", "").strip()
        elif line.startswith("WEAKNESS:"):
            result["weakness"] = line.replace("WEAKNESS:", "").strip()
        elif line.startswith("SPIRIT_ARTIST:"):
            result["spirit_artist"] = line.replace("SPIRIT_ARTIST:", "").strip()

    return result

def generate_loyalty_scores(top_artists: list, top_tracks: list) -> list:
    """
    Calculate how loyal the user is to each artist based on
    how many of their top tracks belong to that artist.
    """
    from collections import Counter

    # Count how many top tracks belong to each artist
    artist_track_counts = Counter()
    for track in top_tracks:
        # tracks can have multiple artists, count each
        for artist in track["artist"].split(", "):
            artist_track_counts[artist.strip()] += 1

    total_tracks = len(top_tracks)
    loyalty = []

    for artist in top_artists:
        name  = artist["name"]
        count = artist_track_counts.get(name, 0)
        score = round((count / total_tracks) * 100, 1) if total_tracks > 0 else 0
        loyalty.append({
            "name"      : name,
            "rank"      : artist["rank"],
            "image"     : artist.get("image", ""),
            "track_count": count,
            "loyalty"   : score,
        })

    # Sort by loyalty score
    loyalty.sort(key=lambda x: x["loyalty"], reverse=True)
    return loyalty