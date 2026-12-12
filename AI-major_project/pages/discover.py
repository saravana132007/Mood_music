"""Discover Page for SoundScape.

Features:
- Typeahead / fuzzy search with popular preset chips
- Diversity slider (MMR reranking)
- Cluster-constrained filtering toggle
- Responsive card grid with conic-gradient similarity rings
- Mini feature progress bars
- 'Why recommended' explanatory badge
- Favorite toggle and Spotify direct links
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
from ui.components import render_hero_banner, render_kpi_cards, render_similarity_ring, render_mini_feature_bars, compute_why_recommended

def show():
    ensure_session_state()
    # Hero Banner
    render_hero_banner()
    
    # Session state
    recommender = st.session_state.recommender
    df = st.session_state.df
    scaler = st.session_state.scaler
    
    if "favourites" not in st.session_state:
        st.session_state.favourites = []
        
    render_kpi_cards(len(df), df['playlist_genre'].nunique(), 24, 6)
    
    st.markdown("### Search & Discovery Configuration")
    
    # Preset chips
    preset_songs = [
        "The Box - Roddy Ricch",
        "Blinding Lights - The Weeknd",
        "Bad Guy - Billie Eilish",
        "Shape of You - Ed Sheeran",
        "Bohemian Rhapsody - Queen",
        "Lean On - Major Lazer",
        "Lose Yourself - Eminem"
    ]
    
    st.markdown("**Quick Preset Selections:**")
    preset_cols = st.columns(len(preset_songs))
    clicked_preset = None
    for i, p in enumerate(preset_songs):
        title = p.split(" - ")[0]
        if preset_cols[i].button(title, key=f"chip_{i}", width="stretch"):
            clicked_preset = p
            
    col_search, col_opts1, col_opts2 = st.columns([3, 1, 1])
    
    with col_search:
        default_query = clicked_preset.split(" - ")[0] if clicked_preset else "Blinding Lights"
        query_input = st.text_input("Enter Song Name or Artist:", value=default_query)
        
    with col_opts1:
        top_n = st.slider("Results count:", min_value=3, max_value=24, value=6)
        
    with col_opts2:
        diversity = st.slider("Diversity (MMR):", min_value=0.0, max_value=0.9, value=0.1, step=0.05,
                              help="Higher values promote acoustic variety among recommended songs.")
                              
    filter_cluster = st.toggle("Restrict strictly to identical cluster", value=False,
                               help="Filter recommendations to only include tracks from the exact same acoustic cluster.")
                               
    if query_input:
        with st.spinner("Analyzing acoustic features..."):
            seed_track, recs, suggestions = recommender.recommend_by_track(
                query_input, top_n=top_n, filter_cluster=filter_cluster, diversity=diversity
            )
            
        if seed_track is None:
            st.warning(f"Could not find exact track for '{query_input}'.")
            if suggestions:
                st.markdown("**Did you mean one of these catalog songs?**")
                for s in suggestions:
                    st.markdown(f"- {s}")
            return
            
        # Seed Track Summary Card
        st.markdown("---")
        st.markdown("#### Seed Track Acoustic Profile")
        
        c_badge = render_genre_badge(seed_track.get('playlist_genre', 'POP'))
        cl_badge = render_cluster_chip(seed_track.get('cluster', 0))
        
        st.html(textwrap.dedent(f"""
        <div style="background: rgba(20, 27, 36, 0.85); border: 1.5px solid rgba(30, 215, 96, 0.4);
                    border-radius: 16px; padding: 20px; margin-bottom: 24px; display: flex;
                    justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 16px;">
          <div style="display:flex; align-items:center; gap:16px;">
            {render_sticker('vinyl', size=52)}
            <div>
              <div style="font-size: 20px; font-weight: 800; color: #FFFFFF;">{seed_track['track_name']}</div>
              <div style="font-size: 14px; font-weight: 600; color: #94A3B8; margin-bottom: 6px;">{seed_track['track_artist']}</div>
              <div style="display:flex; gap:8px; align-items:center;">
                {c_badge}
                {cl_badge}
              </div>
            </div>
          </div>
          <div style="min-width: 260px;">
            {render_mini_feature_bars(seed_track['danceability'], seed_track['energy'], seed_track['valence'], seed_track['acousticness'])}
          </div>
        </div>
        """))
        
        # Recommendations Grid
        st.markdown(f"#### Top {len(recs)} Acoustically Similar Recommendations")
        
        cols = st.columns(3)
        for idx, row in recs.iterrows():
            col = cols[idx % 3]
            with col:
                why_text = compute_why_recommended(seed_track, row.to_dict())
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
                      <div style="font-size:11px; font-weight:700; color:#1ED760; letter-spacing:0.5px;">MATCH #{row['rank']}</div>
                      <div style="font-size:16px; font-weight:800; color:#FFFFFF; margin:2px 0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
                        {row['track_name']}
                      </div>
                      <div style="font-size:13px; color:#94A3B8; font-weight:500; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
                        {row['track_artist']}
                      </div>
                    </div>
                    {ring_html}
                  </div>
                  
                  <div style="display:flex; gap:6px; flex-wrap:wrap; margin-bottom:12px;">
                    {g_badge}
                    {c_chip}
                  </div>
                  
                  <div style="background:rgba(11, 15, 20, 0.5); padding:10px 12px; border-radius:10px; margin-bottom:12px;">
                    <div style="font-size:10px; font-weight:700; color:#00E5FF; text-transform:uppercase; margin-bottom:6px;">
                      {why_text}
                    </div>
                    {bars_html}
                  </div>
                  
                  <div style="display:flex; justify-content:space-between; align-items:center; margin-top:8px;">
                    <a href="{spotify_url}" target="_blank" style="text-decoration:none; font-size:12px; font-weight:700; color:#1ED760;">
                      Open in Spotify &rarr;
                    </a>
                    <span style="font-size:11px; color:#64748B;">Pop: {row.get('track_popularity', 0)}/100</span>
                  </div>
                </div>
                """
                st.html(textwrap.dedent(card_html))
                
                # Favorite Toggle & Preview Expander
                f_col1, f_col2 = st.columns([1, 1])
                fav_key = f"fav_{row.get('track_id', idx)}"
                is_fav = row['track_name'] in [f.get('track_name') for f in st.session_state.favourites]
                
                if f_col1.button("Saved" if is_fav else "Save Track", key=fav_key, width="stretch"):
                    if not is_fav:
                        st.session_state.favourites.append(row.to_dict())
                        st.toast(f"Saved '{row['track_name']}' to favorites library.")
                    else:
                        st.session_state.favourites = [f for f in st.session_state.favourites if f.get('track_name') != row['track_name']]
                        st.toast(f"Removed '{row['track_name']}' from favorites.")
                    st.rerun()
                    
                with f_col2:
                    with st.popover("Preview"):
                        st.markdown(f"**{row['track_name']}** by *{row['track_artist']}*")
                        if track_id:
                            embed_src = f"https://open.spotify.com/embed/track/{track_id}?utm_source=generator"
                            st.html(textwrap.dedent(f"""
                            <iframe style="border-radius:12px" src="{embed_src}" width="100%" height="152" frameBorder="0" allowfullscreen="" allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture" loading="lazy"></iframe>
                            """))
                        if st.button("Compare with Seed", key=f"cmp_{row.get('track_id', idx)}", width="stretch"):
                            st.session_state.selected_track_for_compare = row.to_dict()
                            st.success(f"Selected for comparison. Open 'Compare Songs' page in sidebar.")

if __name__ == "__main__":
    show()
