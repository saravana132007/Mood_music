"""Automated Test Suite for SoundScape.

Tests verify:
1. No emoji characters exist in any .py file across the entire repository.
2. Recommender returns the exact requested count of tracks.
3. Cosine similarity percentages are within [0, 100].
4. Seed track is strictly excluded from returned recommendations.
5. Custom audio profile queries return coherent ranked tracks.
"""

import os
import re
import pytest
import pandas as pd
import numpy as np

from src.preprocessing import load_data, clean_data, get_scaled_features, AUDIO_FEATURES
from src.fast_recommender import FastSpotifyRecommender

# Emoji Unicode regex pattern
EMOJI_PATTERN = re.compile(
    r'[\U00010000-\U0010ffff\u2600-\u27bf\u2300-\u23ff\u2b50\u2b55\u200d\ufe0f]'
)

def test_no_emojis_in_python_code():
    """Scan all .py files in project directory and assert zero emoji characters exist."""
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    violations = []
    
    for root, dirs, files in os.walk(project_root):
        if any(skip in root for skip in ['.venv', '.git', '__pycache__', '.pytest_cache']):
            continue
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, project_root)
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    for line_no, line in enumerate(f, start=1):
                        found_emojis = EMOJI_PATTERN.findall(line)
                        if found_emojis:
                            violations.append(
                                f"{rel_path}:{line_no} found emoji(s): {found_emojis}"
                            )
                            
    assert len(violations) == 0, (
        f"Found {len(violations)} emoji violations in code:\n" + "\n".join(violations[:15])
    )

@pytest.fixture(scope="module")
def recommender_instance():
    """Provide a fast recommender instance on sample data for unit tests."""
    df = clean_data(load_data('spotify dataset.csv'))
    # Use top 1000 rows for rapid test execution
    sub_df = df.head(1000).copy().reset_index(drop=True)
    X_scaled, scaler, _ = get_scaled_features(sub_df, scaler_type='standard')
    sub_df['cluster'] = 0
    recommender = FastSpotifyRecommender(sub_df, X_scaled, AUDIO_FEATURES)
    return recommender, sub_df, scaler

def test_recommender_returns_requested_count(recommender_instance):
    """Verify recommender returns exact requested count."""
    recommender, sub_df, _ = recommender_instance
    seed_name = sub_df.iloc[0]['track_name']
    
    for k in [3, 5, 10]:
        seed, recs, _ = recommender.recommend_by_track(seed_name, top_n=k)
        assert len(recs) == k
        assert 'similarity_pct' in recs.columns

def test_similarity_within_valid_bounds(recommender_instance):
    """Verify similarity percentages are strictly within [0, 100]."""
    recommender, sub_df, _ = recommender_instance
    seed_name = sub_df.iloc[0]['track_name']
    
    seed, recs, _ = recommender.recommend_by_track(seed_name, top_n=5)
    for sim in recs['similarity_pct']:
        assert 0.0 <= sim <= 100.0

def test_seed_track_excluded_from_recommendations(recommender_instance):
    """Verify the seed track itself is excluded from recommendations."""
    recommender, sub_df, _ = recommender_instance
    seed_track = sub_df.iloc[0]
    seed_name = seed_track['track_name']
    seed_id = seed_track['track_id']
    
    seed, recs, _ = recommender.recommend_by_track(seed_name, top_n=10)
    assert seed_id not in recs['track_id'].values

def test_custom_profile_query_works(recommender_instance):
    """Verify querying by target audio profile returns valid recommendations."""
    recommender, _, scaler = recommender_instance
    target = {
        'danceability': 0.85,
        'energy': 0.90,
        'valence': 0.70,
        'acousticness': 0.10
    }
    recs = recommender.recommend_by_audio_profile(target, top_n=5, scaler=scaler)
    assert len(recs) == 5
    assert all(recs['similarity_pct'] >= 0.0)
