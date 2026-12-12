"""Theme, global styling, design tokens, and Plotly templates for SoundScape.

Implements a dark-first aesthetic with glassmorphism, fluid typography,
custom equalizer keyframe animations, conic-gradient progress rings,
and modern component classes. No emoji characters are used.
"""

GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

:root {
  --bg-main: #0B0F14;
  --bg-surface: #141B24;
  --bg-surface-elevated: #1B2430;
  --bg-surface-highlight: #232E3D;
  --text-primary: #F0F4F8;
  --text-secondary: #94A3B8;
  --text-muted: #64748B;
  --accent-green: #1ED760;
  --accent-cyan: #00E5FF;
  --accent-violet: #8A2BE2;
  --accent-pink: #FF007F;
  --accent-amber: #FFB703;
  --border-subtle: rgba(255, 255, 255, 0.08);
  --border-focus: rgba(30, 215, 96, 0.5);
  --radius-sm: 8px;
  --radius-md: 14px;
  --radius-lg: 20px;
  --radius-full: 9999px;
  --shadow-subtle: 0 4px 12px rgba(0, 0, 0, 0.3);
  --shadow-hover: 0 8px 24px rgba(0, 0, 0, 0.45);
  --font-sans: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

/* Global Typography & Background */
html, body {
  font-family: var(--font-sans) !important;
  color: var(--text-primary) !important;
  background-color: var(--bg-main) !important;
}

.stApp {
  font-family: var(--font-sans) !important;
  background: radial-gradient(circle at 15% 15%, rgba(0, 229, 255, 0.04) 0%, transparent 45%),
              radial-gradient(circle at 85% 85%, rgba(138, 43, 226, 0.04) 0%, transparent 45%),
              var(--bg-main) !important;
  color: var(--text-primary) !important;
}

/* Header & Navigation Chrome */
#MainMenu { display: none !important; }
footer { display: none !important; }
.stAppDeployButton { display: none !important; }
header[data-testid="stHeader"] {
  background: transparent !important;
}

/* Ensure Main Container Padding */
.stMainBlockContainer, [data-testid="stMainBlockContainer"] {
  padding-top: 2rem !important;
  padding-bottom: 3rem !important;
}

/* Custom Scrollbar */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}
::-webkit-scrollbar-track {
  background: var(--bg-main);
}
::-webkit-scrollbar-thumb {
  background: var(--bg-surface-highlight);
  border-radius: var(--radius-full);
}
::-webkit-scrollbar-thumb:hover {
  background: var(--accent-green);
}

/* Sidebar Custom Styling */
section[data-testid="stSidebar"] {
  background-color: #0E141B !important;
  border-right: 1px solid var(--border-subtle) !important;
}

section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {
  gap: 0.6rem;
}

/* Buttons */
.stButton > button {
  font-family: var(--font-sans) !important;
  font-weight: 600 !important;
  border-radius: var(--radius-md) !important;
  padding: 0.5rem 1.25rem !important;
  border: 1px solid var(--border-subtle) !important;
  background: linear-gradient(135deg, var(--bg-surface-elevated), var(--bg-surface-highlight)) !important;
  color: var(--text-primary) !important;
  transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1) !important;
}

.stButton > button:hover {
  transform: translateY(-2px);
  border-color: var(--accent-green) !important;
  box-shadow: 0 4px 16px rgba(30, 215, 96, 0.25) !important;
  color: #FFFFFF !important;
}

/* Primary Button Modifier */
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #1ED760, #00E5FF) !important;
  color: #0B0F14 !important;
  font-weight: 700 !important;
  border: none !important;
}
.stButton > button[kind="primary"]:hover {
  box-shadow: 0 6px 20px rgba(0, 229, 255, 0.4) !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
  gap: 8px;
  background-color: var(--bg-surface);
  padding: 6px;
  border-radius: var(--radius-md);
  border: 1px solid var(--border-subtle);
}

.stTabs [data-baseweb="tab"] {
  font-family: var(--font-sans);
  font-weight: 600;
  color: var(--text-secondary);
  border-radius: var(--radius-sm);
  padding: 8px 16px;
  transition: all 0.2s ease;
}

.stTabs [aria-selected="true"] {
  background: var(--bg-surface-highlight) !important;
  color: var(--accent-green) !important;
  border-bottom: 2px solid var(--accent-green);
}

/* Inputs, Selectboxes, and Multiselects */
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
input[type="text"] {
  background-color: var(--bg-surface-elevated) !important;
  border-color: var(--border-subtle) !important;
  color: var(--text-primary) !important;
  border-radius: var(--radius-sm) !important;
}

div[data-baseweb="select"] span {
  color: var(--text-primary) !important;
}

div[data-baseweb="popover"], div[data-baseweb="menu"] {
  background-color: var(--bg-surface-elevated) !important;
  border: 1px solid var(--border-subtle) !important;
}

/* Dataframe containers */
div[data-testid="stDataFrame"] {
  border: 1px solid var(--border-subtle) !important;
  border-radius: var(--radius-md) !important;
  overflow: hidden !important;
}

/* Metric / KPI Cards */
.soundscape-kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  margin: 16px 0 24px 0;
}

.soundscape-kpi-card {
  background: linear-gradient(145deg, rgba(20, 27, 36, 0.8), rgba(27, 36, 48, 0.6));
  backdrop-filter: blur(12px);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  padding: 18px 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  transition: transform 0.2s ease, border-color 0.2s ease;
}

.soundscape-kpi-card:hover {
  transform: translateY(-3px);
  border-color: rgba(30, 215, 96, 0.4);
  box-shadow: var(--shadow-hover);
}

.soundscape-kpi-val {
  font-size: 26px;
  font-weight: 800;
  color: #FFFFFF;
  line-height: 1.1;
}

.soundscape-kpi-lbl {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  letter-spacing: 0.5px;
  text-transform: uppercase;
}

/* Recommendation Card Grid */
.soundscape-rec-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 18px;
  margin-top: 18px;
}

.soundscape-rec-card {
  background: linear-gradient(160deg, #161E28 0%, #1A2432 100%);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 20px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  box-shadow: var(--shadow-subtle);
  transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
  position: relative;
  overflow: hidden;
}

.soundscape-rec-card:hover {
  transform: translateY(-5px);
  border-color: rgba(0, 229, 255, 0.4);
  box-shadow: 0 12px 28px rgba(0, 0, 0, 0.55);
}

/* Conic Gradient Similarity Progress Ring */
.similarity-ring-wrapper {
  position: relative;
  width: 58px;
  height: 58px;
  flex-shrink: 0;
}

.similarity-ring {
  width: 58px;
  height: 58px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.similarity-ring-inner {
  width: 44px;
  height: 44px;
  background: #141B24;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 800;
  color: #FFFFFF;
}

/* Mini Audio Feature Progress Bar */
.mini-bar-container {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 5px;
  font-size: 11px;
}
.mini-bar-label {
  width: 75px;
  color: var(--text-secondary);
  font-weight: 500;
}
.mini-bar-track {
  flex-grow: 1;
  height: 6px;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 3px;
  overflow: hidden;
}
.mini-bar-fill {
  height: 100%;
  border-radius: 3px;
}

/* Animated Equalizer in Hero */
@keyframes soundBars {
  0%   { height: 8px; }
  50%  { height: 32px; }
  100% { height: 8px; }
}

.equalizer-bar {
  width: 4px;
  background: linear-gradient(180deg, var(--accent-cyan), var(--accent-green));
  border-radius: 2px;
  animation: soundBars 1.2s infinite ease-in-out;
}
.eq-1 { animation-delay: 0.1s; }
.eq-2 { animation-delay: 0.4s; }
.eq-3 { animation-delay: 0.2s; }
.eq-4 { animation-delay: 0.6s; }
.eq-5 { animation-delay: 0.3s; }

@media (prefers-reduced-motion: reduce) {
  .equalizer-bar {
    animation: none !important;
    height: 18px !important;
  }
  .soundscape-rec-card:hover {
    transform: none !important;
  }
}
</style>
"""

def inject_theme():
    """Inject custom CSS into the Streamlit app using native st.html."""
    import streamlit as st
    st.html(GLOBAL_CSS)

def apply_plotly_theme(fig, height=None, title=None):
    """Apply SoundScape dark theme to Plotly figure."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(20, 27, 36, 0.6)",
        font=dict(
            family="'Plus Jakarta Sans', system-ui, -apple-system, sans-serif",
            color="#E2E8F0",
            size=12
        ),
        title=dict(
            text=title if title else (fig.layout.title.text if fig.layout.title else ""),
            font=dict(size=14, color="#FFFFFF", family="'Plus Jakarta Sans', sans-serif"),
            x=0.02,
            y=0.96
        ),
        margin=dict(l=40, r=40, t=50, b=40),
        xaxis=dict(
            gridcolor="rgba(255, 255, 255, 0.07)",
            zerolinecolor="rgba(255, 255, 255, 0.15)",
            tickfont=dict(size=10, color="#94A3B8")
        ),
        yaxis=dict(
            gridcolor="rgba(255, 255, 255, 0.07)",
            zerolinecolor="rgba(255, 255, 255, 0.15)",
            tickfont=dict(size=10, color="#94A3B8")
        ),
        legend=dict(
            bgcolor="rgba(14, 20, 27, 0.8)",
            bordercolor="rgba(255, 255, 255, 0.1)",
            borderwidth=1,
            font=dict(size=11, color="#CBD5E1")
        )
    )
    if height:
        fig.update_layout(height=height)
    return fig
