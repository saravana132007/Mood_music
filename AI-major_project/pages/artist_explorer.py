"""Artist Audio Fingerprint & Catalog Explorer for SoundScape.

Features:
- Search or select prolific artists
- Average audio fingerprint radar chart
- Catalog track listing with popularity metrics
- Artist genre distribution breakdown
- Nearest acoustic neighbor artists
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
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from src.core_loader import ensure_session_state
from ui.stickers import render_sticker, render_genre_badge
from ui.theme import apply_plotly_theme

RADAR_FEATURES = ['danceability', 'energy', 'speechiness', 'acousticness', 'liveness', 'valence']

def show():
    ensure_session_state()
    df = st.session_state.df
    recommender = st.session_state.recommender
    
    st.markdown("### Artist Audio Fingerprint Explorer")
    st.markdown("Analyze an artist's signature acoustic profile across their entire catalog presence.")
    
    # Top artists
    top_artists = df['track_artist'].value_counts().head(30).index.tolist()
    
    c_search, c_quick = st.columns([2, 1])
    with c_search:
        artist_input = st.text_input("Search Artist Name:", value="Queen")
    with c_quick:
        selected_quick = st.selectbox("Or choose from top catalog artists:", ["Select..."] + top_artists)
        
    query_artist = selected_quick if selected_quick != "Select..." else artist_input
    
    # Filter artist tracks
    artist_tracks = df[df['track_artist'].str.lower() == query_artist.strip().lower()]
    if len(artist_tracks) == 0:
        # Fuzzy match
        all_artists = list(df['track_artist'].unique())
        import difflib
        matches = difflib.get_close_matches(query_artist, all_artists, n=3, cutoff=0.5)
        st.warning(f"No catalog tracks found for '{query_artist}'.")
        if matches:
            st.markdown(f"Did you mean: **{', '.join(matches)}**?")
        return
        
    st.markdown("---")
    st.markdown(f"#### Artist Profile: {query_artist}")
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Catalog Tracks", len(artist_tracks))
    m2.metric("Average Popularity", f"{artist_tracks['track_popularity'].mean():.1f}")
    m3.metric("Primary Genre", artist_tracks['playlist_genre'].mode().iloc[0].upper())
    m4.metric("Average Energy", f"{artist_tracks['energy'].mean():.2f}")
    
    col_radar, col_genres = st.columns([1, 1])
    
    with col_radar:
        # Radar chart of artist average audio fingerprint
        avg_vals = [float(artist_tracks[f].mean()) for f in RADAR_FEATURES]
        avg_vals.append(avg_vals[0])
        categories_closed = [f.capitalize() for f in RADAR_FEATURES] + [RADAR_FEATURES[0].capitalize()]
        
        radar_fig = go.Figure()
        radar_fig.add_trace(go.Scatterpolar(
            r=avg_vals, theta=categories_closed,
            fill='toself', name=query_artist,
            line_color='#1ED760', fillcolor='rgba(30, 215, 96, 0.25)'
        ))
        radar_fig.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 1], color="#64748B"),
                bgcolor="rgba(20, 27, 36, 0.6)"
            ),
            title=dict(text=f"Acoustic Fingerprint: {query_artist}", font=dict(color="#FFFFFF", size=13)),
            showlegend=False
        )
        apply_plotly_theme(radar_fig, height=350)
        st.plotly_chart(radar_fig, width="stretch")
        
    with col_genres:
        # Genre breakdown donut chart
        genre_dist = artist_tracks['playlist_genre'].value_counts().reset_index()
        genre_dist.columns = ['Genre', 'Count']
        
        donut_fig = px.pie(
            genre_dist, values='Count', names='Genre', hole=0.5,
            color_discrete_sequence=['#1ED760', '#00E5FF', '#8A2BE2', '#FF007F', '#FFB703', '#2EC4B6']
        )
        donut_fig.update_layout(title=dict(text="Catalog Genre Distribution", font=dict(color="#FFFFFF", size=13)))
        apply_plotly_theme(donut_fig, height=350)
        st.plotly_chart(donut_fig, width="stretch")
        
    # Acoustically Similar Artists
    st.markdown("#### Acoustically Similar Artists in Catalog")
    with st.spinner("Calculating nearest artist centroids..."):
        # Compute artist feature vectors across entire dataset for top artists
        top_100_artists = df['track_artist'].value_counts().head(100).index
        artist_means = df[df['track_artist'].isin(top_100_artists)].groupby('track_artist')[RADAR_FEATURES].mean()
        
        if query_artist in artist_means.index:
            target_artist_vec = artist_means.loc[query_artist].values
        else:
            target_artist_vec = np.array([artist_tracks[f].mean() for f in RADAR_FEATURES])
            
        diffs = []
        for other_artist, row in artist_means.iterrows():
            if other_artist.lower() != query_artist.lower():
                dist = np.linalg.norm(row.values - target_artist_vec)
                diffs.append((other_artist, dist))
                
        diffs.sort(key=lambda x: x[1])
        sim_artists = diffs[:5]
        
        s_cols = st.columns(len(sim_artists))
        for i, (art, dist) in enumerate(sim_artists):
            match_pct = max(0, 100 - dist * 100)
            s_cols[i].html(textwrap.dedent(f"""
            <div style="background: rgba(20, 27, 36, 0.7); border: 1px solid rgba(255, 255, 255, 0.1);
                        border-radius: 12px; padding: 14px; text-align: center;">
              <div style="font-size:14px; font-weight:800; color:#FFFFFF; margin-bottom:4px;">{art}</div>
              <div style="font-size:11px; font-weight:700; color:#1ED760;">{match_pct:.0f}% Acoustic Match</div>
            </div>
            """))
            
    # Track listing
    st.markdown(f"#### Tracks by {query_artist} in Catalog ({len(artist_tracks)})")
    disp_cols = ['track_name', 'playlist_genre', 'playlist_subgenre', 'release_year', 
                 'track_popularity', 'danceability', 'energy', 'valence']
    st.dataframe(artist_tracks[disp_cols].sort_values('track_popularity', ascending=False), 
                 width="stretch", hide_index=True)

if __name__ == "__main__":
    show()
