"""Cluster Explorer Page for SoundScape.

Features:
- Individual deep-dive cards for each of the 6 acoustic clusters
- Fixed unique descriptive names (Cluster 3: Upbeat Dance & Latin, Cluster 5: Melodic Pop & Smooth R&B)
- Centroid radar plots showing acoustic signatures
- Top genres and top playlists contributing to each cluster
- 5 most representative exemplar tracks (closest to cluster centroid)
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
from src.core_loader import ensure_session_state
from ui.stickers import render_sticker, render_genre_badge, render_cluster_chip, CLUSTER_CONFIG
from ui.theme import apply_plotly_theme
from src.preprocessing import AUDIO_FEATURES

RADAR_FEATURES = ['danceability', 'energy', 'speechiness', 'acousticness', 'liveness', 'valence']

def show():
    ensure_session_state()
    df = st.session_state.df
    recommender = st.session_state.recommender
    
    st.markdown("### Acoustic Cluster Explorer")
    st.markdown("Detailed breakdown of the 6 unsupervised clusters discovered via K-Means in 11-dimensional audio space.")
    
    # Cluster selector tabs
    cluster_tabs = st.tabs([f"Cluster {i}" for i in range(6)])
    
    # Calculate cluster statistics and centroids
    cluster_means = df.groupby('cluster')[AUDIO_FEATURES].mean()
    total_tracks = len(df)
    
    for c_id in range(6):
        with cluster_tabs[c_id]:
            cfg = CLUSTER_CONFIG.get(c_id, CLUSTER_CONFIG[0])
            c_tracks = df[df['cluster'] == c_id]
            c_size = len(c_tracks)
            c_pct = (c_size / total_tracks) * 100
            
            # Header Card
            st.html(textwrap.dedent(f"""
            <div style="background: linear-gradient(135deg, rgba(20, 27, 36, 0.9), rgba(27, 36, 48, 0.7));
                        border-left: 5px solid {cfg['color']}; border-radius: 14px;
                        padding: 20px 24px; margin-bottom: 22px;">
              <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
                <div>
                  <div style="font-size:12px; font-weight:700; color:{cfg['color']}; text-transform:uppercase; letter-spacing:0.5px;">
                    Cluster {c_id} Acoustic Identity
                  </div>
                  <div style="font-size:22px; font-weight:800; color:#FFFFFF; margin:4px 0;">
                    {cfg['name']}
                  </div>
                  <div style="font-size:13px; color:#94A3B8; max-width:700px;">
                    {cfg['description']}
                  </div>
                </div>
                <div style="text-align:right;">
                  <div style="font-size:24px; font-weight:800; color:#FFFFFF;">{c_size:,}</div>
                  <div style="font-size:11px; color:#64748B; font-weight:600;">{c_pct:.1f}% OF CATALOG</div>
                </div>
              </div>
            </div>
            """))
            
            col_radar, col_breakdown = st.columns([1, 1])
            
            with col_radar:
                # Centroid Radar Chart
                c_vals = [float(cluster_means.loc[c_id, f]) for f in RADAR_FEATURES]
                c_vals.append(c_vals[0])
                categories_closed = [f.capitalize() for f in RADAR_FEATURES] + [RADAR_FEATURES[0].capitalize()]
                
                radar_fig = go.Figure()
                radar_fig.add_trace(go.Scatterpolar(
                    r=c_vals, theta=categories_closed,
                    fill='toself', name=f"Cluster {c_id}",
                    line_color=cfg['color'],
                    fillcolor=f"rgba({int(cfg['color'][1:3],16)}, {int(cfg['color'][3:5],16)}, {int(cfg['color'][5:7],16)}, 0.3)"
                ))
                radar_fig.update_layout(
                    polar=dict(
                        radialaxis=dict(visible=True, range=[0, 1], color="#64748B"),
                        bgcolor="rgba(20, 27, 36, 0.6)"
                    ),
                    title=dict(text=f"Centroid Acoustic Profile (Cluster {c_id})", font=dict(color="#FFFFFF", size=13)),
                    showlegend=False
                )
                apply_plotly_theme(radar_fig, height=330)
                st.plotly_chart(radar_fig, width="stretch")
                
            with col_breakdown:
                st.markdown("#### Top Genres & Playlists in Cluster")
                # Top Genres in this cluster
                g_counts = c_tracks['playlist_genre'].value_counts(normalize=True).head(4) * 100
                st.markdown("**Dominant Genres:**")
                for g_name, g_share in g_counts.items():
                    st.markdown(f"- **{g_name.upper()}**: {g_share:.1f}% of cluster")
                    
                st.markdown("**Top Playlists Containing These Tracks:**")
                p_counts = c_tracks['playlist_name'].value_counts().head(4)
                for p_name, count in p_counts.items():
                    st.markdown(f"- *{p_name}* ({count} songs)")
                    
            # 5 Most Representative Exemplar Tracks
            st.markdown("---")
            st.markdown("#### Most Representative Exemplar Tracks (Closest to Centroid)")
            
            # Find tracks with minimum Euclidean distance to this cluster centroid
            centroid_vec = cluster_means.loc[c_id, AUDIO_FEATURES].values
            c_track_vecs = c_tracks[AUDIO_FEATURES].values
            dists = np.linalg.norm(c_track_vecs - centroid_vec, axis=1)
            
            top_exemplar_indices = c_tracks.index[np.argsort(dists)[:5]]
            exemplars_df = df.loc[top_exemplar_indices].copy()
            exemplars_df['centroid_proximity'] = np.round((1.0 / (1.0 + np.sort(dists)[:5])) * 100, 1)
            
            disp_cols = ['track_name', 'track_artist', 'playlist_genre', 'playlist_subgenre', 
                         'centroid_proximity', 'danceability', 'energy', 'valence', 'track_popularity']
            st.dataframe(exemplars_df[disp_cols], width="stretch", hide_index=True)

if __name__ == "__main__":
    show()
