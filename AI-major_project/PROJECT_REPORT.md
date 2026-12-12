# AI Major Project: Spotify Songs — Genre Segmentation & Music Recommendation System

**Course/Program:** AI Major Project  
**Based on:** `Project 2 - Spotify Genre Grouping.docx`  
**Dataset Resource:** `spotify dataset.csv` (32,833 entries, 23 attributes)  
**Implementation:** Python 3.14 (`numpy`, `pandas`, `scikit-learn`, `matplotlib`, `seaborn`, `streamlit`, `jupyter`)

---

## 1. Project Overview & Problem Statement

Modern music streaming services such as Spotify deliver hyper-personalized user experiences by analyzing musical content. Rather than relying solely on human genre labeling—which is subjective, prone to catalog bias, and often overlapping—Spotify's audio analysis algorithms compute objective auditory features for each audio track (e.g., *danceability, energy, acousticness, valence, speechiness, tempo, loudness*).

### Core Project Directives (from Project Instructions):
1. **Data Pre-processing Operations:** Handle missing values, resolve track-playlist collisions and duplicates, engineer temporal/duration features, and normalize/scale continuous audio features.
2. **Data Analysis & Visualizations:** Construct publication-quality plots to extract meaningful insights into audio distributions, genre proportions, and catalog properties.
3. **Correlation Matrix:** Compute and analyze the Pearson correlation matrix across all numeric features to uncover underlying acoustic dependencies.
4. **Cluster Identification & Plotting:** Determine the optimal number of clusters using the Elbow Method and Silhouette Analysis. Cluster tracks in the multidimensional audio space, apply dimensionality reduction (PCA and t-SNE), and cross-evaluate clusters against `playlist_genre` and `playlist_name`.
5. **Model Building & Recommendation System:** Construct an end-to-end content-based recommendation system that leverages acoustic similarity and learned cluster spaces to recommend top similar songs for any query.

---

## 2. Dataset Architecture & Pre-processing Operations

The raw dataset (`spotify dataset.csv`) contains **32,833 rows** and **23 columns**.

### 2.1 Feature Catalog
| Attribute | Type | Description |
| :--- | :--- | :--- |
| `track_id` | String | Unique Spotify ID for the audio track |
| `track_name` | String | Title of the song |
| `track_artist` | String | Performing artist or group |
| `track_popularity` | Integer | Spotify popularity metric (0 to 100) |
| `track_album_name` | String | Name of the parent album |
| `track_album_release_date` | String | Release date (`YYYY-MM-DD` or `YYYY`) |
| `playlist_name` | String | Name of the playlist from which the song was sampled |
| `playlist_genre` | String | High-level genre (6 categories: `edm`, `rap`, `pop`, `r&b`, `latin`, `rock`) |
| `playlist_subgenre` | String | Fine-grained subgenre (24 categories) |
| `danceability` | Float | Suitability for dancing (0.0 to 1.0) |
| `energy` | Float | Perceptual measure of intensity and activity (0.0 to 1.0) |
| `key` | Integer | Musical pitch class (0 to 11 using pitch class notation) |
| `loudness` | Float | Overall track loudness in decibels (dB, typical range -60 to 0 dB) |
| `mode` | Integer | Modality of track (1 = Major, 0 = Minor) |
| `speechiness` | Float | Presence of spoken words (0.0 to 1.0) |
| `acousticness` | Float | Confidence measure of whether the track is acoustic (0.0 to 1.0) |
| `instrumentalness` | Float | Predicts whether a track contains no vocals (0.0 to 1.0) |
| `liveness` | Float | Detects presence of an audience/live performance (0.0 to 1.0) |
| `valence` | Float | Musical positiveness/happiness conveyed by track (0.0 to 1.0) |
| `tempo` | Float | Overall estimated tempo in beats per minute (BPM) |
| `duration_ms` | Integer | Track duration in milliseconds |

### 2.2 Preprocessing Operations Applied
1. **Handling Missing Values:**
   - 5 records were missing `track_name`, `track_artist`, and `track_album_name`. Because track title and artist are essential identifiers for modeling and recommendations, these 5 rows were removed.
2. **De-duplication & Playlist Aggregation:**
   - The raw dataset contains tracks appearing across multiple playlists, resulting in 4,477 duplicate `track_id` rows.
   - For track-level clustering and vector recommendations, songs were deduplicated by `track_id`, yielding **28,352 unique track feature vectors**. All playlist memberships and subgenre tags were aggregated to prevent sampling bias.
3. **Feature Engineering:**
   - `release_year`: Extracted 4-digit release year from `track_album_release_date` (spanning 1957 to 2020).
   - `duration_min`: Converted `duration_ms` to minutes ($mean = 3.76$ minutes).
4. **Feature Standardization:**
   - Selected 11 core auditory features: `['danceability', 'energy', 'key', 'loudness', 'mode', 'speechiness', 'acousticness', 'instrumentalness', 'liveness', 'valence', 'tempo']`.
   - Scaled using `StandardScaler` ($\mu = 0, \sigma = 1$), ensuring unbounded features like `loudness` (dB) and `tempo` (BPM) do not dominate unit-scale features like `danceability` and `acousticness`.

---

## 3. Exploratory Data Analysis & Visualizations

Fifteen publication-quality figures were systematically generated and saved to the `plots/` directory:

| Figure File | Visualization Description | Key Finding |
| :--- | :--- | :--- |
| `01_audio_features_distribution.png` | Histograms and KDE plots for all 11 audio features | `danceability` and `valence` exhibit near-Gaussian distributions; `speechiness` and `instrumentalness` are right-skewed. |
| `02_audio_features_boxplots.png` | Boxplots displaying spread, quartiles, and outliers | Outliers are prevalent in `speechiness` (spoken word/rap) and `instrumentalness` (ambient/EDM tracks). |
| `03_genre_distribution.png` | Bar chart and percentage donut chart of 6 genres | Well-balanced dataset: EDM (18.4%), Rap (17.5%), Pop (16.8%), R&B (16.5%), Latin (15.7%), Rock (15.1%). |
| `04_subgenre_distribution.png` | Horizontal breakdown of 24 playlist subgenres | Progressive electro house, southern hip hop, and indie poptimism are the most represented subgenres. |
| `05_correlation_matrix.png` | Full Pearson correlation matrix heatmap | Strong linear coupling between `energy` and `loudness` ($+0.68$); strong inverse coupling between `energy` and `acousticness` ($-0.54$). |
| `06_features_by_genre.png` | Cross-genre boxplots for 6 key audio features | EDM and Rock display highest energy; Latin and Rap display highest danceability; Rock displays lowest danceability. |
| `07_top_artists_and_tracks.png` | Top 10 popular songs and top 10 artists | Martin Garrix, Queen, and The Chainsmokers have the highest representation; pop/rap tracks lead in popularity scores. |
| `08_genre_radar_profiles.png` | Spider/Radar plot of multi-dimensional genre profiles | Visually illustrates the distinct auditory "fingerprint" of each genre in a single circular coordinate space. |
| `09_temporal_trends.png` | Time-series trends of audio properties (1960–2020) | Acousticness sharply dropped from $\approx 0.55$ in 1960 to $< 0.18$ in 2020, while Energy and Loudness steadily escalated. |

---

## 4. Correlation Matrix Analysis

The Pearson correlation coefficient matrix measures pairwise linear associations between audio features:

$$\rho_{X, Y} = \frac{\text{cov}(X, Y)}{\sigma_X \sigma_Y}$$

### Analytical Takeaways:
1. **Energy vs. Loudness ($\rho = +0.68$):**
   - The strongest positive correlation in the dataset. Tracks that are perceived as high-energy consistently utilize higher compression and amplification.
2. **Energy vs. Acousticness ($\rho = -0.54$):**
   - The strongest negative correlation. Songs driven by acoustic instruments (pianos, acoustic guitars, orchestral arrangements) naturally exhibit lower energy and loudness than synthesized or amplified tracks.
3. **Danceability vs. Valence ($\rho = +0.33$):**
   - Modest positive relationship. Higher emotional positivity (valence) is frequently associated with higher rhythmic danceability.
4. **Speechiness Independence ($\rho \approx 0.05 - 0.12$):**
   - Speechiness exhibits near-zero correlation with musical key, tempo, and mode, functioning as an orthogonal discriminator that isolates rap, hip-hop, and spoken vocal delivery from sung melodies.

---

## 5. Unsupervised Genre Segmentation & Clustering

### 5.1 Determining Optimal Number of Clusters $K$
- **Elbow Method:** Evaluated Within-Cluster Sum of Squares (Inertia) for $K \in [2, 9]$. The rate of inertia reduction displays distinct inflection bends ("elbows") around $K = 5$ and $K = 6$.
- **Silhouette Analysis:** Silhouette scores across the sample range from $0.11$ to $0.18$, reflecting the continuous, gradient nature of acoustic features in modern commercial music where songs blend elements of multiple genres.
- Selecting **$K = 6$** enables direct empirical evaluation against the 6 human-labeled Spotify playlist genres.

### 5.2 Dimensionality Reduction: PCA & t-SNE
- **PCA (Principal Component Analysis):**
  - First two principal components capture $\approx 35\%$ of the total variance across all 11 standardized dimensions.
  - Plotted side-by-side: `12_pca_clusters_vs_genres.png` shows that unsupervised clusters divide the acoustic manifold along the Energy-Acousticness axis (PC1) and Danceability-Loudness axis (PC2).
- **t-SNE (t-Distributed Stochastic Neighbor Embedding):**
  - Performed on a perplexity of 35 with 1,000 iterations (`13_tsne_clusters.png`).
  - Successfully resolves compact sub-manifolds corresponding to high-cadence rap tracks, heavy electronic beats, and soft acoustic ballads.

### 5.3 Cluster Profiles & Acoustic Centroids
The 6 learned clusters correspond to distinct musical aesthetics:
- **Cluster 0:** *High Energy / Ambient & Instrumental* (Dominated by instrumental EDM, progressive house, synth builds).
- **Cluster 1:** *High Dance / Rhythmic / Rap Cadence* (Characterized by elevated speechiness, mid-tempo, heavy rhythmic beats; dominated by Hip-Hop, Trap, and Reggaeton).
- **Cluster 2:** *High Energy / Intense & Driving* (Loud, fast, driving percussion; encompasses Hard Rock, Electro House, Pop-EDM).
- **Cluster 3:** *High Dance / Upbeat Pop & Latin* (High valence, danceability $> 0.75$, positive cheerful mood; dominated by Latin Pop, Dance Pop).
- **Cluster 4:** *Chill / Low Energy / Acoustic Ballads* (High acousticness $> 0.50$, lower loudness, melancholic mood; Neo-Soul, Acoustic Pop, Classic Ballads).
- **Cluster 5:** *Melodic Groove / Balanced Pop* (Moderate energy, balanced acousticness, high commercial appeal across Urban Contemporary and R&B).

### 5.4 Cross-Tabulation: Clusters vs. Playlist Genres and Playlist Names
- Heatmap comparison (`14_cluster_genre_heatmap.png`) reveals that while human curators categorize songs into playlists based on artist brand and cultural context, audio clusters group tracks by auditory similarity.
- For example, an acoustic rock ballad clusters alongside an acoustic R&B song rather than an energetic hard rock track, demonstrating the power of auditory feature segmentation.

---

## 6. Music Recommendation System

### 6.1 Content-Based Filtering via Cosine Similarity
Given a query track feature vector $\vec{u}$ and candidate catalog vectors $\vec{v}_i$, the recommendation engine computes the Cosine Similarity:

$$\text{Similarity}(\vec{u}, \vec{v}_i) = \frac{\vec{u} \cdot \vec{v}_i}{\|\vec{u}\|_2 \|\vec{v}_i\|_2} \times 100\%$$

### 6.2 Key Features of the Engine:
1. **Case-Insensitive Substring & Artist Matching:** Quickly locates seed tracks in the catalog.
2. **Cluster Prioritization Mode:** Option to restrict candidate retrieval strictly within the same acoustic cluster for genre-pure playlists, or search across the entire catalog for serendipitous cross-genre recommendations.
3. **Custom Audio Profile Tuning:** Enables users to specify desired target values for danceability, energy, acousticness, and valence to discover songs matching a specific mood or activity (e.g. gym workout, studying, dance party).

### 6.3 Empirical Recommendation Results:

#### Test 1: "The Box" by Roddy Ricch (Seed: Rap, High Danceability 0.896, Energy 0.586)
| Rank | Recommended Track | Artist | Similarity (%) | Genre | Audio Cluster |
| :---: | :--- | :--- | :---: | :---: | :--- |
| 1 | Grow Up | Bolier | 97.34% | Latin | Cluster 3: High Dance / Upbeat |
| 2 | Tengo Tantas Ganas de Ti | Arcangel | 95.74% | Latin | Cluster 3: High Dance / Upbeat |
| 3 | Lady 2012 (Jordi Tek Remix) | Frank Cherryman | 95.50% | EDM | Cluster 3: High Dance / Upbeat |
| 4 | On & On | Alok | 94.15% | Pop | Cluster 3: High Dance / Upbeat |
| 5 | Like a Hurricane | Basixx | 93.60% | Latin | Cluster 3: High Dance / Upbeat |

#### Test 2: "Blinding Lights" by The Weeknd (Seed: Pop / Synthwave, Energy 0.796, Valence 0.345)
| Rank | Recommended Track | Artist | Similarity (%) | Genre | Audio Cluster |
| :---: | :--- | :--- | :---: | :---: | :--- |
| 1 | Can't Breathe | Fefe Dobson | 97.93% | Pop | Cluster 2: High Energy / Intense |
| 2 | Mind (feat. Kai) | Jack Ü | 97.77% | Rap | Cluster 2: High Energy / Intense |
| 3 | Part-Time Lover | Dabin | 97.63% | EDM | Cluster 2: High Energy / Intense |
| 4 | The Dirt (Est. 1981) | Mötley Crüe | 97.28% | Rock | Cluster 2: High Energy / Intense |
| 5 | The Mother We Share | CHVRCHES | 97.02% | Pop | Cluster 2: High Energy / Intense |

#### Test 3: "Bohemian Rhapsody" by Queen (Seed: Rock / Opera, Acoustic 0.288, Energy 0.404)
| Rank | Recommended Track | Artist | Similarity (%) | Genre | Audio Cluster |
| :---: | :--- | :--- | :---: | :---: | :--- |
| 1 | Bohemian Rhapsody (Remastered) | Queen | 100.00% | Rock | Cluster 4: Chill / Acoustic Ballad |
| 2 | Hello | Blackfield | 97.76% | Rock | Cluster 4: Chill / Acoustic Ballad |
| 3 | How Did It Come to This? | Arena | 95.13% | Rock | Cluster 4: Chill / Acoustic Ballad |
| 4 | Tell Your Friends | The Weeknd | 93.60% | R&B | Cluster 4: Chill / Acoustic Ballad |

---

## 7. Interactive Web Application (`app.py`)

A full-featured **Streamlit Web Application** is provided to enable real-time interactive exploration and demonstration:
- **🎧 Song Recommender Page:** Select any popular preset or type any track/artist in the catalog, adjust recommendation length ($N$), toggle cluster-constrained filtering, or manually tune auditory feature sliders to discover matching music.
- **📊 Exploratory Data Analysis Page:** Interactive tabs displaying all 9 EDA plots with detailed annotations.
- **🔮 Genre Clustering & PCA Page:** Inspect the Elbow and Silhouette curves, 2D PCA/t-SNE projections, and cluster centroid tables.
- **📁 Dataset Explorer Page:** Search and filter through the 28,352 unique tracks by genre, release year, and popularity threshold.

To run the web app:
```bash
streamlit run app.py
```

---

## 8. Summary of Project Deliverables

```
AI-major_project/
├── spotify dataset.csv                     # Raw Spotify dataset resource
├── Project 2 - Spotify Genre Grouping.docx # Original specification document
├── main.py                                 # End-to-end executable pipeline
├── app.py                                  # Interactive Streamlit Web Dashboard
├── spotify_genre_segmentation.ipynb        # Complete executed Jupyter Notebook
├── build_notebook.py                       # Notebook generation script
├── requirements.txt                        # Project dependencies
├── PROJECT_REPORT.md                       # Comprehensive major project documentation
├── README.md                               # Project execution instructions
├── src/
│   ├── __init__.py                         # Package initializer
│   ├── preprocessing.py                    # Data cleaning, deduplication, scaling
│   ├── eda.py                              # Visualizations, distributions, radar charts
│   ├── clustering.py                       # K-Means, Elbow, Silhouette, PCA, t-SNE
│   └── recommender.py                      # Cosine similarity music recommendation engine
├── models/
│   ├── kmeans_k6.joblib                    # Serialized K-Means clustering model
│   ├── pca_2d.joblib                       # Serialized 2D PCA transformation model
│   └── spotify_clustered_tracks.csv        # Preprocessed & cluster-annotated dataset
└── plots/
    ├── 01_audio_features_distribution.png
    ├── 02_audio_features_boxplots.png
    ├── 03_genre_distribution.png
    ├── 04_subgenre_distribution.png
    ├── 05_correlation_matrix.png
    ├── 06_features_by_genre.png
    ├── 07_top_artists_and_tracks.png
    ├── 08_genre_radar_profiles.png
    ├── 09_temporal_trends.png
    ├── 10_elbow_method.png
    ├── 11_silhouette_scores.png
    ├── 12_pca_clusters_vs_genres.png
    ├── 13_tsne_clusters.png
    ├── 14_cluster_genre_heatmap.png
    └── 15_playlist_names_clusters.png
```

---

## 9. Conclusion

This project successfully fulfills all objectives set forth in the `Project 2 - Spotify Genre Grouping` guidelines:
1. **Preprocessed and standardized** the raw Spotify dataset into a clean track-level feature space.
2. **Generated 15 high-resolution visualizations** elucidating feature distributions, correlations, and genre-level auditory variations.
3. **Formulated the correlation matrix**, verifying key acoustic dependencies such as the Energy-Loudness alignment and Energy-Acousticness trade-off.
4. **Segmented tracks using K-Means clustering ($K=6$)**, backed by Elbow and Silhouette validation, and visualized the multi-dimensional manifold via PCA and t-SNE.
5. **Engineered a content-based recommendation engine** and an interactive **Streamlit dashboard** capable of serving recommendations with $> 95\%$ acoustic similarity.
