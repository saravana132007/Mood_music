"""Data Preprocessing Module for Spotify Genre Segmentation.

This module handles:
- Dataset loading and inspection
- Missing values handling
- Duplicate detection and deduplication
- Feature engineering (duration_min, release_year)
- Feature normalization and scaling (StandardScaler & MinMaxScaler)
"""

import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler

# Numerical audio features characterizing track acoustic/auditory properties
AUDIO_FEATURES = [
    'danceability',
    'energy',
    'key',
    'loudness',
    'mode',
    'speechiness',
    'acousticness',
    'instrumentalness',
    'liveness',
    'valence',
    'tempo'
]

ALL_NUMERICAL_FEATURES = AUDIO_FEATURES + ['duration_ms', 'track_popularity']

def load_data(filepath='spotify dataset.csv'):
    """Load raw dataset from CSV with error checking."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Dataset not found at {filepath}")
    df = pd.read_csv(filepath)
    return df

def clean_data(df, drop_duplicates=True):
    """Clean data by handling missing values, extracting features, and deduplicating.
    
    Parameters:
    -----------
    df : pd.DataFrame
        Raw Spotify dataset.
    drop_duplicates : bool
        Whether to drop duplicate track_id entries for track-level modeling.
        
    Returns:
    --------
    cleaned_df : pd.DataFrame
        Cleaned dataframe with added engineered features.
    """
    df = df.copy()
    
    # 1. Handle missing values
    # Five rows have missing track_name, track_artist, track_album_name
    initial_len = len(df)
    df = df.dropna(subset=['track_name', 'track_artist'])
    dropped_na = initial_len - len(df)
    
    # 2. Feature Engineering
    # Extract 4-digit release year
    df['release_year'] = df['track_album_release_date'].astype(str).str.extract(r'^(\d{4})')[0].astype(float)
    # Median impute release_year if any missing
    if df['release_year'].isnull().sum() > 0:
        df['release_year'] = df['release_year'].fillna(df['release_year'].median())
    df['release_year'] = df['release_year'].astype(int)
    
    # Convert duration in ms to minutes
    df['duration_min'] = df['duration_ms'] / 60000.0
    
    # 3. Handle duplicates
    # Track ID duplicates represent songs placed in multiple playlists
    if drop_duplicates:
        # Group playlists to preserve playlist membership info
        playlist_agg = df.groupby('track_id').agg({
            'playlist_genre': lambda x: list(set(x)),
            'playlist_subgenre': lambda x: list(set(x)),
            'playlist_name': lambda x: list(set(x))
        }).reset_index().rename(columns={
            'playlist_genre': 'all_genres',
            'playlist_subgenre': 'all_subgenres',
            'playlist_name': 'all_playlists'
        })
        
        # Keep the first occurrence for metadata & audio features
        df = df.drop_duplicates(subset=['track_id']).copy()
        df = df.merge(playlist_agg, on='track_id', how='left')
    
    return df

def get_scaled_features(df, feature_cols=None, scaler_type='standard'):
    """Extract and scale numerical audio features for clustering and modeling.
    
    Parameters:
    -----------
    df : pd.DataFrame
        Cleaned dataframe.
    feature_cols : list
        List of column names to scale. Defaults to AUDIO_FEATURES.
    scaler_type : str
        'standard' for StandardScaler, 'minmax' for MinMaxScaler.
        
    Returns:
    --------
    X_scaled : np.ndarray
        Scaled feature matrix.
    scaler : Transformer
        Fitted scaler instance.
    feature_cols : list
        Features used for scaling.
    """
    if feature_cols is None:
        feature_cols = AUDIO_FEATURES
        
    X = df[feature_cols].values
    
    if scaler_type == 'standard':
        scaler = StandardScaler()
    elif scaler_type == 'minmax':
        scaler = MinMaxScaler()
    else:
        raise ValueError(f"Unknown scaler_type: {scaler_type}")
        
    X_scaled = scaler.fit_transform(X)
    return X_scaled, scaler, feature_cols
