"""Dataset Explorer Page for SoundScape.

Features:
- Multi-parameter catalog filtering (genre, subgenre, year, popularity, cluster)
- Dynamic column picker
- Sortable high-performance dataframe viewer
- CSV download of the filtered dataset view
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
from src.core_loader import ensure_session_state
from ui.stickers import render_sticker

def show():
    ensure_session_state()
    df = st.session_state.df
    
    st.markdown("### Spotify Catalog Dataset Explorer")
    st.markdown(f"Browse, search, filter, and export the preprocessed catalog of {len(df):,} unique tracks.")
    
    # Filter controls
    with st.expander("Catalog Filters & Column Selection", expanded=True):
        f_col1, f_col2, f_col3 = st.columns(3)
        
        with f_col1:
            genres = sorted(list(df['playlist_genre'].unique()))
            sel_genres = st.multiselect("Filter by Genre:", genres, default=[])
            
            subgenres = sorted(list(df['playlist_subgenre'].unique())) if 'playlist_subgenre' in df.columns else []
            sel_subgenres = st.multiselect("Filter by Subgenre:", subgenres, default=[])
            
        with f_col2:
            min_y, max_y = int(df['release_year'].min()), int(df['release_year'].max())
            year_range = st.slider("Release Year:", min_y, max_y, (1980, max_y))
            
            clusters = sorted(list(df['cluster'].unique())) if 'cluster' in df.columns else []
            sel_clusters = st.multiselect("Filter by Cluster:", clusters, default=[])
            
        with f_col3:
            pop_range = st.slider("Popularity Score:", 0, 100, (20, 100))
            
            all_cols = list(df.columns)
            default_cols = ['track_name', 'track_artist', 'playlist_genre', 'playlist_subgenre', 
                            'release_year', 'track_popularity', 'danceability', 'energy', 'valence', 'tempo', 'cluster']
            valid_defaults = [c for c in default_cols if c in all_cols]
            selected_cols = st.multiselect("Visible Columns:", all_cols, default=valid_defaults)
            
    # Apply filters
    filtered = df.copy()
    if sel_genres:
        filtered = filtered[filtered['playlist_genre'].isin(sel_genres)]
    if sel_subgenres:
        filtered = filtered[filtered['playlist_subgenre'].isin(sel_subgenres)]
    if sel_clusters:
        filtered = filtered[filtered['cluster'].isin(sel_clusters)]
        
    filtered = filtered[(filtered['release_year'] >= year_range[0]) & (filtered['release_year'] <= year_range[1])]
    filtered = filtered[(filtered['track_popularity'] >= pop_range[0]) & (filtered['track_popularity'] <= pop_range[1])]
    
    st.markdown(f"**Filtered Catalog Count:** {len(filtered):,} tracks matching criteria")
    
    # Display table
    st.dataframe(filtered[selected_cols], width="stretch", hide_index=True)
    
    # Download Button
    csv_bytes = filtered[selected_cols].to_csv(index=False).encode('utf-8')
    st.download_button(
        label=f"Download Filtered Dataset ({len(filtered):,} rows CSV)",
        data=csv_bytes,
        file_name="soundscape_filtered_catalog.csv",
        mime="text/csv"
    )

if __name__ == "__main__":
    show()
