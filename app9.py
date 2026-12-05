import streamlit as st
import pandas as pd

# 1. Page Configuration
st.set_page_config(
    page_title="SonicPulse | Music Recommender",
    page_icon="🎧",
    layout="wide"
)

# 2. Initialize Session State for Liked Songs
if "liked_songs" not in st.session_state:
    st.session_state.liked_songs = []

# 3. Curated Song Catalog
SONGS = [
    {"id": 1, "title": "Midnight City", "artist": "M83", "genre": "Electronic", "mood": "Energetic", "energy": 85, "texture": "Electronic", "year": 2011},
    {"id": 2, "title": "Holocene", "artist": "Bon Iver", "genre": "Indie", "mood": "Chill", "energy": 28, "texture": "Acoustic", "year": 2011},
    {"id": 3, "title": "Blinding Lights", "artist": "The Weeknd", "genre": "Pop", "mood": "Energetic", "energy": 90, "texture": "Electronic", "year": 2019},
    {"id": 4, "title": "Redbone", "artist": "Childish Gambino", "genre": "R&B", "mood": "Chill", "energy": 45, "texture": "Hybrid", "year": 2016},
    {"id": 5, "title": "Do I Wanna Know?", "artist": "Arctic Monkeys", "genre": "Rock", "mood": "Moody", "energy": 68, "texture": "Hybrid", "year": 2013},
    {"id": 6, "title": "Weightless", "artist": "Marconi Union", "genre": "Ambient", "mood": "Focus", "energy": 12, "texture": "Electronic", "year": 2011},
    {"id": 7, "title": "Levitating", "artist": "Dua Lipa", "genre": "Pop", "mood": "Happy", "energy": 88, "texture": "Electronic", "year": 2020},
    {"id": 8, "title": "River Flows in You", "artist": "Yiruma", "genre": "Classical", "mood": "Focus", "energy": 20, "texture": "Acoustic", "year": 2001},
    {"id": 9, "title": "Nights", "artist": "Frank Ocean", "genre": "R&B", "mood": "Moody", "energy": 55, "texture": "Hybrid", "year": 2016},
    {"id": 10, "title": "Sunset Lover", "artist": "Petit Biscuit", "genre": "Electronic", "mood": "Happy", "energy": 65, "texture": "Electronic", "year": 2015},
    {"id": 11, "title": "Blackbird", "artist": "The Beatles", "genre": "Rock", "mood": "Chill", "energy": 25, "texture": "Acoustic", "year": 1968},
    {"id": 12, "title": "Take Five", "artist": "Dave Brubeck", "genre": "Jazz", "mood": "Focus", "energy": 42, "texture": "Acoustic", "year": 1959},
]

df = pd.DataFrame(SONGS)

# 4. Recommendation Scoring Engine
def score_songs(dataframe, selected_genres, selected_moods, seed_artist, target_energy, texture_pref, liked_ids):
    liked_df = dataframe[dataframe["id"].isin(liked_ids)]
    liked_genres = set(liked_df["genre"].tolist())
    liked_moods = set(liked_df["mood"].tolist())

    results = []
    for _, song in dataframe.iterrows():
        score = 0.0

        # Genre weight (35%)
        if not selected_genres or song["genre"] in selected_genres:
            score += 35.0
        elif song["genre"] in liked_genres:
            score += 15.0

        # Mood weight (30%)
        if not selected_moods or song["mood"] in selected_moods:
            score += 30.0
        elif song["mood"] in liked_moods:
            score += 12.0

        # Artist match (20%)
        if seed_artist and seed_artist.strip().lower() in song["artist"].lower():
            score += 20.0
        elif not seed_artist:
            score += 10.0

        # Energy proximity (10%)
        energy_diff = abs(song["energy"] - target_energy)
        score += max(0.0, 10.0 - (energy_diff / 10.0))

        # Texture match (5%)
        if texture_pref == "Any" or song["texture"] == texture_pref:
            score += 5.0

        # Adaptive boost from liked profile
        if song["genre"] in liked_genres and song["id"] not in liked_ids:
            score = min(100.0, score + 6.0)

        results.append({**song.to_dict(), "match": round(min(score, 100.0))})

    ranked_df = pd.DataFrame(results).sort_values(by=["match", "energy"], ascending=[False, False])
    return ranked_df

# 5. Sidebar Controls
st.sidebar.header("🎛️ Listening Preferences")

all_genres = sorted(df["genre"].unique())
all_moods = sorted(df["mood"].unique())

selected_genres = st.sidebar.multiselect("Favorite Genres", options=all_genres, default=["Electronic", "Pop"])
selected_moods = st.sidebar.multiselect("Current Mood", options=all_moods, default=["Energetic"])
seed_artist = st.sidebar.text_input("Seed Artist (optional)", placeholder="e.g., M83, Frank Ocean...")
target_energy = st.sidebar.slider("Target Energy Level", min_value=0, max_value=100, value=70)
texture_pref = st.sidebar.radio("Sound Texture", options=["Any", "Acoustic", "Hybrid", "Electronic"], horizontal=True)

st.sidebar.divider()
st.sidebar.subheader(f"❤️ Liked Tracks ({len(st.session_state.liked_songs)})")
if st.session_state.liked_songs:
    liked_names = df[df["id"].isin(st.session_state.liked_songs)][["title", "artist"]]
    for _, row in liked_names.iterrows():
        st.sidebar.caption(f"• {row['title']} — {row['artist']}")
    if st.sidebar.button("Clear Liked History"):
        st.session_state.liked_songs = []
        st.rerun()
else:
    st.sidebar.caption("Like songs to train your adaptive profile.")

# 6. Main Header & Recommendations Display
st.title("🎧 SonicPulse Music Recommendation System")
st.markdown("Discover tracks tailored to your **genres, mood, energy, and listening history**.")

recommendations = score_songs(
    df,
    selected_genres,
    selected_moods,
    seed_artist,
    target_energy,
    texture_pref,
    st.session_state.liked_songs,
)

# Top Metrics Summary
m1, m2, m3 = st.columns(3)
m1.metric("Top Match Score", f"{recommendations.iloc[0]['match']}%")
m2.metric("Top Recommended Track", recommendations.iloc[0]["title"])
m3.metric("Adaptive Profile Boosts", f"{len(st.session_state.liked_songs)} Liked")

st.divider()
st.subheader("🔥 Recommended For You")

# Display cards in 3-column layout
cols = st.columns(3)
for idx, (_, track) in enumerate(recommendations.iterrows()):
    col = cols[idx % 3]
    with col:
        with st.container(border=True):
            st.markdown(f"### {track['title']}")
            st.caption(f"**{track['artist']}** • {track['year']}")
            st.write(f"🎵 `{track['genre']}` | ✨ `{track['mood']}` | 🔊 `{track['texture']}`")
            st.progress(track["match"] / 100.0, text=f"Match Score: {track['match']}%")

            is_liked = track["id"] in st.session_state.liked_songs
            btn_label = "💔 Unlike" if is_liked else "❤️ Like Track"
            if st.button(btn_label, key=f"like_{track['id']}", use_container_width=True):
                if is_liked:
                    st.session_state.liked_songs.remove(track["id"])
                else:
                    st.session_state.liked_songs.append(track["id"])
                st.rerun()