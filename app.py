"""
app.py — Spotify Sidekick
Your personal Spotify stats dashboard.

Run with:
    streamlit run app.py
"""

from personality import generate_personality, generate_loyalty_scores
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from spotify import get_spotify_client, get_top_tracks, get_top_artists, get_recently_played, get_audio_features

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Spotify Sidekick",
    page_icon="🎵",
    layout="wide",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #0f0f0f; }
    .stApp { background-color: #0f0f0f; }
    h1, h2, h3 { color: #1DB954; }
    .metric-card {
        background-color: #1a1a1a;
        border-radius: 12px;
        padding: 16px;
        border: 1px solid #282828;
    }
    .track-item {
        background-color: #181818;
        border-radius: 8px;
        padding: 10px;
        margin: 4px 0;
    }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("# 🎵 Spotify Sidekick")
st.markdown("*Your personal music stats — deeper than Wrapped.*")
st.divider()

# ── Auth ──────────────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner="Connecting to Spotify…")
def get_client():
    return get_spotify_client()

@st.cache_data(ttl=3600, show_spinner=False)
def load_top_tracks(time_range, limit):
    return get_top_tracks(sp, time_range=time_range, limit=limit)

@st.cache_data(ttl=3600, show_spinner=False)
def load_top_artists(time_range, limit):
    return get_top_artists(sp, time_range=time_range, limit=limit)

@st.cache_data(ttl=3600, show_spinner=False)
def load_recently_played(limit):
    return get_recently_played(sp, limit=limit)

try:
    sp = get_client()
    user = sp.current_user()
except Exception as e:
    st.error(f"Could not connect to Spotify: {e}")
    st.info("Make sure your `.env` file has the correct CLIENT_ID, CLIENT_SECRET and REDIRECT_URI.")
    st.stop()

# Welcome message
display_name = user.get("display_name", "there")
followers    = user.get("followers", {}).get("total", 0)
st.success(f"👋 Hey **{display_name}**! You have **{followers:,}** followers.")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://storage.googleapis.com/pr-newsroom-wp/1/2018/11/Spotify_Logo_RGB_Green.png", width=140)
    st.header("⚙️ Settings")
    time_range = st.selectbox(
        "Time Period",
        options=["short_term", "medium_term", "long_term"],
        format_func=lambda x: {
            "short_term":  "Last 4 Weeks",
            "medium_term": "Last 6 Months",
            "long_term":   "All Time"
        }[x]
    )
    num_tracks = st.slider("Number of top tracks to show", 5, 50, 20)
    num_artists = st.slider("Number of top artists to show", 5, 50, 20)
    st.divider()
    st.caption(f"Logged in as **{display_name}**")

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["🎵 Top Tracks", "🎤 Top Artists", "🎧 Recently Played", "🧠 Music Personality"])

# ════════════════════════════════════════════════════════
# TAB 1 — Top Tracks
# ════════════════════════════════════════════════════════
with tab1:
    st.subheader("Your Top Tracks")

    with st.spinner("Loading your top tracks…"):
        tracks = load_top_tracks(time_range, num_tracks)

    if not tracks:
        st.info("No track data available for this time period.")
    else:
        df_tracks = pd.DataFrame(tracks)

        # Bar chart — popularity
        fig = px.bar(
            df_tracks,
            x="rank_score",
            y="name",
            orientation="h",
            color="popularity",
            color_continuous_scale=["#1a1a2e", "#1DB954"],
            labels={"rank_score": "Your Play Rank", "name": "Track"},
            title="Top Tracks by Popularity",
            hover_data=["artist", "album"]
        )
        fig.update_layout(
            plot_bgcolor="#181818", paper_bgcolor="#181818",
            font_color="white", yaxis=dict(autorange="reversed"),
            coloraxis_showscale=False, height=max(400, num_tracks * 22)
        )
        st.plotly_chart(fig, use_container_width=True)

        # Track list
        st.subheader("Track List")
        for i, track in enumerate(tracks, 1):
            col1, col2, col3 = st.columns([0.5, 3, 1.5])
            col1.markdown(f"**#{i}**")
            col2.markdown(f"**{track['name']}**  \n{track['artist']}")
            col3.markdown(f"*{track['album']}*")

# ════════════════════════════════════════════════════════
# TAB 2 — Top Artists
# ════════════════════════════════════════════════════════
with tab2:
    st.subheader("Your Top Artists")

    with st.spinner("Loading your top artists…"):
        artists = load_top_artists(time_range, num_artists)

    if not artists:
        st.info("No artist data available for this time period.")
    else:
        df_artists = pd.DataFrame(artists)

        # Artist card grid
        cols_per_row = 4
        for i in range(0, len(artists), cols_per_row):
            cols = st.columns(cols_per_row)
            for j, artist in enumerate(artists[i:i+cols_per_row]):
                with cols[j]:
                    if artist["image"]:
                        st.image(artist["image"], use_container_width=True)
                    st.markdown(f"### #{artist['rank']}")
                    st.markdown(f"**{artist['name']}**")
                    genres = ", ".join(artist.get("genres", [])[:2]) or "—"
                    st.caption(genres)

        # Genre breakdown
        all_genres = []
        for artist in artists:
            all_genres.extend(artist.get("genres", []))

        if all_genres:
            genre_counts = pd.Series(all_genres).value_counts().head(15).reset_index()
            genre_counts.columns = ["Genre", "Count"]

            fig2 = px.bar(
                genre_counts, x="Count", y="Genre", orientation="h",
                color="Count", color_continuous_scale=["#1a1a2e", "#1DB954"],
                title="Your Top Genres"
            )
            fig2.update_layout(
                plot_bgcolor="#181818", paper_bgcolor="#181818",
                font_color="white", yaxis=dict(autorange="reversed"),
                coloraxis_showscale=False
            )
            st.plotly_chart(fig2, use_container_width=True)

# ════════════════════════════════════════════════════════
# TAB 3 — Recently Played
# ════════════════════════════════════════════════════════
with tab3:
    st.subheader("Recently Played")

    with st.spinner("Loading recently played…"):
        recent = load_recently_played(50)

    if not recent:
        st.info("No recently played data available.")
    else:
        df_recent = pd.DataFrame(recent)

        # Listening activity by hour
        df_recent["played_at"] = pd.to_datetime(df_recent["played_at"], utc=True)
        df_recent["played_at_sydney"] = df_recent["played_at"].dt.tz_convert('Australia/Sydney')
        df_recent["hour"] = df_recent["played_at_sydney"].dt.hour
        hour_counts = df_recent["hour"].value_counts().sort_index().reset_index()
        hour_counts.columns = ["Hour", "Plays"]

        fig = px.bar(
            hour_counts, x="Hour", y="Plays",
            color="Plays", color_continuous_scale=["#1a1a2e", "#1DB954"],
            title="Total Tracks Played by Hour (Last 50 Songs)",
            labels={"Hour": "Hour of Day (24h)", "Plays": "Tracks Played"}
        )
        fig.update_layout(
            plot_bgcolor="#181818", paper_bgcolor="#181818",
            font_color="white", coloraxis_showscale=False
        )
        st.plotly_chart(fig, use_container_width=True)

        # Recent track list
        st.subheader("Last 50 Tracks")
        for _, row in df_recent.iterrows():
            col1, col2, col3 = st.columns([3, 2, 2])
            col1.markdown(f"**{row['name']}**")
            col2.markdown(f"{row['artist']}")
            sydney_time = row['played_at'].tz_convert('Australia/Sydney')
            col3.markdown(f"*{sydney_time.strftime('%b %d, %H:%M')}*")

# ════════════════════════════════════════════════════════
# TAB 4 — Music Personality
# ════════════════════════════════════════════════════════
with tab4:
    st.subheader("🧠 Your Music Personality")
    st.markdown("Powered by Claude AI — based on your actual listening data.")
    st.divider()

    # Get genres from top artists
    all_genres = []
    for artist in load_top_artists(time_range, 20):
        all_genres.extend(artist.get("genres", []))
    top_genres = list(dict.fromkeys(all_genres))  # deduplicated, order preserved

    # Get peak hour from recently played
    try:
        recent_for_peak = load_recently_played(50)
        df_peak = pd.DataFrame(recent_for_peak)
        df_peak["played_at"] = pd.to_datetime(df_peak["played_at"], utc=True)
        df_peak["hour"] = df_peak["played_at"].dt.tz_convert("Australia/Sydney").dt.hour
        peak_hour = int(df_peak["hour"].value_counts().idxmax())
    except:
        peak_hour = 12

    if st.button("✨ Generate My Music Personality", type="primary", use_container_width=True):
        with st.spinner("Claude is analyzing your music taste…"):
            try:
                personality = generate_personality(
                    top_artists = load_top_artists(time_range, 20),
                    top_tracks  = load_top_tracks(time_range, 20),
                    top_genres  = top_genres,
                    peak_hour   = peak_hour
                )

                # Display personality
                st.markdown(f"## {personality['title']}")
                st.divider()

                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("### About You")
                    st.markdown(personality["description"])
                    st.divider()
                    st.markdown("### 🎯 Spirit Artist")
                    st.markdown(f"**{personality['spirit_artist']}**")

                with col2:
                    st.success(f"⚡ **Superpower**\n\n{personality['superpower']}")
                    st.error(f"😬 **Weakness**\n\n{personality['weakness']}")

            except Exception as e:
                st.error(f"Something went wrong: {e}")

    # Artist Loyalty Score calculations
    
    st.divider()
    st.subheader("💚 Artist Loyalty Scores")
    st.markdown("How obsessed are you with each artist based on how many of your top tracks are theirs?")

    if st.button("Calculate My Loyalty Scores", type="secondary", use_container_width=True):
        with st.spinner("Calculating loyalty scores…"):
            try:
                all_tracks  = load_top_tracks(time_range, 50)
                all_artists = load_top_artists(time_range, 50)
                loyalty     = generate_loyalty_scores(all_artists, all_tracks)

                # Only show artists with at least 1 track in top 50
                loyal_artists = [a for a in loyalty if a["loyalty"] > 0]
                other_artists = [a for a in loyalty if a["loyalty"] == 0]

                if loyal_artists:
                    st.markdown("### Artists in Your Top 50 Tracks")

                    import plotly.express as px
                    df_loyal = pd.DataFrame(loyal_artists)

                    fig = px.bar(
                        df_loyal,
                        x="name",
                        y="loyalty",
                        color="loyalty",
                        color_continuous_scale=["#1a1a2e", "#1DB954"],
                        labels={"name": "Artist", "loyalty": "Loyalty Score (%)"},
                        title="Your Artist Loyalty Scores",
                        text="loyalty"
                    )
                    fig.update_traces(texttemplate="%{text}%", textposition="outside")
                    fig.update_layout(
                        plot_bgcolor="#181818", paper_bgcolor="#181818",
                        font_color="white", coloraxis_showscale=False,
                        xaxis_tickangle=-30
                    )
                    st.plotly_chart(fig, use_container_width=True)

                    # Cards for top 3 most loyal
                    st.markdown("### Your Top 3 Most Listened Artists")
                    top3 = loyal_artists[:3]
                    cols = st.columns(3)
                    medals = ["🥇", "🥈", "🥉"]
                    for i, (col, artist) in enumerate(zip(cols, top3)):
                        with col:
                            if artist["image"]:
                                st.image(artist["image"], use_container_width=True)
                            st.markdown(f"### {medals[i]} {artist['name']}")
                            st.markdown(f"**{artist['loyalty']}%** of your top 50 tracks")
                            st.caption(f"{artist['track_count']} track(s) in your top 50")

                if other_artists:
                    with st.expander(f"👀 {len(other_artists)} artists with no tracks in your top 50"):
                        for a in other_artists:
                            st.markdown(f"- {a['name']}")

            except Exception as e:
                st.error(f"Something went wrong: {e}")

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.caption("Spotify Sidekick — Built with Streamlit & Spotipy. Not affiliated with Spotify.")
