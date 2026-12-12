"""SoundScape Core Data and State Loader.

Provides cached loading of preprocessed Spotify tracks, scaled features,
and the fast matrix recommender instance with session state validation.
Zero emojis used.
"""

import os
import sys
import pandas as pd
import streamlit as st

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.preprocessing import get_scaled_features, AUDIO_FEATURES
from src.fast_recommender import FastSpotifyRecommender
from ui.theme import inject_theme

@st.cache_resource
def load_app_core():
    """Load preprocessed catalog, standardized features, and initialize fast recommender."""
    clustered_path = os.path.join(PROJECT_ROOT, 'models', 'spotify_clustered_tracks.csv')
    if os.path.exists(clustered_path):
        df = pd.read_csv(clustered_path)
    else:
        from src.preprocessing import load_data, clean_data
        dataset_path = os.path.join(PROJECT_ROOT, 'spotify dataset.csv')
        df = clean_data(load_data(dataset_path))
        
    X_scaled, scaler, _ = get_scaled_features(df, scaler_type='standard')
    recommender = FastSpotifyRecommender(df, X_scaled, AUDIO_FEATURES)
    return df, X_scaled, scaler, recommender

def ensure_session_state():
    """Ensure core catalog, recommender, and state collections are populated in st.session_state."""
    # Ensure design tokens and dark theme CSS are always injected
    inject_theme()

    if "df" not in st.session_state or "recommender" not in st.session_state or "scaler" not in st.session_state:
        df, X_scaled, scaler, recommender = load_app_core()
        st.session_state.df = df
        st.session_state.X_scaled = X_scaled
        st.session_state.scaler = scaler
        st.session_state.recommender = recommender
        
    if "favourites" not in st.session_state:
        st.session_state.favourites = []
        
    return st.session_state.df, st.session_state.X_scaled, st.session_state.scaler, st.session_state.recommender
