"""Reusable UI presentation components for SoundScape.

Provides hero banners, KPI cards, similarity progress rings,
feature bars, and responsive recommendation card builders.
No emoji characters are used.
"""

import textwrap
import streamlit as st
from ui.stickers import render_sticker, render_genre_badge, render_cluster_chip, SOUNDSCAPE_LOGO_SVG

def render_hero_banner():
    """Render the hero banner with animated equalizer and 3-step guide."""
    html = f"""
    <div style="background: linear-gradient(135deg, rgba(20, 27, 36, 0.95) 0%, rgba(14, 20, 27, 0.98) 100%),
                 radial-gradient(circle at 85% 15%, rgba(0, 229, 255, 0.12) 0%, transparent 60%);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 20px; padding: 28px 32px; margin-bottom: 24px; position: relative; overflow: hidden;">
      
      <!-- Top Bar: Logo & Equalizer Animation -->
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom: 16px;">
        <div>{SOUNDSCAPE_LOGO_SVG}</div>
        <div style="display:flex; align-items:flex-end; gap:4px; height:36px; padding-right:12px;">
          <div class="equalizer-bar eq-1"></div>
          <div class="equalizer-bar eq-2"></div>
          <div class="equalizer-bar eq-3"></div>
          <div class="equalizer-bar eq-4"></div>
          <div class="equalizer-bar eq-5"></div>
        </div>
      </div>
      
      <!-- Headline & Subtitle -->
      <h1 style="font-size: 26px; font-weight: 800; color: #FFFFFF; margin: 0 0 8px 0; letter-spacing: -0.5px;">
        Acoustic Genre Intelligence & Music Discovery
      </h1>
      <p style="font-size: 14px; color: #94A3B8; max-width: 780px; margin: 0 0 22px 0; line-height: 1.5;">
        Explore 28,352 unique tracks categorized across 11 acoustic features. Powered by unsupervised K-Means clustering,
        multidimensional manifold projections, and instantaneous vector similarity.
      </p>
      
      <!-- 3-Step Strip -->
      <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px;
                  background: rgba(11, 15, 20, 0.6); padding: 14px 18px; border-radius: 12px;
                  border: 1px solid rgba(255, 255, 255, 0.06);">
        <div style="display:flex; align-items:center; gap:12px;">
          <div style="width:28px; height:28px; border-radius:50%; background:#1ED760; color:#0B0F14;
                      display:flex; align-items:center; justify-content:center; font-weight:800; font-size:12px;">1</div>
          <div>
            <div style="font-size:12px; font-weight:700; color:#FFFFFF;">Select Seed Track</div>
            <div style="font-size:11px; color:#64748B;">Search any track, artist, or mood</div>
          </div>
        </div>
        <div style="display:flex; align-items:center; gap:12px;">
          <div style="width:28px; height:28px; border-radius:50%; background:#00E5FF; color:#0B0F14;
                      display:flex; align-items:center; justify-content:center; font-weight:800; font-size:12px;">2</div>
          <div>
            <div style="font-size:12px; font-weight:700; color:#FFFFFF;">Acoustic Matching</div>
            <div style="font-size:11px; color:#64748B;">Vectors matched in 11D audio space</div>
          </div>
        </div>
        <div style="display:flex; align-items:center; gap:12px;">
          <div style="width:28px; height:28px; border-radius:50%; background:#8A2BE2; color:#FFFFFF;
                      display:flex; align-items:center; justify-content:center; font-weight:800; font-size:12px;">3</div>
          <div>
            <div style="font-size:12px; font-weight:700; color:#FFFFFF;">Discover & Listen</div>
            <div style="font-size:11px; color:#64748B;">Ranked similarity with Spotify links</div>
          </div>
        </div>
      </div>
    </div>
    """
    st.html(textwrap.dedent(html))

def render_kpi_cards(tracks_count=28352, genres_count=6, subgenres_count=24, clusters_count=6):
    """Render a 4-card metric strip with vector stickers."""
    html = f"""
    <div class="soundscape-kpi-grid">
      <div class="soundscape-kpi-card">
        {render_sticker('vinyl', size=42)}
        <div>
          <div class="soundscape-kpi-val">{tracks_count:,}</div>
          <div class="soundscape-kpi-lbl">Catalog Tracks</div>
        </div>
      </div>
      <div class="soundscape-kpi-card">
        {render_sticker('headphones', size=42)}
        <div>
          <div class="soundscape-kpi-val">{genres_count}</div>
          <div class="soundscape-kpi-lbl">Core Genres</div>
        </div>
      </div>
      <div class="soundscape-kpi-card">
        {render_sticker('equalizer_bars', size=42)}
        <div>
          <div class="soundscape-kpi-val">{subgenres_count}</div>
          <div class="soundscape-kpi-lbl">Subgenres</div>
        </div>
      </div>
      <div class="soundscape-kpi-card">
        {render_sticker('galaxy_orbit', size=42)}
        <div>
          <div class="soundscape-kpi-val">{clusters_count}</div>
          <div class="soundscape-kpi-lbl">Learned Clusters</div>
        </div>
      </div>
    </div>
    """
    st.html(textwrap.dedent(html))

def render_similarity_ring(score_pct):
    """Generate HTML for a conic-gradient similarity ring."""
    val = max(0.0, min(100.0, float(score_pct)))
    # Gradient based on score tier
    if val >= 90:
        color = "#1ED760"
    elif val >= 75:
        color = "#00E5FF"
    elif val >= 60:
        color = "#FFB703"
    else:
        color = "#94A3B8"
        
    return f"""
    <div class="similarity-ring-wrapper" title="Similarity Score: {val:.1f}%">
      <div class="similarity-ring" style="background: conic-gradient({color} {val * 3.6}deg, rgba(255,255,255,0.08) 0deg);">
        <div class="similarity-ring-inner">
          {int(round(val))}%
        </div>
      </div>
    </div>
    """

def render_mini_feature_bars(danceability, energy, valence, acousticness):
    """Render compact horizontal progress bars for 4 primary normalized features."""
    items = [
        ("Dance", danceability, "#1ED760"),
        ("Energy", energy, "#00E5FF"),
        ("Mood", valence, "#FFB703"),
        ("Acoustic", acousticness, "#9B51E0")
    ]
    lines = []
    for lbl, val, col in items:
        pct = max(0, min(100, int(val * 100)))
        lines.append(f"""
        <div class="mini-bar-container">
          <span class="mini-bar-label">{lbl}</span>
          <div class="mini-bar-track">
            <div class="mini-bar-fill" style="width:{pct}%; background:{col};"></div>
          </div>
          <span style="font-size:10px; color:#CBD5E1; width:26px; text-align:right;">{val:.2f}</span>
        </div>
        """)
    return "".join(lines)

def compute_why_recommended(seed_dict, candidate_dict):
    """Compute the top 2-3 most aligned audio attributes between seed and candidate."""
    if not seed_dict:
        return "Strong overall audio vector proximity"
        
    diffs = []
    labels = {
        'danceability': 'Dance rhythm',
        'energy': 'Energy level',
        'loudness': 'Acoustic power',
        'valence': 'Mood & positivity',
        'acousticness': 'Acoustic texture',
        'tempo': 'Track tempo'
    }
    for feat, name in labels.items():
        if feat in seed_dict and feat in candidate_dict:
            s_val = float(seed_dict[feat])
            c_val = float(candidate_dict[feat])
            # Normalize tempo/loudness difference for comparison
            if feat == 'tempo':
                diff = abs(s_val - c_val) / 60.0
            elif feat == 'loudness':
                diff = abs(s_val - c_val) / 15.0
            else:
                diff = abs(s_val - c_val)
            diffs.append((diff, name))
            
    diffs.sort(key=lambda x: x[0])
    top_matches = [name for diff, name in diffs[:2]]
    return f"Matched on {', '.join(top_matches)}"
