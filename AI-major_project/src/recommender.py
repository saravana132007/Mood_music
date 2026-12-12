"""Spotify Music Recommendation Engine based on Audio Clustering and Cosine Similarity.

This module provides:
- Fast vector similarity search using Cosine Similarity
- Cluster-constrained or global recommendation
- Song title search with case-insensitive matching
- Artist-profile based recommendations
- Custom audio feature target recommendations
"""

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from src.preprocessing import AUDIO_FEATURES

class SpotifyRecommender:
    """Content-based song recommendation engine leveraging audio feature embeddings and clusters."""
    
    def __init__(self, df, X_scaled, cluster_labels, feature_cols=None, profile_names=None):
        """
        Parameters:
        -----------
        df : pd.DataFrame
            Cleaned dataset with track metadata.
        X_scaled : np.ndarray
            Standardized feature matrix corresponding to df rows.
        cluster_labels : np.ndarray
            Assigned cluster ID for each row in df.
        feature_cols : list
            List of audio feature column names.
        profile_names : dict
            Mapping of cluster ID to human-readable description.
        """
        self.df = df.copy().reset_index(drop=True)
        self.X_scaled = X_scaled
        self.feature_cols = feature_cols if feature_cols is not None else AUDIO_FEATURES
        self.cluster_labels = cluster_labels
        self.df['cluster'] = cluster_labels
        self.profile_names = profile_names if profile_names is not None else {}
        if self.profile_names:
            self.df['cluster_name'] = self.df['cluster'].map(self.profile_names)
        else:
            self.df['cluster_name'] = self.df['cluster'].apply(lambda c: f"Cluster {c}")
            
    def find_track(self, query, artist=None):
        """Locate track in dataset using case-insensitive search."""
        query_lower = query.strip().lower()
        
        matches = self.df[self.df['track_name'].str.lower().str.contains(query_lower, na=False, regex=False)]
        
        if artist:
            artist_lower = artist.strip().lower()
            matches = matches[matches['track_artist'].str.lower().str.contains(artist_lower, na=False, regex=False)]
            
        if len(matches) == 0:
            return None
            
        # Return most popular version if duplicates or multiple matches
        return matches.sort_values('track_popularity', ascending=False).iloc[0]
        
    def recommend_by_track(self, track_name, artist=None, top_n=10, filter_cluster=False):
        """Generate top-N recommendations similar to a specified track.
        
        Parameters:
        -----------
        track_name : str
            Title of the song.
        artist : str, optional
            Artist name to disambiguate.
        top_n : int
            Number of recommended songs to return.
        filter_cluster : bool
            If True, only recommend songs belonging to the exact same audio cluster.
            
        Returns:
        --------
        seed_info : dict
            Metadata and audio features of the query song.
        recommendations : pd.DataFrame
            Ranked table of recommended tracks.
        """
        seed_track = self.find_track(track_name, artist=artist)
        if seed_track is None:
            raise ValueError(f"Track '{track_name}'" + (f" by '{artist}'" if artist else "") + " not found in dataset.")
            
        seed_idx = seed_track.name
        seed_vector = self.X_scaled[seed_idx].reshape(1, -1)
        seed_cluster = self.cluster_labels[seed_idx]
        
        if filter_cluster:
            candidate_indices = np.where(self.cluster_labels == seed_cluster)[0]
        else:
            candidate_indices = np.arange(len(self.df))
            
        # Filter out the seed track itself
        candidate_indices = candidate_indices[candidate_indices != seed_idx]
        
        candidate_vectors = self.X_scaled[candidate_indices]
        sim_scores = cosine_similarity(seed_vector, candidate_vectors).flatten()
        
        # Get top N indices
        top_arg_indices = np.argsort(sim_scores)[::-1][:top_n]
        best_candidate_indices = candidate_indices[top_arg_indices]
        best_scores = sim_scores[top_arg_indices]
        
        recs_df = self.df.iloc[best_candidate_indices].copy()
        recs_df['similarity_pct'] = np.round(best_scores * 100, 2)
        recs_df['rank'] = range(1, len(recs_df) + 1)
        
        # Display columns
        cols = ['rank', 'track_name', 'track_artist', 'similarity_pct', 'playlist_genre', 
                'playlist_subgenre', 'cluster_name', 'danceability', 'energy', 
                'valence', 'acousticness', 'tempo', 'track_popularity']
        display_cols = [c for c in cols if c in recs_df.columns]
        
        seed_info = {
            'track_name': seed_track['track_name'],
            'track_artist': seed_track['track_artist'],
            'playlist_genre': seed_track['playlist_genre'],
            'cluster': seed_cluster,
            'cluster_name': seed_track.get('cluster_name', f"Cluster {seed_cluster}"),
            'danceability': seed_track['danceability'],
            'energy': seed_track['energy'],
            'valence': seed_track['valence'],
            'tempo': seed_track['tempo'],
            'popularity': seed_track['track_popularity']
        }
        
        return seed_info, recs_df[display_cols].reset_index(drop=True)
        
    def recommend_by_audio_profile(self, target_features, top_n=10, scaler=None):
        """Recommend songs matching a custom target auditory profile.
        
        Parameters:
        -----------
        target_features : dict
            Mapping of audio feature name to desired value, e.g. {'danceability': 0.8, 'energy': 0.9}
        top_n : int
            Number of songs.
        scaler : StandardScaler
            Fitted scaler to normalize target vector.
        """
        # Default with dataset means
        defaults = self.df[self.feature_cols].mean().to_dict()
        defaults.update(target_features)
        
        target_arr = np.array([[defaults[f] for f in self.feature_cols]])
        if scaler:
            target_scaled = scaler.transform(target_arr)
        else:
            target_scaled = target_arr
            
        sim_scores = cosine_similarity(target_scaled, self.X_scaled).flatten()
        top_indices = np.argsort(sim_scores)[::-1][:top_n]
        
        recs_df = self.df.iloc[top_indices].copy()
        recs_df['similarity_pct'] = np.round(sim_scores[top_indices] * 100, 2)
        recs_df['rank'] = range(1, len(recs_df) + 1)
        
        cols = ['rank', 'track_name', 'track_artist', 'similarity_pct', 'playlist_genre', 
                'playlist_subgenre', 'cluster_name', 'danceability', 'energy', 
                'valence', 'acousticness', 'tempo', 'track_popularity']
        return recs_df[[c for c in cols if c in recs_df.columns]].reset_index(drop=True)
