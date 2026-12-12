"""Playlist Builder & Favorites Studio for SoundScape.

Features:
- Multi-seed playlist generator (2-5 seed songs blended)
- Smooth acoustic transition ordering (energy and tempo arc)
- Plotly energy and tempo flow chart
- CSV export for generated playlist
- Saved favorites manager with download
No emoji characters are used.
"""

import os
import sys

# Ensure project root is in sys.path
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.core_loader import ensure_session_state
from ui.stickers import render_sticker, render_genre_badge, render_cluster_chip
from ui.theme import apply_plotly_theme

def show():
    ensure_session_state()
    recommender = st.session_state.recommender
    df = st.session_state.df
    
    if "favourites" not in st.session_state:
        st.session_state.favourites = []
        
    st.markdown("### Intelligent Playlist Builder")
    st.markdown("Blend 2 to 5 seed songs into an acoustically coherent playlist with smooth dynamic energy flow.")
    
    tab_builder, tab_favorites = st.tabs(["Playlist Generator", f"Favorites Library ({len(st.session_state.favourites)})"])
    
    with tab_builder:
        # Seed song selection
        sample_options = [
            f"{row['track_name']} - {row['track_artist']}" 
            for _, row in df.sample(30, random_state=42).iterrows()
        ]
        
        # Add popular anchors
        anchors = [
            "The Box - Roddy Ricch",
            "Blinding Lights - The Weeknd",
            "Bad Guy - Billie Eilish",
            "Shape of You - Ed Sheeran",
            "Bohemian Rhapsody - Queen",
            "Lean On - Major Lazer"
        ]
        all_select_options = sorted(list(set(anchors + sample_options)))
        
        selected_seed_names = st.multiselect(
            "Select 2 to 5 Seed Songs to Blend:",
            all_select_options,
            default=["Blinding Lights - The Weeknd", "Lean On - Major Lazer"],
            max_selections=5
        )
        
        c1, c2 = st.columns([1, 1])
        with c1:
            playlist_size = st.slider("Target Playlist Length:", 5, 30, 15)
        with c2:
            smooth_transition = st.toggle("Apply Smooth Dynamic Flow (Energy & Tempo Arc)", value=True)
            
        if len(selected_seed_names) < 2:
            st.info("Please select at least 2 seed tracks to compute an acoustic blend vector.")
            return
            
        # Locate indices of selected seeds
        seed_indices = []
        for name in selected_seed_names:
            t_name = name.split(" - ")[0].strip()
            match = df[df['track_name'] == t_name]
            if len(match) > 0:
                seed_indices.append(match.index[0])
                
        with st.spinner("Generating sequenced playlist blend..."):
            playlist_df = recommender.build_playlist(
                seed_indices, playlist_size=playlist_size, smooth_transition=smooth_transition
            )
            
        st.markdown("---")
        st.markdown(f"#### Generated Playlist ({len(playlist_df)} Tracks)")
        
        # Visualizing Energy & Tempo Flow
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=playlist_df['track_order'],
            y=playlist_df['energy'],
            mode='lines+markers',
            name='Energy Level',
            line=dict(color='#00E5FF', width=3),
            marker=dict(size=8, color='#1ED760')
        ))
        fig.add_trace(go.Scatter(
            x=playlist_df['track_order'],
            y=playlist_df['valence'],
            mode='lines+markers',
            name='Valence (Mood)',
            line=dict(color='#FFB703', width=2, dash='dot'),
            marker=dict(size=6, color='#FFB703')
        ))
        
        fig.update_layout(
            title="Acoustic Progression Across Playlist (Track Sequence)",
            xaxis_title="Track Order Sequence",
            yaxis_title="Normalized Feature Value [0, 1]",
            hovermode="x unified"
        )
        apply_plotly_theme(fig, height=320)
        st.plotly_chart(fig, width="stretch")
        
        # Table of tracks
        disp_cols = ['track_order', 'track_name', 'track_artist', 'playlist_genre', 
                     'similarity_to_blend', 'energy', 'tempo', 'danceability', 'valence']
        st.dataframe(playlist_df[disp_cols], width="stretch", hide_index=True)
        
        # CSV Export
        csv_data = playlist_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download Playlist as CSV",
            data=csv_data,
            file_name="soundscape_generated_playlist.csv",
            mime="text/csv"
        )
        
    with tab_favorites:
        st.markdown("#### Your Saved Tracks")
        if not st.session_state.favourites:
            st.info("You haven't saved any tracks yet. Click 'Save Track' on any song card in the Discover tab.")
        else:
            fav_df = pd.DataFrame(st.session_state.favourites)
            disp_fav_cols = [c for c in ['track_name', 'track_artist', 'playlist_genre', 'cluster_name', 
                                         'danceability', 'energy', 'valence', 'tempo'] if c in fav_df.columns]
            st.dataframe(fav_df[disp_fav_cols], width="stretch", hide_index=True)
            
            c_clear, c_down = st.columns([1, 2])
            if c_clear.button("Clear All Favorites"):
                st.session_state.favourites = []
                st.rerun()
                
            fav_csv = fav_df.to_csv(index=False).encode('utf-8')
            c_down.download_button(
                label="Download Favorites as CSV",
                data=fav_csv,
                file_name="soundscape_saved_favorites.csv",
                mime="text/csv"
            )

if __name__ == "__main__":
    show()
