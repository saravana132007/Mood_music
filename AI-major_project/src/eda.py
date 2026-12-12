"""Exploratory Data Analysis (EDA) and Visualization Module for Spotify Dataset.

Generates high-resolution visualizations satisfying all requirements in the project specification:
- Audio feature distributions & boxplots
- Genre & Subgenre breakdowns
- Full correlation matrix with heatmap
- Cross-genre feature comparisons
- Top tracks & artists
- Multi-dimensional Radar chart of genre auditory signatures
- Release year temporal trends
"""

import os
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd

# Set global aesthetics
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#cccccc'
plt.rcParams['axes.linewidth'] = 0.8

from src.preprocessing import AUDIO_FEATURES, ALL_NUMERICAL_FEATURES

def plot_feature_distributions(df, output_dir='plots'):
    """Plot histograms and KDE curves for all audio features."""
    os.makedirs(output_dir, exist_ok=True)
    fig, axes = plt.subplots(3, 4, figsize=(18, 12))
    axes = axes.flatten()
    
    features_to_plot = AUDIO_FEATURES + ['duration_min']
    colors = sns.color_palette("viridis", len(features_to_plot))
    
    for i, col in enumerate(features_to_plot):
        ax = axes[i]
        sns.histplot(df[col], kde=True, ax=ax, color=colors[i], bins=35, stat='density', alpha=0.6)
        mean_val = df[col].mean()
        median_val = df[col].median()
        ax.axvline(mean_val, color='red', linestyle='--', linewidth=1.5, label=f'Mean: {mean_val:.2f}')
        ax.axvline(median_val, color='blue', linestyle=':', linewidth=1.5, label=f'Median: {median_val:.2f}')
        ax.set_title(f'Distribution of {col.capitalize()}', fontsize=12, fontweight='bold', pad=8)
        ax.set_xlabel(col, fontsize=10)
        ax.set_ylabel('Density', fontsize=10)
        ax.legend(fontsize=9, loc='upper right')
        
    # Remove unused 12th subplot if any
    for j in range(len(features_to_plot), len(axes)):
        fig.delaxes(axes[j])
        
    plt.suptitle('Spotify Audio Features: Probability Distributions & Central Tendencies', 
                 fontsize=16, fontweight='bold', y=0.98)
    plt.tight_layout()
    out_path = os.path.join(output_dir, '01_audio_features_distribution.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    return out_path

def plot_feature_boxplots(df, output_dir='plots'):
    """Plot normalized boxplots to highlight range, dispersion, and outliers."""
    os.makedirs(output_dir, exist_ok=True)
    # Features naturally bounded between 0 and 1
    unit_features = ['danceability', 'energy', 'speechiness', 'acousticness', 
                     'instrumentalness', 'liveness', 'valence']
    
    plt.figure(figsize=(14, 7))
    palette = sns.color_palette("Spectral", len(unit_features))
    sns.boxplot(data=df[unit_features], palette=palette, width=0.5, fliersize=2)
    plt.title('Outlier and Spread Analysis for Normalized Audio Features [0, 1]', 
              fontsize=14, fontweight='bold', pad=12)
    plt.xlabel('Audio Features', fontsize=11, fontweight='bold')
    plt.ylabel('Feature Value', fontsize=11, fontweight='bold')
    plt.xticks(rotation=20, ha='right', fontsize=10)
    plt.tight_layout()
    out_path = os.path.join(output_dir, '02_audio_features_boxplots.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    return out_path

def plot_genre_distributions(df, output_dir='plots'):
    """Plot genre count bar chart and percentage breakdown."""
    os.makedirs(output_dir, exist_ok=True)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # Genre Counts
    genre_counts = df['playlist_genre'].value_counts()
    colors = sns.color_palette("Set2", len(genre_counts))
    sns.barplot(x=genre_counts.index, y=genre_counts.values, ax=ax1, hue=genre_counts.index, palette=colors, legend=False)
    ax1.set_title('Track Count per Playlist Genre', fontsize=13, fontweight='bold')
    ax1.set_xlabel('Genre', fontsize=11)
    ax1.set_ylabel('Number of Tracks', fontsize=11)
    for p in ax1.patches:
        ax1.annotate(f"{int(p.get_height()):,}", 
                     (p.get_x() + p.get_width() / 2., p.get_height()),
                     ha='center', va='bottom', fontsize=10, xytext=(0, 4), 
                     textcoords='offset points')
        
    # Genre Donut Chart
    ax2.pie(genre_counts.values, labels=genre_counts.index, autopct='%1.1f%%', 
            startangle=140, colors=colors, pctdistance=0.8,
            wedgeprops=dict(width=0.4, edgecolor='white', linewidth=2))
    ax2.set_title('Proportional Genre Composition', fontsize=13, fontweight='bold')
    
    plt.suptitle('Spotify Dataset: Playlist Genre Segmentation Overview', 
                 fontsize=15, fontweight='bold', y=1.02)
    plt.tight_layout()
    out_path = os.path.join(output_dir, '03_genre_distribution.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    return out_path

def plot_subgenre_distributions(df, output_dir='plots'):
    """Plot frequency of songs across all 24 subgenres."""
    os.makedirs(output_dir, exist_ok=True)
    subgenre_counts = df.groupby(['playlist_genre', 'playlist_subgenre']).size().reset_index(name='count')
    subgenre_counts = subgenre_counts.sort_values('count', ascending=True)
    
    plt.figure(figsize=(12, 10))
    palette = sns.color_palette("tab10", df['playlist_genre'].nunique())
    genre_palette = dict(zip(df['playlist_genre'].unique(), palette))
    
    sns.barplot(data=subgenre_counts, y='playlist_subgenre', x='count', 
                hue='playlist_genre', palette=genre_palette, dodge=False)
    plt.title('Song Representation Across 24 Playlist Subgenres', fontsize=14, fontweight='bold', pad=12)
    plt.xlabel('Number of Songs', fontsize=11)
    plt.ylabel('Playlist Subgenre', fontsize=11)
    plt.legend(title='Parent Genre', bbox_to_anchor=(1.02, 1), loc='upper left')
    plt.tight_layout()
    out_path = os.path.join(output_dir, '04_subgenre_distribution.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    return out_path

def plot_correlation_matrix(df, output_dir='plots'):
    """Generate Pearson correlation heatmap for all numeric audio & track features."""
    os.makedirs(output_dir, exist_ok=True)
    corr_features = ALL_NUMERICAL_FEATURES
    corr_matrix = df[corr_features].corr(method='pearson')
    
    plt.figure(figsize=(13, 10))
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
    
    cmap = sns.diverging_palette(230, 20, as_cmap=True)
    sns.heatmap(corr_matrix, mask=mask, cmap=cmap, vmax=0.8, vmin=-0.8, center=0,
                annot=True, fmt='.2f', square=True, linewidths=.7, 
                cbar_kws={"shrink": .8, "label": "Pearson Correlation Coefficient"})
    
    plt.title('Feature Correlation Matrix: Spotify Auditory and Track Properties', 
              fontsize=14, fontweight='bold', pad=14)
    plt.xticks(rotation=45, ha='right', fontsize=10)
    plt.yticks(rotation=0, fontsize=10)
    plt.tight_layout()
    out_path = os.path.join(output_dir, '05_correlation_matrix.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    return out_path

def plot_features_by_genre(df, output_dir='plots'):
    """Compare key audio attributes across the 6 major genres using boxplots."""
    os.makedirs(output_dir, exist_ok=True)
    key_features = ['danceability', 'energy', 'acousticness', 'valence', 'loudness', 'tempo']
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    axes = axes.flatten()
    
    palette = sns.color_palette("muted", df['playlist_genre'].nunique())
    
    for i, feat in enumerate(key_features):
        ax = axes[i]
        sns.boxplot(x='playlist_genre', y=feat, data=df, ax=ax, hue='playlist_genre', palette=palette, legend=False,
                    showmeans=True, meanprops={"marker":"o", "markerfacecolor":"white", "markeredgecolor":"black"})
        ax.set_title(f'{feat.capitalize()} across Genres', fontsize=12, fontweight='bold', pad=8)
        ax.set_xlabel('Genre', fontsize=10)
        ax.set_ylabel(feat, fontsize=10)
        
    plt.suptitle('Auditory Property Variation Across Spotify Genres (White Circle = Mean)', 
                 fontsize=15, fontweight='bold', y=0.98)
    plt.tight_layout()
    out_path = os.path.join(output_dir, '06_features_by_genre.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    return out_path

def plot_top_artists_and_tracks(df, output_dir='plots'):
    """Plot top 10 most popular songs and top 10 artists by track count."""
    os.makedirs(output_dir, exist_ok=True)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 7))
    
    # Top 10 tracks by popularity
    top_tracks = df.sort_values('track_popularity', ascending=False).drop_duplicates('track_name').head(10)
    top_tracks['label'] = top_tracks['track_name'] + ' - ' + top_tracks['track_artist']
    
    sns.barplot(data=top_tracks, y='label', x='track_popularity', ax=ax1, hue='label', palette='rocket', legend=False)
    ax1.set_title('Top 10 Most Popular Tracks in Dataset', fontsize=13, fontweight='bold')
    ax1.set_xlabel('Popularity Score (0-100)', fontsize=11)
    ax1.set_ylabel('')
    for p in ax1.patches:
        ax1.annotate(f"{int(p.get_width())}", 
                     (p.get_width(), p.get_y() + p.get_height() / 2.),
                     ha='left', va='center', fontsize=10, xytext=(5, 0), 
                     textcoords='offset points')
        
    # Top 10 artists by song volume
    top_artists = df['track_artist'].value_counts().head(10).reset_index()
    top_artists.columns = ['Artist', 'Count']
    
    sns.barplot(data=top_artists, y='Artist', x='Count', ax=ax2, hue='Artist', palette='mako', legend=False)
    ax2.set_title('Top 10 Most Represented Artists in Dataset', fontsize=13, fontweight='bold')
    ax2.set_xlabel('Track Count', fontsize=11)
    ax2.set_ylabel('')
    for p in ax2.patches:
        ax2.annotate(f"{int(p.get_width())}", 
                     (p.get_width(), p.get_y() + p.get_height() / 2.),
                     ha='left', va='center', fontsize=10, xytext=(5, 0), 
                     textcoords='offset points')
        
    plt.suptitle('Catalog Highlights: Top Tracks & Most Prolific Artists', 
                 fontsize=15, fontweight='bold', y=1.02)
    plt.tight_layout()
    out_path = os.path.join(output_dir, '07_top_artists_and_tracks.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    return out_path

def plot_genre_radar_profiles(df, output_dir='plots'):
    """Generate Radar (Spider) chart comparing the average acoustic profiles of the 6 genres."""
    os.makedirs(output_dir, exist_ok=True)
    radar_features = ['danceability', 'energy', 'speechiness', 'acousticness', 'liveness', 'valence']
    genre_means = df.groupby('playlist_genre')[radar_features].mean()
    
    # Angles for radar plot
    categories = [f.capitalize() for f in radar_features]
    N = len(categories)
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1] # Close the polygon
    
    fig, ax = plt.subplots(figsize=(9, 9), subplot_kw=dict(polar=True))
    plt.xticks(angles[:-1], categories, color='grey', size=11, fontweight='bold')
    ax.set_rlabel_position(0)
    plt.yticks([0.2, 0.4, 0.6, 0.8], ["0.2", "0.4", "0.6", "0.8"], color="grey", size=8)
    plt.ylim(0, 0.95)
    
    colors = sns.color_palette("tab10", len(genre_means))
    for i, (genre, row) in enumerate(genre_means.iterrows()):
        values = row.values.flatten().tolist()
        values += values[:1]
        ax.plot(angles, values, linewidth=2, linestyle='solid', label=genre.upper(), color=colors[i])
        ax.fill(angles, values, color=colors[i], alpha=0.12)
        
    plt.title('Auditory Fingerprint: Multi-Dimensional Radar Profiles by Genre', 
              size=14, fontweight='bold', y=1.1)
    plt.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), title='Playlist Genre')
    plt.tight_layout()
    out_path = os.path.join(output_dir, '08_genre_radar_profiles.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    return out_path

def plot_temporal_trends(df, output_dir='plots'):
    """Plot trends of audio attributes over release years (1960 - 2020)."""
    os.makedirs(output_dir, exist_ok=True)
    # Filter years with sufficient song count
    filtered_df = df[(df['release_year'] >= 1960) & (df['release_year'] <= 2020)]
    yearly = filtered_df.groupby('release_year')[['danceability', 'energy', 'acousticness', 'valence']].mean().reset_index()
    
    plt.figure(figsize=(14, 6))
    plt.plot(yearly['release_year'], yearly['energy'], label='Energy', color='#e74c3c', linewidth=2.5)
    plt.plot(yearly['release_year'], yearly['danceability'], label='Danceability', color='#2ecc71', linewidth=2.5)
    plt.plot(yearly['release_year'], yearly['acousticness'], label='Acousticness', color='#3498db', linewidth=2.5)
    plt.plot(yearly['release_year'], yearly['valence'], label='Valence (Positivity)', color='#f39c12', linewidth=2.5)
    
    plt.title('Evolution of Musical Characteristics (1960 - 2020)', fontsize=14, fontweight='bold', pad=12)
    plt.xlabel('Release Year', fontsize=11)
    plt.ylabel('Average Feature Value [0, 1]', fontsize=11)
    plt.legend(fontsize=10, loc='best')
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    out_path = os.path.join(output_dir, '09_temporal_trends.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    return out_path

def run_all_eda(df, output_dir='plots'):
    """Execute all EDA visualizations and return paths."""
    print("--- Running Exploratory Data Analysis & Visualizations ---")
    paths = {
        'distributions': plot_feature_distributions(df, output_dir),
        'boxplots': plot_feature_boxplots(df, output_dir),
        'genres': plot_genre_distributions(df, output_dir),
        'subgenres': plot_subgenre_distributions(df, output_dir),
        'correlation': plot_correlation_matrix(df, output_dir),
        'features_by_genre': plot_features_by_genre(df, output_dir),
        'top_artists_tracks': plot_top_artists_and_tracks(df, output_dir),
        'radar_profiles': plot_genre_radar_profiles(df, output_dir),
        'temporal_trends': plot_temporal_trends(df, output_dir)
    }
    for name, path in paths.items():
        print(f"Generated: {path}")
    return paths
