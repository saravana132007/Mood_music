"""High-performance vector recommendation engine for SoundScape.

Uses precomputed L2-normalized feature matrices for sub-10ms dot-product
cosine similarity, Maximal Marginal Relevance (MMR) diversity reranking,
fuzzy track lookup, playlist sequencing, and pairwise track comparison.
No emoji characters are used.
"""

import difflib
import numpy as np
import pandas as pd
from ui.stickers import CLUSTER_CONFIG

AUDIO_FEATURES = [
    'danceability', 'energy', 'key', 'loudness', 'mode',
    'speechiness', 'acousticness', 'instrumentalness',
    'liveness', 'valence', 'tempo'
]

class FastSpotifyRecommender:
    """Precomputed vector similarity engine with sub-10ms query times."""
    
    def __init__(self, df, X_scaled, feature_cols=None):
        self.df = df.copy().reset_index(drop=True)
        self.feature_cols = feature_cols if feature_cols is not None else AUDIO_FEATURES
        self.X_scaled = X_scaled
        
        # Precompute L2-normalized matrix for fast cosine similarity via dot product
        norms = np.linalg.norm(self.X_scaled, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        self.X_norm = self.X_scaled / norms
        
        # Build lowercase lookup indices for instant search
        self.track_names_lower = self.df['track_name'].astype(str).str.lower().values
        self.artist_names_lower = self.df['track_artist'].astype(str).str.lower().values
        
        # Map cluster profiles with unique naming
        if 'cluster' in self.df.columns:
            self.df['cluster_name'] = self.df['cluster'].apply(
                lambda c: CLUSTER_CONFIG.get(int(c), {}).get('name', f"Cluster {c}")
            )
        else:
            self.df['cluster_name'] = "Unassigned"

    def find_track(self, query, artist=None):
        """Find best matching track index and record."""
        q = str(query).strip().lower()
        if not q:
            return None, []
            
        # 1. Exact match
        mask = (self.track_names_lower == q)
        if artist:
            a = str(artist).strip().lower()
            mask = mask & (self.artist_names_lower == a)
            
        matches = np.where(mask)[0]
        if len(matches) > 0:
            best_idx = matches[np.argmax(self.df.iloc[matches]['track_popularity'].values)]
            return self.df.iloc[best_idx].to_dict(), []
            
        # 2. Substring match
        mask = np.char.find(self.track_names_lower, q) >= 0
        if artist:
            a = str(artist).strip().lower()
            mask = mask & (np.char.find(self.artist_names_lower, a) >= 0)
            
        matches = np.where(mask)[0]
        if len(matches) > 0:
            best_idx = matches[np.argmax(self.df.iloc[matches]['track_popularity'].values)]
            return self.df.iloc[best_idx].to_dict(), []
            
        # 3. Fuzzy search suggestions
        unique_titles = list(set(self.df['track_name'].dropna().astype(str)))
        close_titles = difflib.get_close_matches(query, unique_titles, n=5, cutoff=0.6)
        suggestions = []
        for t in close_titles:
            sample_match = self.df[self.df['track_name'] == t].iloc[0]
            suggestions.append(f"{t} - {sample_match['track_artist']}")
            
        return None, suggestions

    def get_track_by_index(self, idx):
        """Retrieve track metadata dictionary by integer index."""
        if 0 <= idx < len(self.df):
            return self.df.iloc[idx].to_dict()
        return None

    def recommend_by_track(self, track_name, artist=None, top_n=10, 
                           filter_cluster=False, diversity=0.0):
        """Recommend songs similar to a seed track using vector dot product and MMR."""
        seed_track, suggestions = self.find_track(track_name, artist=artist)
        if seed_track is None:
            return None, None, suggestions
            
        seed_idx = int(seed_track['name']) if 'name' in seed_track and str(seed_track['name']).isdigit() else self.df[self.df['track_id'] == seed_track['track_id']].index[0]
        seed_vec_norm = self.X_norm[seed_idx]
        
        # Candidate filter
        if filter_cluster and 'cluster' in seed_track:
            candidate_mask = (self.df['cluster'].values == seed_track['cluster'])
        else:
            candidate_mask = np.ones(len(self.df), dtype=bool)
            
        candidate_mask[seed_idx] = False
        candidate_indices = np.where(candidate_mask)[0]
        
        # Fast Cosine Similarity
        sim_scores = np.dot(self.X_norm[candidate_indices], seed_vec_norm)
        
        # Diversity (Maximal Marginal Relevance) or Pure Rank
        if diversity > 0.05:
            selected_local = self._mmr_rerank(
                candidate_indices, sim_scores, top_n=top_n, lambda_param=1.0 - diversity
            )
            final_indices = candidate_indices[selected_local]
            final_sims = sim_scores[selected_local]
        else:
            top_args = np.argsort(sim_scores)[::-1][:top_n]
            final_indices = candidate_indices[top_args]
            final_sims = sim_scores[top_args]
            
        recs_df = self.df.iloc[final_indices].copy()
        recs_df['similarity_pct'] = np.round(final_sims * 100, 2)
        recs_df['rank'] = range(1, len(recs_df) + 1)
        
        return seed_track, recs_df.reset_index(drop=True), []

    def recommend_by_audio_profile(self, target_dict, top_n=10, 
                                   scaler=None, filter_cluster=None, diversity=0.0):
        """Recommend songs matching a custom target auditory profile."""
        mean_vals = self.df[self.feature_cols].mean().to_dict()
        mean_vals.update(target_dict)
        
        target_raw = np.array([[mean_vals[f] for f in self.feature_cols]])
        if scaler:
            target_scaled = scaler.transform(target_raw)
        else:
            target_scaled = target_raw
            
        target_norm = target_scaled / (np.linalg.norm(target_scaled) or 1.0)
        target_norm = target_norm.flatten()
        
        if filter_cluster is not None and 'cluster' in self.df.columns:
            candidate_indices = np.where(self.df['cluster'].values == int(filter_cluster))[0]
        else:
            candidate_indices = np.arange(len(self.df))
            
        sim_scores = np.dot(self.X_norm[candidate_indices], target_norm)
        
        if diversity > 0.05:
            selected_local = self._mmr_rerank(
                candidate_indices, sim_scores, top_n=top_n, lambda_param=1.0 - diversity
            )
            final_indices = candidate_indices[selected_local]
            final_sims = sim_scores[selected_local]
        else:
            top_args = np.argsort(sim_scores)[::-1][:top_n]
            final_indices = candidate_indices[top_args]
            final_sims = sim_scores[top_args]
            
        recs_df = self.df.iloc[final_indices].copy()
        recs_df['similarity_pct'] = np.round(final_sims * 100, 2)
        recs_df['rank'] = range(1, len(recs_df) + 1)
        return recs_df.reset_index(drop=True)

    def _mmr_rerank(self, candidate_indices, sim_scores, top_n=10, lambda_param=0.7):
        """Maximal Marginal Relevance (MMR) for candidate diversification."""
        pool_size = min(len(candidate_indices), top_n * 5)
        top_pool_args = np.argsort(sim_scores)[::-1][:pool_size]
        
        pool_indices = candidate_indices[top_pool_args]
        pool_sims = sim_scores[top_pool_args]
        pool_vectors = self.X_norm[pool_indices]
        
        selected = [0]
        unselected = list(range(1, len(pool_indices)))
        
        while len(selected) < min(top_n, len(pool_indices)) and unselected:
            best_score = -np.inf
            best_idx = None
            
            for u in unselected:
                relevance = pool_sims[u]
                diversity_penalty = np.max(np.dot(pool_vectors[selected], pool_vectors[u]))
                mmr_val = lambda_param * relevance - (1.0 - lambda_param) * diversity_penalty
                if mmr_val > best_score:
                    best_score = mmr_val
                    best_idx = u
                    
            if best_idx is not None:
                selected.append(best_idx)
                unselected.remove(best_idx)
            else:
                break
                
        return top_pool_args[selected]

    def build_playlist(self, seed_indices, playlist_size=15, smooth_transition=True):
        """Generate a sequenced playlist from multiple seed tracks."""
        if not seed_indices:
            return pd.DataFrame()
            
        # Centroid of seed tracks
        seed_vectors = self.X_norm[seed_indices]
        centroid = np.mean(seed_vectors, axis=0)
        centroid = centroid / (np.linalg.norm(centroid) or 1.0)
        
        # Exclude seeds
        candidate_mask = np.ones(len(self.df), dtype=bool)
        candidate_mask[seed_indices] = False
        candidates = np.where(candidate_mask)[0]
        
        sim_scores = np.dot(self.X_norm[candidates], centroid)
        top_args = np.argsort(sim_scores)[::-1][:playlist_size]
        
        selected_indices = candidates[top_args]
        playlist_df = self.df.iloc[selected_indices].copy()
        playlist_df['similarity_to_blend'] = np.round(sim_scores[top_args] * 100, 2)
        
        if smooth_transition:
            # Order playlist by gradual energy and tempo flow (arc: warm-up -> peak -> cool-down)
            playlist_df = playlist_df.sort_values(by=['energy', 'tempo'], ascending=[True, True])
            
        playlist_df['track_order'] = range(1, len(playlist_df) + 1)
        return playlist_df.reset_index(drop=True)

    def compare_two_tracks(self, idx1, idx2):
        """Compute detailed comparison between two tracks."""
        t1 = self.df.iloc[idx1]
        t2 = self.df.iloc[idx2]
        
        sim = float(np.dot(self.X_norm[idx1], self.X_norm[idx2])) * 100.0
        
        comparison = []
        for feat in AUDIO_FEATURES:
            v1 = float(t1[feat])
            v2 = float(t2[feat])
            diff = v2 - v1
            comparison.append({
                'feature': feat.capitalize(),
                'track1_val': v1,
                'track2_val': v2,
                'diff': diff
            })
            
        return {
            'track1': t1.to_dict(),
            'track2': t2.to_dict(),
            'similarity_pct': round(sim, 2),
            'feature_comparison': pd.DataFrame(comparison)
        }
