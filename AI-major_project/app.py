"""SoundScape - Autonomous Music Discovery and Genre Intelligence Web Application.

Entry point configuring navigation, session state caching, design tokens,
and sidebar brand assets. No emoji characters are used throughout the entire app.
"""

import os
import textwrap
import streamlit as st
import pandas as pd
import numpy as np

from ui.stickers import SOUNDSCAPE_LOGO_SVG, get_favicon_data_uri, render_sticker
from ui.theme import inject_theme
from src.preprocessing import get_scaled_features, AUDIO_FEATURES
from src.fast_recommender import FastSpotifyRecommender

# Set page configuration with original SVG favicon (zero emojis)
st.set_page_config(
    page_title="SoundScape - Music Discovery & Genre Intelligence",
    page_icon=get_favicon_data_uri(),
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject global CSS theme
inject_theme()

from src.core_loader import load_app_core, ensure_session_state

# Ensure core data and session state are active
ensure_session_state()

# Sidebar Brand Header
with st.sidebar:
    st.html(textwrap.dedent(f"""
    <div style="padding: 10px 4px 18px 4px; border-bottom: 1px solid rgba(255, 255, 255, 0.08); margin-bottom: 12px;">
      {SOUNDSCAPE_LOGO_SVG}
      <div style="font-size: 11px; font-weight: 600; color: #64748B; margin-top: 6px; letter-spacing: 0.5px;">
        AI MAJOR PROJECT &bull; SPOTIFY GENRE GROUPING
      </div>
    </div>
    """))

# Define Pages with Material Icons (Zero Emojis)
pages = {
    "Discovery": [
        st.Page("pages/discover.py", title="Discover Songs", icon=":material/search:", default=True),
        st.Page("pages/mood_discovery.py", title="Mood & Activity", icon=":material/tune:"),
        st.Page("pages/playlist_builder.py", title="Playlist Builder", icon=":material/queue_music:"),
        st.Page("pages/compare.py", title="Compare Songs", icon=":material/compare:"),
        st.Page("pages/artist_explorer.py", title="Artist Explorer", icon=":material/person:")
    ],
    "Analytics & Clusters": [
        st.Page("pages/galaxy.py", title="Sound Galaxy", icon=":material/blur_on:"),
        st.Page("pages/clusters.py", title="Cluster Explorer", icon=":material/hub:"),
        st.Page("pages/eda.py", title="Exploratory Analysis", icon=":material/bar_chart:"),
        st.Page("pages/model_insights.py", title="Model Insights", icon=":material/insights:")
    ],
    "Catalog & Compliance": [
        st.Page("pages/dataset.py", title="Dataset Explorer", icon=":material/table_chart:"),
        st.Page("pages/project_tracker.py", title="Requirements Tracker", icon=":material/checklist:")
    ]
}

nav = st.navigation(pages)

# Sidebar Footer
with st.sidebar:
    st.markdown("---")
    saved_count = len(st.session_state.favourites)
    st.html(textwrap.dedent(f"""
    <div style="background: rgba(20, 27, 36, 0.7); border: 1px solid rgba(255,255,255,0.06);
                border-radius: 12px; padding: 12px; font-size: 12px; color: #94A3B8;">
      <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
        <span>Catalog Size:</span>
        <strong style="color:#FFF;">28,352 tracks</strong>
      </div>
      <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
        <span>Saved Favorites:</span>
        <strong style="color:#1ED760;">{saved_count}</strong>
      </div>
      <div style="display:flex; justify-content:space-between;">
        <span>Inference Latency:</span>
        <strong style="color:#00E5FF;">&lt; 10 ms</strong>
      </div>
    </div>
    <div style="text-align:center; margin-top:14px; opacity:0.85;">
      {render_sticker('equalizer_bars', size=32)}
    </div>
    """))

# Run navigation
nav.run()
