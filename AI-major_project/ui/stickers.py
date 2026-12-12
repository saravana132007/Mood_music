"""Original vector stickers, badges, and brand assets for SoundScape.

All assets are pure inline SVGs crafted with flat geometry, rounded corners,
crisp outlines, and subtle drop shadows. No emoji characters are used.
"""

import base64

# Original SoundScape Brand Mark (Vinyl Record + Sound Wave)
SOUNDSCAPE_LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 50" width="200" height="42" fill="none">
  <defs>
    <linearGradient id="ssGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1ED760"/>
      <stop offset="50%" stop-color="#00E5FF"/>
      <stop offset="100%" stop-color="#8A2BE2"/>
    </linearGradient>
    <filter id="shadow" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#000" flood-opacity="0.4"/>
    </filter>
  </defs>
  <!-- Vinyl Record Icon -->
  <g filter="url(#shadow)">
    <circle cx="26" cy="25" r="21" fill="#141B24" stroke="url(#ssGrad)" stroke-width="2.5"/>
    <circle cx="26" cy="25" r="15" fill="none" stroke="#253243" stroke-width="1.2" stroke-dasharray="2 3"/>
    <circle cx="26" cy="25" r="9" fill="none" stroke="#253243" stroke-width="1.2"/>
    <circle cx="26" cy="25" r="6" fill="url(#ssGrad)"/>
    <circle cx="26" cy="25" r="2.2" fill="#0B0F14"/>
    <!-- Dynamic soundwave bars flowing from vinyl -->
    <rect x="52" y="20" width="3.5" height="10" rx="1.75" fill="#1ED760"/>
    <rect x="58" y="14" width="3.5" height="22" rx="1.75" fill="#00E5FF"/>
    <rect x="64" y="10" width="3.5" height="30" rx="1.75" fill="#8A2BE2"/>
    <rect x="70" y="16" width="3.5" height="18" rx="1.75" fill="#1ED760"/>
  </g>
  <!-- Typography -->
  <text x="82" y="32" font-family="'Plus Jakarta Sans', system-ui, -apple-system, sans-serif" 
        font-size="22" font-weight="800" fill="#FFFFFF" letter-spacing="-0.5">Sound<tspan fill="url(#ssGrad)">Scape</tspan></text>
</svg>"""

# Favicon SVG (Compact Vinyl + Wave)
FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64" fill="none">
  <rect width="64" height="64" rx="16" fill="#0B0F14"/>
  <circle cx="32" cy="32" r="24" fill="#141B24" stroke="#1ED760" stroke-width="3"/>
  <circle cx="32" cy="32" r="17" stroke="#253243" stroke-width="1.5" stroke-dasharray="3 3"/>
  <circle cx="32" cy="32" r="9" fill="#00E5FF"/>
  <circle cx="32" cy="32" r="3" fill="#0B0F14"/>
</svg>"""

def get_favicon_data_uri():
    """Return data URI for Streamlit page_icon."""
    encoded = base64.b64encode(FAVICON_SVG.encode('utf-8')).decode('utf-8')
    return f"data:image/svg+xml;base64,{encoded}"

# 14+ Original SVG Stickers
RAW_STICKERS = {
    "vinyl": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
      <circle cx="40" cy="40" r="36" fill="#121820" stroke="#FFFFFF" stroke-width="4"/>
      <circle cx="40" cy="40" r="26" fill="none" stroke="#2C3B4D" stroke-width="2"/>
      <circle cx="40" cy="40" r="18" fill="none" stroke="#2C3B4D" stroke-width="2" stroke-dasharray="4 4"/>
      <circle cx="40" cy="40" r="12" fill="#1ED760"/>
      <circle cx="40" cy="40" r="4" fill="#FFFFFF"/>
    </svg>""",
    
    "headphones": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
      <path d="M16 46 V34 A24 24 0 0 1 64 34 V46" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round"/>
      <path d="M16 46 V34 A24 24 0 0 1 64 34 V46" fill="none" stroke="#00E5FF" stroke-width="3" stroke-linecap="round"/>
      <rect x="10" y="42" width="14" height="22" rx="7" fill="#1ED760" stroke="#FFFFFF" stroke-width="3"/>
      <rect x="56" y="42" width="14" height="22" rx="7" fill="#1ED760" stroke="#FFFFFF" stroke-width="3"/>
    </svg>""",
    
    "microphone": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
      <rect x="28" y="14" width="24" height="34" rx="12" fill="#8A2BE2" stroke="#FFFFFF" stroke-width="4"/>
      <line x1="28" y1="26" x2="52" y2="26" stroke="#FFFFFF" stroke-width="2.5"/>
      <line x1="28" y1="36" x2="52" y2="36" stroke="#FFFFFF" stroke-width="2.5"/>
      <path d="M22 36 C22 50 58 50 58 36" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round"/>
      <path d="M40 50 V64 M28 64 H52" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round"/>
    </svg>""",
    
    "electric_guitar": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
      <path d="M20 54 C16 42 28 32 36 38 C42 42 34 56 46 58 C56 60 54 72 40 72 C26 72 24 64 20 54 Z" 
            fill="#FF007F" stroke="#FFFFFF" stroke-width="4"/>
      <circle cx="36" cy="52" r="6" fill="#141B24" stroke="#FFFFFF" stroke-width="2"/>
      <path d="M42 34 L66 10" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"/>
      <path d="M64 8 L70 14" stroke="#00E5FF" stroke-width="4" stroke-linecap="round"/>
    </svg>""",
    
    "equalizer_bars": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
      <rect x="12" y="34" width="9" height="34" rx="4.5" fill="#1ED760" stroke="#FFFFFF" stroke-width="3"/>
      <rect x="26" y="16" width="9" height="52" rx="4.5" fill="#00E5FF" stroke="#FFFFFF" stroke-width="3"/>
      <rect x="40" y="24" width="9" height="44" rx="4.5" fill="#8A2BE2" stroke="#FFFFFF" stroke-width="3"/>
      <rect x="54" y="38" width="9" height="30" rx="4.5" fill="#FF007F" stroke="#FFFFFF" stroke-width="3"/>
    </svg>""",
    
    "piano_keys": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
      <rect x="12" y="18" width="56" height="44" rx="6" fill="#FFFFFF" stroke="#141B24" stroke-width="4"/>
      <line x1="26" y1="18" x2="26" y2="62" stroke="#141B24" stroke-width="2"/>
      <line x1="40" y1="18" x2="40" y2="62" stroke="#141B24" stroke-width="2"/>
      <line x1="54" y1="18" x2="54" y2="62" stroke="#141B24" stroke-width="2"/>
      <rect x="20" y="18" width="8" height="26" rx="2" fill="#141B24"/>
      <rect x="34" y="18" width="8" height="26" rx="2" fill="#141B24"/>
      <rect x="48" y="18" width="8" height="26" rx="2" fill="#141B24"/>
    </svg>""",
    
    "dj_turntable": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
      <rect x="10" y="14" width="60" height="52" rx="8" fill="#1A2430" stroke="#FFFFFF" stroke-width="4"/>
      <circle cx="34" cy="40" r="18" fill="#121820" stroke="#1ED760" stroke-width="2"/>
      <circle cx="34" cy="40" r="5" fill="#00E5FF"/>
      <path d="M58 22 L52 38 L48 37" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round"/>
      <circle cx="58" cy="22" r="3" fill="#FF007F"/>
      <circle cx="60" cy="54" r="3" fill="#1ED760"/>
    </svg>""",
    
    "play_button": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
      <circle cx="40" cy="40" r="34" fill="#1ED760" stroke="#FFFFFF" stroke-width="4"/>
      <polygon points="32,26 56,40 32,54" fill="#0B0F14"/>
    </svg>""",
    
    "heart": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
      <path d="M40 68 C16 48 8 34 8 24 A16 16 0 0 1 40 18 A16 16 0 0 1 72 24 C72 34 64 48 40 68 Z" 
            fill="#FF007F" stroke="#FFFFFF" stroke-width="4"/>
    </svg>""",
    
    "shuffle": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
      <rect x="10" y="10" width="60" height="60" rx="14" fill="#8A2BE2" stroke="#FFFFFF" stroke-width="4"/>
      <path d="M22 28 H30 L48 52 H58 M52 46 L58 52 L52 58" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M22 52 H30 L36 44 M42 36 L48 28 H58 M52 22 L58 28 L52 34" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>""",
    
    "galaxy_orbit": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
      <circle cx="40" cy="40" r="16" fill="#00E5FF" stroke="#FFFFFF" stroke-width="4"/>
      <ellipse cx="40" cy="40" rx="34" ry="14" transform="rotate(-25 40 40)" 
               fill="none" stroke="#1ED760" stroke-width="3.5" stroke-dasharray="5 3"/>
      <circle cx="64" cy="28" r="5" fill="#FF007F" stroke="#FFFFFF" stroke-width="2"/>
    </svg>""",
    
    "radar_chart": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
      <polygon points="40,12 66,32 56,64 24,64 14,32" fill="none" stroke="#FFFFFF" stroke-width="3"/>
      <polygon points="40,24 54,35 48,52 32,52 26,35" fill="none" stroke="#253243" stroke-width="2"/>
      <polygon points="40,18 60,34 50,58 30,58 20,38" fill="#1ED760" fill-opacity="0.45" stroke="#1ED760" stroke-width="3"/>
      <line x1="40" y1="40" x2="40" y2="12" stroke="#FFFFFF" stroke-width="1.5"/>
      <line x1="40" y1="40" x2="66" y2="32" stroke="#FFFFFF" stroke-width="1.5"/>
      <line x1="40" y1="40" x2="56" y2="64" stroke="#FFFFFF" stroke-width="1.5"/>
      <line x1="40" y1="40" x2="24" y2="64" stroke="#FFFFFF" stroke-width="1.5"/>
      <line x1="40" y1="40" x2="14" y2="32" stroke="#FFFFFF" stroke-width="1.5"/>
    </svg>""",
    
    "playlist": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
      <rect x="12" y="10" width="56" height="60" rx="10" fill="#141B24" stroke="#FFFFFF" stroke-width="4"/>
      <line x1="22" y1="24" x2="44" y2="24" stroke="#00E5FF" stroke-width="4" stroke-linecap="round"/>
      <line x1="22" y1="36" x2="40" y2="36" stroke="#00E5FF" stroke-width="4" stroke-linecap="round"/>
      <line x1="22" y1="48" x2="34" y2="48" stroke="#00E5FF" stroke-width="4" stroke-linecap="round"/>
      <circle cx="52" cy="50" r="5" fill="#1ED760"/>
      <path d="M57 50 V32 L64 30" fill="none" stroke="#1ED760" stroke-width="3" stroke-linecap="round"/>
    </svg>""",
    
    "sparkle_star": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
      <path d="M40 8 C40 26 54 40 72 40 C54 40 40 54 40 72 C40 54 26 40 8 40 C26 40 40 26 40 8 Z" 
            fill="#FFD700" stroke="#FFFFFF" stroke-width="4"/>
      <circle cx="62" cy="18" r="4" fill="#FFFFFF"/>
    </svg>"""
}

# 6 Genre SVG Badges
GENRE_CONFIG = {
    "rap": {"color": "#FF8C00", "label": "RAP", "icon": "mic"},
    "pop": {"color": "#FF1493", "label": "POP", "icon": "star"},
    "edm": {"color": "#00E5FF", "label": "EDM", "icon": "bolt"},
    "r&b": {"color": "#9B51E0", "label": "R&B", "icon": "heart"},
    "rock": {"color": "#E63946", "label": "ROCK", "icon": "guitar"},
    "latin": {"color": "#2EC4B6", "label": "LATIN", "icon": "flame"}
}

# 6 Unique Cluster Profiles (fixes duplicate naming)
CLUSTER_CONFIG = {
    0: {
        "name": "Ambient & Instrumental Build",
        "short": "Instrumental EDM",
        "color": "#00E5FF",
        "description": "High energy, low acousticness, electronic synthesis and driving ambient rhythm."
    },
    1: {
        "name": "Rhythmic Rap & Heavy Cadence",
        "short": "Hip-Hop Cadence",
        "color": "#FF8C00",
        "description": "High speechiness, prominent beat tempo, syncopated vocal delivery and trap rhythms."
    },
    2: {
        "name": "Intense & High-Power Drive",
        "short": "Driving Rock & EDM",
        "color": "#E63946",
        "description": "Maximum loudness, fast percussion, dynamic distortion, rock and electro-house power."
    },
    3: {
        "name": "Upbeat Dance & Latin Groove",
        "short": "Upbeat Dance & Latin",
        "color": "#2EC4B6",
        "description": "High danceability, high positive valence, vibrant syncopation and cheerful melodic groove."
    },
    4: {
        "name": "Acoustic Ballad & Melancholy",
        "short": "Acoustic & Chill",
        "color": "#9B51E0",
        "description": "High acousticness, organic instruments, contemplative pacing and softer vocal presence."
    },
    5: {
        "name": "Melodic Pop & Smooth R&B",
        "short": "Melodic Pop & R&B",
        "color": "#FF1493",
        "description": "Balanced acoustic-electronic textures, polished vocal harmonies, commercial pop hooks."
    }
}

def render_sticker(name, size=46, rotate=0, shadow=True):
    """Render an original SVG sticker as an inline HTML block with optional rotation and shadow."""
    svg = RAW_STICKERS.get(name, RAW_STICKERS["vinyl"])
    shadow_css = "filter: drop-shadow(0 4px 8px rgba(0,0,0,0.45));" if shadow else ""
    rotate_css = f"transform: rotate({rotate}deg);" if rotate else ""
    return f"""<div style="display:inline-flex; align-items:center; justify-content:center; 
                width:{size}px; height:{size}px; {shadow_css} {rotate_css} 
                transition: transform 0.25s ease;" class="soundscape-sticker">
      {svg}
    </div>"""

def render_genre_badge(genre, size="normal"):
    """Render a colored, outlined SVG genre badge."""
    g_key = str(genre).lower().strip()
    cfg = GENRE_CONFIG.get(g_key, {"color": "#8A2BE2", "label": str(genre).upper()})
    
    font_size = "11px" if size == "normal" else "9px"
    padding = "3px 10px" if size == "normal" else "2px 6px"
    
    return f"""<span style="display:inline-flex; align-items:center; gap:5px;
                  background: rgba({int(cfg['color'][1:3],16)}, {int(cfg['color'][3:5],16)}, {int(cfg['color'][5:7],16)}, 0.18);
                  color: {cfg['color']}; border: 1.5px solid {cfg['color']};
                  border-radius: 999px; padding: {padding}; font-size: {font_size};
                  font-weight: 700; letter-spacing: 0.5px; text-transform: uppercase;">
      <span style="width:6px; height:6px; border-radius:50%; background:{cfg['color']};"></span>
      {cfg['label']}
    </span>"""

def render_cluster_chip(cluster_id):
    """Render a colored cluster chip with its unique palette."""
    cid = int(cluster_id) if str(cluster_id).isdigit() else 0
    cfg = CLUSTER_CONFIG.get(cid, CLUSTER_CONFIG[0])
    return f"""<span style="display:inline-flex; align-items:center; gap:5px;
                  background: rgba(255,255,255,0.06); color: #E0E6ED;
                  border: 1px solid rgba(255,255,255,0.18);
                  border-left: 3.5px solid {cfg['color']};
                  border-radius: 8px; padding: 3px 8px; font-size: 11px;
                  font-weight: 600;">
      Cluster {cid}: {cfg['short']}
    </span>"""
