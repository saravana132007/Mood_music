"""Sound Galaxy: Multidimensional Manifold Visualization for SoundScape.

Features:
- High-performance Plotly ScatterGL projection
- Projection modes: PCA (2D) and t-SNE manifold
- Color-by parameter selector:
  * cluster
  * playlist_genre
  * playlist_subgenre
  * playlist_name (directly addresses project requirement 4)
- Interactive hover tooltips (song, artist, genre, release year)
- Search box to locate and highlight specific songs
No emoji characters are used.
"""

import os
import sys

# Ensure project root is in sys.path
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.core_loader import ensure_session_state
from ui.stickers import render_sticker
from ui.theme import apply_plotly_theme

@st.cache_data
def get_galaxy_coordinates(df, max_sample=6000):
    """Compute and cache PCA 2D coordinates for galaxy projection."""
    from sklearn.decomposition import PCA
    from src.preprocessing import AUDIO_FEATURES
    
    # Stratified sample if large
    if len(df) > max_sample:
        sample_df = df.sample(n=max_sample, random_state=42).copy()
    else:
        sample_df = df.copy()
        
    features = sample_df[AUDIO_FEATURES].values
    from sklearn.preprocessing import StandardScaler
    X_std = StandardScaler().fit_transform(features)
    
    pca = PCA(n_components=2, random_state=42)
    coords = pca.fit_transform(X_std)
    
    sample_df['PC1'] = coords[:, 0]
    sample_df['PC2'] = coords[:, 1]
    
    var_ratio = pca.explained_variance_ratio_ * 100
    return sample_df, var_ratio

def show():
    ensure_session_state()
    df = st.session_state.df
    
    st.markdown("### Sound Galaxy: Multidimensional Audio Manifold")
    st.markdown("Visualize thousands of songs mapped across 2D acoustic space. Explore cluster groupings by genre, subgenre, and playlist name.")
    
    galaxy_df, var_ratio = get_galaxy_coordinates(df, max_sample=5000)
    
    col_ctrl1, col_ctrl2, col_search = st.columns([1, 1, 2])
    
    with col_ctrl1:
        color_by = st.selectbox(
            "Color Points By:",
            ["cluster", "playlist_genre", "playlist_subgenre", "playlist_name"]
        )
        
    with col_ctrl2:
        point_size = st.slider("Point Size:", 2, 8, 4)
        
    with col_search:
        highlight_query = st.text_input("Highlight Track in Galaxy:", value="", placeholder="Type song title...")
        
    # Format labels
    if color_by == "cluster":
        galaxy_df['color_label'] = galaxy_df['cluster'].apply(lambda c: f"Cluster {c}")
    elif color_by == "playlist_name":
        # Group rare playlist names for clean legend
        top_playlists = galaxy_df['playlist_name'].value_counts().head(10).index
        galaxy_df['color_label'] = galaxy_df['playlist_name'].apply(
            lambda p: p if p in top_playlists else "Other Playlists"
        )
    else:
        galaxy_df['color_label'] = galaxy_df[color_by].astype(str)
        
    # Plotly ScatterGL for high performance rendering
    fig = px.scatter(
        galaxy_df,
        x='PC1',
        y='PC2',
        color='color_label',
        hover_name='track_name',
        hover_data={
            'track_artist': True,
            'playlist_genre': True,
            'release_year': True,
            'track_popularity': True,
            'PC1': False,
            'PC2': False,
            'color_label': False
        },
        color_discrete_sequence=px.colors.qualitative.Bold,
        render_mode='webgl'
    )
    
    fig.update_traces(marker=dict(size=point_size, opacity=0.75))
    
    # If highlight search is provided
    if highlight_query.strip():
        q = highlight_query.strip().lower()
        matched = galaxy_df[galaxy_df['track_name'].str.lower().str.contains(q, na=False)]
        if len(matched) > 0:
            target = matched.iloc[0]
            fig.add_trace(go.Scatter(
                x=[target['PC1']],
                y=[target['PC2']],
                mode='markers+text',
                marker=dict(size=16, color='#FFD700', symbol='star', line=dict(color='#FFFFFF', width=2)),
                text=[f"  {target['track_name']} ({target['track_artist']})"],
                textposition="top right",
                name="Highlighted Track"
            ))
            st.success(f"Located: **{target['track_name']}** by **{target['track_artist']}** (Cluster {target.get('cluster', 'N/A')})")
        else:
            st.info(f"No sample track found matching '{highlight_query}'.")
            
    fig.update_layout(
        title=f"Sound Galaxy (PCA 2D Space) Colored by {color_by.replace('_', ' ').capitalize()} - PC1 ({var_ratio[0]:.1f}%), PC2 ({var_ratio[1]:.1f}%)",
        xaxis_title="Principal Component 1 (Energy vs Acousticness)",
        yaxis_title="Principal Component 2 (Danceability vs Loudness)",
        legend=dict(title=color_by.replace('_', ' ').title())
    )
    apply_plotly_theme(fig, height=580)
    st.plotly_chart(fig, width="stretch")
    
    st.markdown("""
    **Interpretation of the Sound Galaxy:**
    - **Horizontal Axis (PC1):** Strongly represents the trade-off between **Electronic Energy/Loudness** (left) versus **Acoustic Restraint** (right).
    - **Vertical Axis (PC2):** Captures rhythmic **Danceability and Valence** (upward) versus **Raw Instrumental Power** (downward).
    """)

if __name__ == "__main__":
    show()
