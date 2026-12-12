# SoundScape: Acoustic Genre Intelligence & Music Discovery Web Application
**AI Major Project** | Developed using Python, Scikit-Learn, Streamlit, and Plotly

## Overview
SoundScape is a production-grade, full-stack music discovery and acoustic intelligence web platform built on the Spotify audio dataset (`spotify dataset.csv`). It completely satisfies all five directives specified in `Project 2 - Spotify Genre Grouping.docx`:

1. **Data Pre-processing:** Automated cleaning of missing metadata, deduplication of 4,477 cross-playlist collisions into 28,352 unique track vectors, feature engineering (release year extraction and duration conversion), and standard scaling across 11 continuous acoustic attributes.
2. **Exploratory Data Analysis & Visualizations:** 15 high-resolution generated figures (300 DPI) covering probability distributions, boxplot outlier spreads, genre and subgenre volume, multi-dimensional radar profiles, and historical evolution (1960–2020).
3. **Correlation Matrix:** Annotated Pearson correlation analysis uncovering primary linear dependencies (Energy vs. Loudness: +0.68, Energy vs. Acousticness: -0.54, Danceability vs. Valence: +0.33, and orthogonal speechiness independence).
4. **Unsupervised Genre Clustering:** Optimal cluster determination using the Elbow Method and Silhouette Analysis ($K = 6$), PCA and non-linear t-SNE manifold projections, and cross-tabulation heatmaps against `playlist_genre` and `playlist_name`.
5. **Content-Based Music Recommendation:** Sub-10ms vector dot-product similarity engine with Maximal Marginal Relevance (MMR) diversity reranking, fuzzy search fallback, multi-seed playlist sequencing, and direct Spotify integration.

---

## Architecture & Modular Structure

```
AI-major_project/
├── app.py                                  # SoundScape root entry point with st.navigation
├── main.py                                 # Automated end-to-end pipeline execution script
├── build_notebook.py                       # Automated Jupyter Notebook generator
├── spotify_genre_segmentation.ipynb        # Fully executed and pre-rendered Jupyter Notebook
├── requirements.txt                        # Python dependencies
├── PROJECT_REPORT.md                       # Comprehensive major project documentation
├── README.md                               # Project guide and audit reference
├── .gitignore                              # Repository ignore rules
├── ui/                                     # Custom presentation layer
│   ├── __init__.py                         # UI package initializer
│   ├── theme.py                            # Dark-first CSS tokens, glassmorphism, equalizer animation
│   ├── stickers.py                         # 14+ original inline SVG stickers & genre/cluster badges
│   └── components.py                       # Hero banner, KPI cards, similarity rings, feature bars
├── pages/                                  # Multi-page application views
│   ├── discover.py                         # Song discovery, typeahead search, MMR diversity, card grid
│   ├── mood_discovery.py                   # Activity presets, custom audio sliders, decade/genre filters
│   ├── playlist_builder.py                 # Multi-seed playlist generator, energy-flow chart, CSV export
│   ├── compare.py                          # Two-track side-by-side comparison & overlaid radar chart
│   ├── artist_explorer.py                  # Artist acoustic fingerprint & similar artist neighbors
│   ├── galaxy.py                           # Interactive Plotly ScatterGL manifold (PCA/t-SNE)
│   ├── clusters.py                         # Cluster explorer with unique names, centroids, and exemplars
│   ├── eda.py                              # Interactive Plotly EDA with expander for 15 PNG plots
│   ├── model_insights.py                   # Elbow/Silhouette curves, live K slider, quality benchmarks
│   ├── dataset.py                          # Searchable catalog table, column selector, CSV export
│   └── project_tracker.py                  # Project requirements compliance audit matrix
├── src/                                    # Machine learning and data processing core
│   ├── __init__.py                         # Core package initializer
│   ├── preprocessing.py                    # Cleaning, deduplication, feature scaling
│   ├── eda.py                              # Static visualization generation pipeline
│   ├── clustering.py                       # K-Means, Elbow, Silhouette, PCA, t-SNE
│   ├── recommender.py                      # Original recommendation engine
│   └── fast_recommender.py                 # Sub-10ms L2-normalized vector dot-product engine
├── models/                                 # Serialized model artifacts
│   ├── kmeans_k6.joblib                    # Fitted K-Means model (K=6)
│   ├── pca_2d.joblib                       # Fitted 2D PCA transformation matrix
│   └── spotify_clustered_tracks.csv        # Preprocessed catalog with cluster assignments
├── plots/                                  # 15 High-resolution generated PNG figures
│   ├── 01_audio_features_distribution.png
│   ├── 02_audio_features_boxplots.png
│   ├── 03_genre_distribution.png
│   ├── 04_subgenre_distribution.png
│   ├── 05_correlation_matrix.png
│   ├── 06_features_by_genre.png
│   ├── 07_top_artists_and_tracks.png
│   ├── 08_genre_radar_profiles.png
│   ├── 09_temporal_trends.png
│   ├── 10_elbow_method.png
│   ├── 11_silhouette_scores.png
│   ├── 12_pca_clusters_vs_genres.png
│   ├── 13_tsne_clusters.png
│   ├── 14_cluster_genre_heatmap.png
│   └── 15_playlist_names_clusters.png
└── tests/                                  # Automated test suite
    └── test_app.py                         # Unit tests & strict zero-emoji codebase scan
```

---

## Quick Start Guide

### 1. Install Dependencies
```bash
python -m pip install -r requirements.txt
```

### 2. Run Automated Pytest Test Suite
Validates that all recommender functions execute properly and strictly confirms zero emoji characters exist in any `.py` file across the codebase:
```bash
python -m pytest -v
```

### 3. Launch the SoundScape Web Application
Launches the interactive web application in your default web browser at `http://localhost:8501`:
```bash
streamlit run app.py
```

### 4. Run the Pipeline Script (CLI)
Executes data preprocessing, generates all 15 PNG plots into `plots/`, fits clustering models into `models/`, and tests recommendations across sample songs:
```bash
python main.py
```

### 5. Inspect the Executed Jupyter Notebook
Open the pre-rendered notebook with complete cell outputs, markdown documentation, formulas, and charts:
```bash
jupyter notebook spotify_genre_segmentation.ipynb
```

---

## Visual Design & Aesthetics

- **Original Brand Identity:** Branded as "SoundScape" with a custom vector logo mark (vinyl record with expanding audio sound wave). No Spotify logos or hotlinked assets are used.
- **Color System:** Dark-first palette (`#0B0F14` background, `#141B24` surface, `#1B2430` elevated card background) with neon accents (`#1ED760` green, `#00E5FF` cyan, `#8A2BE2` violet, `#FF007F` pink).
- **Zero-Emoji Compliance:** The UI strictly avoids emoji unicode characters, using Material icons for navigation and 14 original vector SVG stickers (`vinyl`, `headphones`, `microphone`, `electric_guitar`, `equalizer_bars`, `piano_keys`, `dj_turntable`, `play_button`, `heart`, `shuffle`, `galaxy_orbit`, `radar_chart`, `playlist`, `sparkle_star`).
- **Interactive Feedback:** Conic-gradient similarity progress rings, mini feature bars, dynamic equalizer bar animations, and custom Plotly dark themes.
