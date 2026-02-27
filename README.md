# 🎵 Spotify Sidekick

Spotify Sidekick is a personal music stats dashboard that goes beyond what 
Spotify Wrapped gives you. See your top tracks and artists across any time 
period, find out which artists you're truly obsessed with using loyalty scores, 
and get a one-of-a-kind AI-generated music personality based on your actual 
listening data — available any time, not just once a year.

Built with Python, Streamlit, the Spotify Web API, and Claude AI.

---

## Features

- 🎵 **Top Tracks** — your most played songs over the last 4 weeks, 6 months, or all time
- 🎤 **Top Artists** — artist card grid with photos, rank, and genres
- 🎧 **Recently Played** — your last 50 tracks with listening activity by hour of day (Sydney time)
- 🧠 **Music Personality** — Claude AI generates a unique personality type based on your actual listening data
- 💚 **Artist Loyalty Scores** — see which artists dominate your top 50 tracks and by how much

---

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/ericcai903/spotify-sidekick.git
cd spotify-sidekick
```

### 2. Create a virtual environment
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up Spotify credentials

Go to [developer.spotify.com](https://developer.spotify.com), create an app, and set the redirect URI to `http://127.0.0.1:8888/callback`.

### 5. Set up Anthropic credentials

Go to [console.anthropic.com](https://console.anthropic.com), create an account, and generate an API key.
Note: The Music Personality feature requires a small amount of API credits. Add a few dollars of 
credits under Plans & Billing — it's pay-as-you-go and very cheap for personal use.

### 6. Create a `.env` file in the project root
```
SPOTIPY_CLIENT_ID=your_client_id_here
SPOTIPY_CLIENT_SECRET=your_client_secret_here
SPOTIPY_REDIRECT_URI=http://127.0.0.1:8888/callback
ANTHROPIC_API_KEY=your_anthropic_key_here
```

### 7. Run the app
```bash
streamlit run app.py
```

A browser tab will open asking you to log in with Spotify. After that your dashboard loads automatically.

---

## How It Works

**Top Tracks & Artists** are fetched directly from the Spotify Web API and ranked by your personal listening history — not by global popularity.

**Music Personality** sends your top artists, tracks, genres, and peak listening hour to Claude AI which generates a custom personality title, description, superpower, weakness, and spirit artist based on your real data.

**Artist Loyalty Score** calculates what percentage of your top 50 tracks belong to each artist, showing which artists you truly listen to the most.

---

## Project Structure
```
spotify-sidekick/
├── app.py           # Streamlit dashboard
├── spotify.py       # Spotify API helper functions
├── personality.py   # Claude AI personality & loyalty score logic
├── requirements.txt
├── .env             # Your credentials (never commit this!)
└── README.md
```

---

## Dependencies

- `spotipy` — Spotify Web API wrapper
- `streamlit` — web dashboard
- `plotly` — interactive charts
- `pandas` — data manipulation
- `python-dotenv` — loads .env credentials
- `anthropic` — Claude AI API

---

## Disclaimer

This project is not affiliated with or endorsed by Spotify or Anthropic.
