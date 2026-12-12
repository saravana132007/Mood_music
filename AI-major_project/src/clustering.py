"""Clustering and Dimensionality Reduction Module for Spotify Genre Segmentation.

This module implements:
- Optimal cluster selection via Elbow Method (WCSS/Inertia) & Silhouette Analysis
- K-Means Clustering on standardized audio features
- Principal Component Analysis (PCA) 2D projection & Explained Variance
- t-SNE non-linear manifold projection
- Comparative evaluation against playlist_genre and playlist_name
- Cluster centroid profiling & descriptive naming
- Model persistence with joblib
"""

import os
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.metrics import silhouette_score, adjusted_rand_score, normalized_mutual_info_score

from src.preprocessing import AUDIO_FEATURES

def find_optimal_clusters(X_scaled, k_range=range(2, 11), sample_size=5000, output_dir='plots', random_state=42):
    """Compute and plot Elbow Method (Inertia) and Silhouette Scores for a range of K.
    
    Returns:
    --------
    results : dict
        Dictionary containing inertias, silhouette scores, and best k recommendations.
    """
    os.makedirs(output_dir, exist_ok=True)
    inertias = []
    silhouette_scores = []
    k_values = list(k_range)
    
    # Subsample for fast silhouette computation if dataset is large
    np.random.seed(random_state)
    if len(X_scaled) > sample_size:
        idx = np.random.choice(len(X_scaled), sample_size, replace=False)
        X_sample = X_scaled[idx]
    else:
        X_sample = X_scaled
        
    for k in k_values:
        kmeans = KMeans(n_clusters=k, random_state=random_state, n_init=10)
        kmeans.fit(X_scaled)
        inertias.append(kmeans.inertia_)
        
        # Fit on sample for silhouette score
        kmeans_sample = KMeans(n_clusters=k, random_state=random_state, n_init=10)
        labels_sample = kmeans_sample.fit_predict(X_sample)
        sil = silhouette_score(X_sample, labels_sample)
        silhouette_scores.append(sil)
        print(f"K = {k}: Inertia = {kmeans.inertia_:.2f}, Silhouette = {sil:.4f}")
        
    # Plot 1: Elbow Method
    plt.figure(figsize=(9, 5))
    plt.plot(k_values, inertias, marker='o', color='#2980b9', linewidth=2.5, markersize=7)
    plt.title('Elbow Method: Within-Cluster Sum of Squares (Inertia) vs K', fontsize=13, fontweight='bold', pad=10)
    plt.xlabel('Number of Clusters (K)', fontsize=11)
    plt.ylabel('Inertia (WCSS)', fontsize=11)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.xticks(k_values)
    plt.tight_layout()
    elbow_path = os.path.join(output_dir, '10_elbow_method.png')
    plt.savefig(elbow_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    # Plot 2: Silhouette Scores
    plt.figure(figsize=(9, 5))
    plt.plot(k_values, silhouette_scores, marker='s', color='#27ae60', linewidth=2.5, markersize=7)
    plt.title('Silhouette Analysis: Score vs Number of Clusters (K)', fontsize=13, fontweight='bold', pad=10)
    plt.xlabel('Number of Clusters (K)', fontsize=11)
    plt.ylabel('Average Silhouette Score', fontsize=11)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.xticks(k_values)
    plt.tight_layout()
    sil_path = os.path.join(output_dir, '11_silhouette_scores.png')
    plt.savefig(sil_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    return {
        'k_values': k_values,
        'inertias': inertias,
        'silhouette_scores': silhouette_scores,
        'elbow_plot': elbow_path,
        'sil_plot': sil_path
    }

def train_kmeans(X_scaled, n_clusters=6, random_state=42, models_dir='models'):
    """Train optimal K-Means model and save artifacts."""
    os.makedirs(models_dir, exist_ok=True)
    kmeans = KMeans(n_clusters=n_clusters, init='k-means++', n_init=15, max_iter=300, random_state=random_state)
    labels = kmeans.fit_predict(X_scaled)
    
    # Save model
    model_path = os.path.join(models_dir, f'kmeans_k{n_clusters}.joblib')
    joblib.dump(kmeans, model_path)
    return kmeans, labels

def profile_clusters(df, labels, feature_cols=None):
    """Compute mean audio features for each cluster and assign descriptive acoustic profiles."""
    if feature_cols is None:
        feature_cols = AUDIO_FEATURES
        
    df = df.copy()
    df['cluster'] = labels
    cluster_means = df.groupby('cluster')[feature_cols].mean()
    
    # Generate human-readable profile names based on dominant traits
    profile_names = {}
    for cluster_id, row in cluster_means.iterrows():
        traits = []
        if row['danceability'] > 0.70:
            traits.append('High Dance')
        if row['energy'] > 0.75:
            traits.append('High Energy')
        elif row['energy'] < 0.50:
            traits.append('Chill / Low Energy')
        if row['acousticness'] > 0.40:
            traits.append('Acoustic')
        if row['speechiness'] > 0.15:
            traits.append('Rhythmic / Rap Cadence')
        if row['valence'] > 0.60:
            traits.append('Upbeat / Joyful')
        elif row['valence'] < 0.40:
            traits.append('Melancholic / Dark')
        if row['instrumentalness'] > 0.20:
            traits.append('Instrumental / Ambient')
            
        name = " / ".join(traits) if traits else "Balanced Pop / Groove"
        profile_names[cluster_id] = f"Cluster {cluster_id}: {name}"
        
    return cluster_means, profile_names

def plot_pca_clusters_vs_genres(df, X_scaled, labels, output_dir='plots', random_state=42):
    """Compute 2D PCA and plot K-Means Clusters side-by-side with ground-truth Playlist Genres."""
    os.makedirs(output_dir, exist_ok=True)
    pca = PCA(n_components=2, random_state=random_state)
    pca_coords = pca.fit_transform(X_scaled)
    var_exp = pca.explained_variance_ratio_ * 100
    
    plot_df = pd.DataFrame({
        'PC1': pca_coords[:, 0],
        'PC2': pca_coords[:, 1],
        'Cluster': [f'Cluster {l}' for l in labels],
        'Genre': df['playlist_genre'].values
    })
    
    # Subsample for clean plotting if very large
    if len(plot_df) > 10000:
        sample_df = plot_df.sample(n=10000, random_state=random_state)
    else:
        sample_df = plot_df
        
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 7))
    
    # Plot A: K-Means Clusters
    num_clusters = len(np.unique(labels))
    cluster_palette = sns.color_palette("tab10", num_clusters)
    sns.scatterplot(data=sample_df, x='PC1', y='PC2', hue='Cluster', 
                    palette=cluster_palette, alpha=0.5, s=20, ax=ax1)
    ax1.set_title(f'K-Means Clusters in 2D PCA Space (K={num_clusters})', fontsize=13, fontweight='bold')
    ax1.set_xlabel(f'Principal Component 1 ({var_exp[0]:.1f}% var)', fontsize=11)
    ax1.set_ylabel(f'Principal Component 2 ({var_exp[1]:.1f}% var)', fontsize=11)
    ax1.legend(loc='upper right', framealpha=0.9)
    
    # Plot B: Ground-Truth Playlist Genres
    genre_palette = sns.color_palette("Set2", df['playlist_genre'].nunique())
    sns.scatterplot(data=sample_df, x='PC1', y='PC2', hue='Genre', 
                    palette=genre_palette, alpha=0.5, s=20, ax=ax2)
    ax2.set_title('Ground-Truth Playlist Genres in 2D PCA Space', fontsize=13, fontweight='bold')
    ax2.set_xlabel(f'Principal Component 1 ({var_exp[0]:.1f}% var)', fontsize=11)
    ax2.set_ylabel(f'Principal Component 2 ({var_exp[1]:.1f}% var)', fontsize=11)
    ax2.legend(loc='upper right', framealpha=0.9)
    
    plt.suptitle('Comparison: Unsupervised Learned Clusters vs Human-Labeled Playlist Genres', 
                 fontsize=15, fontweight='bold', y=1.01)
    plt.tight_layout()
    out_path = os.path.join(output_dir, '12_pca_clusters_vs_genres.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    return out_path, pca

def plot_tsne_clusters(X_scaled, labels, output_dir='plots', sample_size=3000, random_state=42):
    """Plot non-linear t-SNE manifold 2D embedding of clusters."""
    os.makedirs(output_dir, exist_ok=True)
    np.random.seed(random_state)
    idx = np.random.choice(len(X_scaled), min(sample_size, len(X_scaled)), replace=False)
    
    tsne = TSNE(n_components=2, perplexity=35, max_iter=1000, random_state=random_state)
    tsne_coords = tsne.fit_transform(X_scaled[idx])
    
    tsne_df = pd.DataFrame({
        't-SNE 1': tsne_coords[:, 0],
        't-SNE 2': tsne_coords[:, 1],
        'Cluster': [f'Cluster {labels[i]}' for i in idx]
    })
    
    plt.figure(figsize=(10, 7))
    palette = sns.color_palette("tab10", len(np.unique(labels)))
    sns.scatterplot(data=tsne_df, x='t-SNE 1', y='t-SNE 2', hue='Cluster', 
                    palette=palette, alpha=0.6, s=25)
    plt.title('Non-Linear Manifold Embedding: t-SNE Audio Feature Clustering', 
              fontsize=13, fontweight='bold', pad=10)
    plt.legend(bbox_to_anchor=(1.02, 1), loc='upper left')
    plt.tight_layout()
    out_path = os.path.join(output_dir, '13_tsne_clusters.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    return out_path

def plot_cluster_genre_crosstab(df, labels, output_dir='plots'):
    """Generate heatmap cross-tabulating K-Means clusters against playlist genres."""
    os.makedirs(output_dir, exist_ok=True)
    crosstab = pd.crosstab(labels, df['playlist_genre'], normalize='index') * 100
    crosstab.index = [f'Cluster {i}' for i in crosstab.index]
    
    plt.figure(figsize=(11, 6))
    sns.heatmap(crosstab, annot=True, fmt='.1f', cmap='Blues', linewidths=0.8,
                cbar_kws={'label': 'Percentage of Cluster (%)'})
    plt.title('Cluster Composition: Distribution of Playlist Genres Within Each Cluster (%)', 
              fontsize=13, fontweight='bold', pad=12)
    plt.xlabel('Playlist Genre', fontsize=11, fontweight='bold')
    plt.ylabel('K-Means Cluster', fontsize=11, fontweight='bold')
    plt.tight_layout()
    out_path = os.path.join(output_dir, '14_cluster_genre_heatmap.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    return out_path

def plot_playlist_names_clusters(df, labels, top_n=12, output_dir='plots'):
    """Analyze and plot cluster distributions across top playlist names."""
    os.makedirs(output_dir, exist_ok=True)
    df_eval = df.copy()
    df_eval['cluster'] = labels
    
    top_playlists = df_eval['playlist_name'].value_counts().head(top_n).index
    filtered_df = df_eval[df_eval['playlist_name'].isin(top_playlists)]
    
    playlist_cluster = pd.crosstab(filtered_df['playlist_name'], filtered_df['cluster'], normalize='index') * 100
    playlist_cluster.columns = [f'Cluster {c}' for c in playlist_cluster.columns]
    
    plt.figure(figsize=(13, 7))
    sns.heatmap(playlist_cluster, annot=True, fmt='.1f', cmap='YlGnBu', linewidths=0.6,
                cbar_kws={'label': 'Proportion of Playlist Tracks (%)'})
    plt.title(f'Cluster Breakdown Across Top {top_n} Playlists by Song Count (%)', 
              fontsize=13, fontweight='bold', pad=12)
    plt.xlabel('K-Means Cluster', fontsize=11, fontweight='bold')
    plt.ylabel('Playlist Name', fontsize=11, fontweight='bold')
    plt.tight_layout()
    out_path = os.path.join(output_dir, '15_playlist_names_clusters.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    return out_path

def run_clustering_pipeline(df, X_scaled, n_clusters=6, output_dir='plots', models_dir='models'):
    """End-to-end execution of clustering, validation, profiling, and plotting."""
    print("--- Running Clustering Pipeline ---")
    
    # 1. Elbow & Silhouette Analysis
    print("Computing Elbow & Silhouette metrics...")
    eval_results = find_optimal_clusters(X_scaled, k_range=range(2, 10), output_dir=output_dir)
    
    # 2. Train K-Means
    print(f"Training K-Means with K={n_clusters}...")
    kmeans_model, labels = train_kmeans(X_scaled, n_clusters=n_clusters, models_dir=models_dir)
    
    # 3. Profile Clusters
    cluster_means, profile_names = profile_clusters(df, labels)
    print("\nCluster Auditory Profiles:")
    for cid, name in profile_names.items():
        print(f"  {name}")
        
    # 4. Visualizations
    pca_plot, pca_model = plot_pca_clusters_vs_genres(df, X_scaled, labels, output_dir=output_dir)
    tsne_plot = plot_tsne_clusters(X_scaled, labels, output_dir=output_dir)
    crosstab_plot = plot_cluster_genre_crosstab(df, labels, output_dir=output_dir)
    playlist_plot = plot_playlist_names_clusters(df, labels, output_dir=output_dir)
    
    # Save PCA model
    joblib.dump(pca_model, os.path.join(models_dir, 'pca_2d.joblib'))
    
    # Metrics vs Genre
    ari = adjusted_rand_score(df['playlist_genre'], labels)
    nmi = normalized_mutual_info_score(df['playlist_genre'], labels)
    print(f"\nCluster vs Human Genre Alignment:")
    print(f"  Adjusted Rand Index (ARI): {ari:.4f}")
    print(f"  Normalized Mutual Information (NMI): {nmi:.4f}")
    
    return {
        'model': kmeans_model,
        'labels': labels,
        'cluster_means': cluster_means,
        'profile_names': profile_names,
        'ari': ari,
        'nmi': nmi,
        'pca_plot': pca_plot,
        'tsne_plot': tsne_plot,
        'crosstab_plot': crosstab_plot,
        'playlist_plot': playlist_plot
    }
