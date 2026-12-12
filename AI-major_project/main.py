"""Main Execution Pipeline for Spotify Genre Segmentation & Recommendation System.

This script executes the entire machine learning pipeline end-to-end:
1. Data Preprocessing & Feature Engineering
2. Exploratory Data Analysis & All Visualizations (Plots 01-09)
3. Unsupervised Clustering & Validation (Plots 10-15)
4. Audio Profiling of Learned Clusters
5. Song Recommendation Engine Demonstration
"""

import os
import sys
import pandas as pd
import numpy as np

# Ensure utf-8 output encoding on Windows consoles
if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')

from src.preprocessing import load_data, clean_data, get_scaled_features, AUDIO_FEATURES
from src.eda import run_all_eda
from src.clustering import run_clustering_pipeline
from src.recommender import SpotifyRecommender

def main():
    print("=" * 80)
    print("      SPOTIFY SONGS GENRE SEGMENTATION & RECOMMENDATION SYSTEM      ")
    print("=" * 80)
    
    # Paths
    dataset_path = 'spotify dataset.csv'
    plots_dir = 'plots'
    models_dir = 'models'
    
    # ---------------------------------------------------------
    # Step 1: Data Preprocessing & Cleaning
    # ---------------------------------------------------------
    print("\n[Step 1/5] Loading and Preprocessing Dataset...")
    raw_df = load_data(dataset_path)
    print(f"  Raw Dataset Dimensions: {raw_df.shape[0]:,} rows, {raw_df.shape[1]} columns")
    
    # Clean and deduplicate for track-level clustering
    clean_df = clean_data(raw_df, drop_duplicates=True)
    print(f"  Cleaned Unique Tracks:  {clean_df.shape[0]:,} tracks")
    print(f"  Extracted Release Years: {clean_df['release_year'].min()} to {clean_df['release_year'].max()}")
    
    # Scale features
    X_scaled, scaler, feature_cols = get_scaled_features(clean_df, scaler_type='standard')
    print(f"  Audio Features Standardized ({len(feature_cols)} features): {', '.join(feature_cols)}")
    
    # ---------------------------------------------------------
    # Step 2: Exploratory Data Analysis & Visualization
    # ---------------------------------------------------------
    print("\n[Step 2/5] Running Exploratory Data Analysis & Generating Plots...")
    eda_plots = run_all_eda(clean_df, output_dir=plots_dir)
    print(f"  All EDA plots successfully generated in '{plots_dir}/'")
    
    # ---------------------------------------------------------
    # Step 3: Clustering Pipeline (Elbow, Silhouette, K-Means, PCA, t-SNE)
    # ---------------------------------------------------------
    print("\n[Step 3/5] Performing Unsupervised Genre Segmentation & Clustering...")
    # Using K=6 to evaluate correspondence with the 6 Spotify playlist genres
    clustering_results = run_clustering_pipeline(clean_df, X_scaled, n_clusters=6, 
                                                 output_dir=plots_dir, models_dir=models_dir)
    
    labels = clustering_results['labels']
    profile_names = clustering_results['profile_names']
    clean_df['cluster'] = labels
    clean_df['cluster_profile'] = clean_df['cluster'].map(profile_names)
    
    # Save clustered dataset
    output_dataset_path = os.path.join(models_dir, 'spotify_clustered_tracks.csv')
    clean_df.to_csv(output_dataset_path, index=False)
    print(f"  Clustered dataset saved to '{output_dataset_path}'")
    
    # ---------------------------------------------------------
    # Step 4: Build Recommendation System
    # ---------------------------------------------------------
    print("\n[Step 4/5] Building Spotify Content-Based Recommendation Engine...")
    recommender = SpotifyRecommender(clean_df, X_scaled, labels, 
                                     feature_cols=feature_cols, 
                                     profile_names=profile_names)
    print("  Recommendation Engine initialized with Cosine Similarity & Cluster Indexing.")
    
    # ---------------------------------------------------------
    # Step 5: Test & Demonstrate Recommendations
    # ---------------------------------------------------------
    print("\n[Step 5/5] Demonstrating Song Recommendations on Diverse Test Queries...")
    
    test_queries = [
        ("The Box", "Roddy Ricch"),
        ("Blinding Lights", "The Weeknd"),
        ("Bad Guy", "Billie Eilish"),
        ("Bohemian Rhapsody", "Queen"),
        ("Lean On", "Major Lazer")
    ]
    
    for title, artist in test_queries:
        print("\n" + "-" * 75)
        print(f"Query: '{title}' by {artist}")
        print("-" * 75)
        try:
            seed_info, recs = recommender.recommend_by_track(title, artist=artist, top_n=5)
            print(f"Seed Track Identified:")
            print(f"  Title: {seed_info['track_name']} | Artist: {seed_info['track_artist']}")
            print(f"  Playlist Genre: {seed_info['playlist_genre']} | Audio Cluster: {seed_info['cluster_name']}")
            print(f"  Danceability: {seed_info['danceability']} | Energy: {seed_info['energy']} | Valence: {seed_info['valence']}")
            print("\nTop 5 Recommended Songs:")
            print(recs[['rank', 'track_name', 'track_artist', 'similarity_pct', 'playlist_genre', 'cluster_name']].to_string(index=False))
        except Exception as e:
            print(f"  Could not retrieve recommendations for '{title}': {e}")
            
    print("\n" + "=" * 80)
    print("           SPOTIFY GENRE SEGMENTATION PIPELINE COMPLETED!           ")
    print(f"  Total Visualizations Generated: 15 plots in './{plots_dir}/'")
    print(f"  Models & Artifacts Saved in:    './{models_dir}/'")
    print("=" * 80)

if __name__ == '__main__':
    main()
