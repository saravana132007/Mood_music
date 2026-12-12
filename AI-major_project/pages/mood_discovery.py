"""Mood & Activity Discovery Page for SoundScape.

Features:
- Presets for 7 activities: Chill, Focus, Workout, Party, Late Night, Feel-Good, Sad
- Custom audio feature target sliders
- Genre and release decade filters
- Results card grid with similarity scores
No emoji characters are used.
"""

import os
import sys
import textwrap

# Ensure project root is in sys.path
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import streamlit as st
from src.core_loader import ensure_session_state
from ui.stickers import render_sticker, render_genre_badge, render_cluster_chip
from ui.components import render_similarity_ring, render_mini_feature_bars

MOOD_PRESETS = {
    "Chill": {
        "danceability": 0.55, "energy": 0.35, "valence": 0.40, "acousticness": 0.65, "tempo": 95,
        "desc": "Mellow acoustic textures, gentle beats, and relaxed melodic pacing."
    },
    "Focus": {
        "danceability": 0.45, "energy": 0.40, "valence": 0.30, "acousticness": 0.50, "tempo": 105,
        "desc": "Ambient, low-vocal instrumental and rhythmic clarity for concentration."
    },
    "Workout": {
        "danceability": 0.75, "energy": 0.90, "valence": 0.65, "acousticness": 0.05, "tempo": 130,
        "desc": "High power, heavy percussion, and driving electronic tempo."
    },
    "Party": {
        "danceability": 0.85, "energy": 0.85, "valence": 0.80, "acousticness": 0.08, "tempo": 125,
        "desc": "Maximum danceability, uplifting hooks, and joyful social rhythm."
    },
    "Late Night": {
        "danceability": 0.60, "energy": 0.45, "valence": 0.35, "acousticness": 0.45, "tempo": 100,
        "desc": "Moody R&B basslines, dark atmosphere, and introspective melodies."
    },
    "Feel-Good": {
        "danceability": 0.70, "energy": 0.70, "valence": 0.85, "acousticness": 0.20, "tempo": 118,
        "desc": "Sunny pop melodies, cheerful cadence, and bright harmonic keys."
    },
    "Sad": {
        "danceability": 0.40, "energy": 0.30, "valence": 0.18, "acousticness": 0.70, "tempo": 85,
        "desc": "Somber acoustic resonance, minor tonality, and deep emotional melancholy."
    }
}

def show():
    ensure_session_state()
    recommender = st.session_state.recommender
    df = st.session_state.df
    scaler = st.session_state.scaler
    
    st.markdown("### Mood & Activity Audio Search")
    st.markdown("Dial in a mood profile or select a curated activity preset to discover matching music.")
    
    # Mood selection buttons
    st.markdown("#### Select Mood / Activity Preset:")
    preset_names = list(MOOD_PRESETS.keys())
    m_cols = st.columns(len(preset_names))
    
    if "selected_mood" not in st.session_state:
        st.session_state.selected_mood = "Workout"
        
    for i, m_name in enumerate(preset_names):
        if m_cols[i].button(m_name, key=f"mood_btn_{i}", width="stretch"):
            st.session_state.selected_mood = m_name
            
    cur_mood = st.session_state.selected_mood
    preset_cfg = MOOD_PRESETS[cur_mood]
    st.info(f"Active Preset: **{cur_mood}** — {preset_cfg['desc']}")
    
    st.markdown("---")
    
    col_sliders, col_filters = st.columns([2, 1])
    
    with col_sliders:
        st.markdown("#### Fine-Tune Target Audio Features:")
        t_dance = st.slider("Danceability", 0.0, 1.0, preset_cfg["danceability"], 0.05)
        t_energy = st.slider("Energy", 0.0, 1.0, preset_cfg["energy"], 0.05)
        t_valence = st.slider("Valence (Emotional Mood)", 0.0, 1.0, preset_cfg["valence"], 0.05)
        t_acoustic = st.slider("Acousticness", 0.0, 1.0, preset_cfg["acousticness"], 0.05)
        t_tempo = st.slider("Tempo (BPM)", 60, 180, int(preset_cfg["tempo"]), 5)
        
    with col_filters:
        st.markdown("#### Catalog Filters:")
        genres_avail = list(df['playlist_genre'].unique())
        sel_genres = st.multiselect("Filter by Genre:", genres_avail, default=[])
        
        min_year, max_year = int(df['release_year'].min()), int(df['release_year'].max())
        year_range = st.slider("Release Period:", min_year, max_year, (1990, max_year))
        
        cluster_filter = st.selectbox(
            "Filter by Cluster (Optional):",
            ["Any Cluster", "Cluster 0", "Cluster 1", "Cluster 2", "Cluster 3", "Cluster 4", "Cluster 5"]
        )
        c_filter_id = None if cluster_filter == "Any Cluster" else int(cluster_filter.split(" ")[1])
        
        top_n = st.slider("Results count:", 3, 21, 6)
        
    # Execute query
    target_dict = {
        'danceability': t_dance,
        'energy': t_energy,
        'valence': t_valence,
        'acousticness': t_acoustic,
        'tempo': t_tempo
    }
    
    recs = recommender.recommend_by_audio_profile(
        target_dict, top_n=top_n * 2, scaler=scaler, filter_cluster=c_filter_id
    )
    
    # Apply genre & year filter
    if sel_genres:
        recs = recs[recs['playlist_genre'].isin(sel_genres)]
    recs = recs[(recs['release_year'] >= year_range[0]) & (recs['release_year'] <= year_range[1])]
    recs = recs.head(top_n).reset_index(drop=True)
    
    st.markdown(f"#### Top {len(recs)} Tracks Matching Target Mood Profile")
    
    if len(recs) == 0:
        st.warning("No tracks in catalog match the combined filter criteria. Try expanding the year or genre filters.")
        return
        
    cols = st.columns(3)
    for idx, row in recs.iterrows():
        col = cols[idx % 3]
        with col:
            g_badge = render_genre_badge(row['playlist_genre'])
            c_chip = render_cluster_chip(row.get('cluster', 0))
            ring_html = render_similarity_ring(row['similarity_pct'])
            bars_html = render_mini_feature_bars(row['danceability'], row['energy'], row['valence'], row['acousticness'])
            
            track_id = row.get('track_id', '')
            spotify_url = f"https://open.spotify.com/track/{track_id}" if track_id else "#"
            
            card_html = f"""
            <div class="soundscape-rec-card">
              <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:12px;">
                <div style="flex-grow:1; padding-right:8px;">
                  <div style="font-size:11px; font-weight:700; color:#00E5FF; letter-spacing:0.5px;">MATCH #{idx+1}</div>
                  <div style="font-size:16px; font-weight:800; color:#FFFFFF; margin:2px 0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
                    {row['track_name']}
                  </div>
                  <div style="font-size:13px; color:#94A3B8; font-weight:500; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
                    {row['track_artist']} ({row.get('release_year', 'N/A')})
                  </div>
                </div>
                {ring_html}
              </div>
              <div style="display:flex; gap:6px; flex-wrap:wrap; margin-bottom:12px;">
                {g_badge}
                {c_chip}
              </div>
              <div style="background:rgba(11, 15, 20, 0.5); padding:10px 12px; border-radius:10px; margin-bottom:12px;">
                {bars_html}
              </div>
              <div style="display:flex; justify-content:space-between; align-items:center;">
                <a href="{spotify_url}" target="_blank" style="text-decoration:none; font-size:12px; font-weight:700; color:#1ED760;">
                  Open in Spotify &rarr;
                </a>
                <span style="font-size:11px; color:#64748B;">Pop: {row.get('track_popularity', 0)}/100</span>
              </div>
            </div>
            """
            st.html(textwrap.dedent(card_html))

if __name__ == "__main__":
    show()
