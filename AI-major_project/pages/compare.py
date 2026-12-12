"""Compare Two Songs Page for SoundScape.

Features:
- Side-by-side song selector
- Overlaid Plotly radar comparison chart
- Feature-by-feature difference bar chart
- Exact cosine similarity percentage
- Plain-English acoustic comparison summary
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
import pandas as pd
import plotly.graph_objects as go
from src.core_loader import ensure_session_state
from ui.stickers import render_sticker, render_genre_badge, render_cluster_chip
from ui.theme import apply_plotly_theme

RADAR_FEATURES = ['danceability', 'energy', 'speechiness', 'acousticness', 'liveness', 'valence']

def show():
    ensure_session_state()
    recommender = st.session_state.recommender
    df = st.session_state.df
    
    st.markdown("### Acoustic Song Comparison")
    st.markdown("Select any two songs from the catalog to dissect their acoustic differences side-by-side.")
    
    col1, col2 = st.columns(2)
    
    sample_tracks = [
        "The Box - Roddy Ricch",
        "Blinding Lights - The Weeknd",
        "Bad Guy - Billie Eilish",
        "Shape of You - Ed Sheeran",
        "Bohemian Rhapsody - Queen",
        "Lean On - Major Lazer",
        "Lose Yourself - Eminem"
    ]
    
    # Auto-load selected track if inspected from Discover
    comp_track = st.session_state.get('selected_track_for_compare')
    if comp_track and 'track_name' in comp_track:
        label = f"{comp_track['track_name']} - {comp_track.get('track_artist', '')}"
        if label not in sample_tracks:
            sample_tracks.insert(1, label)
            
    with col1:
        st.markdown("#### Track 1 (Reference)")
        t1_sel = st.selectbox("Select Track 1:", sample_tracks, index=0)
        t1_name = t1_sel.split(" - ")[0]
        t1_match = df[df['track_name'] == t1_name].iloc[0]
        
    with col2:
        st.markdown("#### Track 2 (Comparison)")
        t2_default_idx = 1 if len(sample_tracks) > 1 else 0
        t2_sel = st.selectbox("Select Track 2:", sample_tracks, index=t2_default_idx)
        t2_name = t2_sel.split(" - ")[0]
        t2_match = df[df['track_name'] == t2_name].iloc[0]
        
    idx1 = df[df['track_name'] == t1_name].index[0]
    idx2 = df[df['track_name'] == t2_name].index[0]
    
    comp_res = recommender.compare_two_tracks(idx1, idx2)
    sim_pct = comp_res['similarity_pct']
    
    st.markdown("---")
    
    # Similarity Headline
    st.html(textwrap.dedent(f"""
    <div style="background: rgba(20, 27, 36, 0.7); border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 14px; padding: 18px 24px; display:flex; justify-content:space-between; align-items:center; margin-bottom:20px;">
      <div>
        <div style="font-size:12px; font-weight:700; color:#94A3B8; text-transform:uppercase;">Overall Acoustic Similarity</div>
        <div style="font-size:28px; font-weight:800; color:#FFFFFF;">{sim_pct:.1f}% Match</div>
      </div>
      <div style="display:flex; gap:16px;">
        <div>{render_genre_badge(t1_match['playlist_genre'])}</div>
        <div>{render_genre_badge(t2_match['playlist_genre'])}</div>
      </div>
    </div>
    """))
    
    # Overlaid Radar Chart & Feature Diff Chart
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        # Plotly Radar Chart
        categories = [f.capitalize() for f in RADAR_FEATURES]
        v1 = [float(t1_match[f]) for f in RADAR_FEATURES]
        v1.append(v1[0])
        v2 = [float(t2_match[f]) for f in RADAR_FEATURES]
        v2.append(v2[0])
        categories_closed = categories + [categories[0]]
        
        radar_fig = go.Figure()
        radar_fig.add_trace(go.Scatterpolar(
            r=v1, theta=categories_closed,
            fill='toself', name=f"{t1_match['track_name']}",
            line_color='#1ED760', fillcolor='rgba(30, 215, 96, 0.25)'
        ))
        radar_fig.add_trace(go.Scatterpolar(
            r=v2, theta=categories_closed,
            fill='toself', name=f"{t2_match['track_name']}",
            line_color='#00E5FF', fillcolor='rgba(0, 229, 255, 0.25)'
        ))
        
        radar_fig.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 1], color="#64748B"),
                bgcolor="rgba(20, 27, 36, 0.6)"
            ),
            title=dict(text="Overlaid Auditory Fingerprint (Radar)", font=dict(color="#FFFFFF", size=13)),
            showlegend=True
        )
        apply_plotly_theme(radar_fig, height=380)
        st.plotly_chart(radar_fig, width="stretch")
        
    with chart_col2:
        # Difference Bar Chart
        comp_df = comp_res['feature_comparison']
        diff_fig = go.Figure()
        
        bar_colors = ['#1ED760' if d >= 0 else '#FF007F' for d in comp_df['diff']]
        diff_fig.add_trace(go.Bar(
            y=comp_df['feature'],
            x=comp_df['diff'],
            orientation='h',
            marker_color=bar_colors,
            name='Net Difference (Track 2 - Track 1)'
        ))
        diff_fig.update_layout(
            title=dict(text=f"Acoustic Delta: {t2_match['track_name']} vs {t1_match['track_name']}", font=dict(color="#FFFFFF", size=13)),
            xaxis_title="Differential (Positive = Higher in Track 2)",
            yaxis_title="Feature"
        )
        apply_plotly_theme(diff_fig, height=380)
        st.plotly_chart(diff_fig, width="stretch")
        
    # Plain English Acoustic Contrast Summary
    st.markdown("#### Plain-English Audio Contrast Analysis")
    
    notes = []
    if abs(t1_match['energy'] - t2_match['energy']) > 0.20:
        higher_t = t1_match['track_name'] if t1_match['energy'] > t2_match['energy'] else t2_match['track_name']
        notes.append(f"- **Energy Dynamics:** '{higher_t}' carries noticeably more perceived sonic intensity, drive, and volume.")
    else:
        notes.append("- **Energy Dynamics:** Both songs share very comparable energetic weight and compression.")
        
    if abs(t1_match['danceability'] - t2_match['danceability']) > 0.15:
        higher_t = t1_match['track_name'] if t1_match['danceability'] > t2_match['danceability'] else t2_match['track_name']
        notes.append(f"- **Rhythmic Suitability:** '{higher_t}' has a stronger regular beat pattern suited for dancing.")
        
    if abs(t1_match['acousticness'] - t2_match['acousticness']) > 0.20:
        higher_t = t1_match['track_name'] if t1_match['acousticness'] > t2_match['acousticness'] else t2_match['track_name']
        notes.append(f"- **Instrumentation:** '{higher_t}' relies significantly more on organic acoustic instrumentation vs synthesized elements.")
        
    if abs(t1_match['valence'] - t2_match['valence']) > 0.20:
        higher_t = t1_match['track_name'] if t1_match['valence'] > t2_match['valence'] else t2_match['track_name']
        notes.append(f"- **Emotional Tone:** '{higher_t}' conveys a distinctly brighter and more positive emotional feeling.")
        
    for n in notes:
        st.markdown(n)

if __name__ == "__main__":
    show()
