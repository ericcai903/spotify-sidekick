# 🎵 Spotify Sidekick

Your personal Spotify stats dashboard — deeper than Wrapped, available any time.

Built with Python, Streamlit, and the Spotify Web API.

---

## Features

- 🎵 **Top Tracks** — your most played songs over the last 4 weeks, 6 months, or all time
- 🎤 **Top Artists** — your most listened to artists with genre breakdown
- 🎧 **Recently Played** — your last 50 tracks with listening activity by hour of day
- 📊 **Taste Profile** — radar chart showing your music's danceability, energy, happiness, acousticness, and more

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

Then create a `.env` file in the project root:
```
SPOTIPY_CLIENT_ID=your_client_id_here
SPOTIPY_CLIENT_SECRET=your_client_secret_here
SPOTIPY_REDIRECT_URI=http://127.0.0.1:8888/callback
```

### 5. Run the app
```bash
streamlit run app.py
```

A browser tab will open asking you to log in with Spotify. After that your dashboard loads automatically.

---

## Project Structure

```
spotify-sidekick/
├── app.py           # Streamlit dashboard
├── spotify.py       # Spotify API helper functions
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

---

## Disclaimer

This project is not affiliated with or endorsed by Spotify.
