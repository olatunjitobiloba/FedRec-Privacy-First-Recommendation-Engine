import pandas as pd
import numpy as np
import os

def transform_amazon_reviews():
    """Transform Amazon reviews to federated learning format"""
    print("🛒 Transforming Amazon Reviews...")
    
    df = pd.read_csv('data/processed/cleaned_amazon_reviews_dataset.csv')
    print(f"📊 Original shape: {df.shape}")
    
    # Create synthetic user_id and item_id
    np.random.seed(42)
    
    # Each review is from a different user (realistic for Amazon)
    df['user_id'] = range(1, len(df) + 1)
    
    # Create item_id based on review content hash (similar reviews = same product)
    df['item_id'] = (df['Review'].str.len() % 1000) + 1  # Simple hash-like function
    
    # Convert sentiment to rating (0=negative=1-2 stars, 1=positive=4-5 stars)
    df['rating'] = df['Sentiment'].apply(lambda x: 
        np.random.choice([1, 2]) if x == 0 else np.random.choice([4, 5]))
    
    # Keep only required columns
    result = df[['user_id', 'item_id', 'rating']].copy()
    
    print(f"✅ Transformed shape: {result.shape}")
    print(f"📊 Rating distribution:\n{result['rating'].value_counts().sort_index()}")
    
    return result

def transform_google_playstore():
    """Transform Google Play Store to federated learning format"""
    print("📱 Transforming Google Play Store...")
    
    df = pd.read_csv('data/processed/cleaned_google_playstore_dataset.csv')
    print(f"📊 Original shape: {df.shape}")
    
    # Clean the data first
    df = df.dropna(subset=['Rating'])
    df = df[df['Rating'] != 'NaN']
    
    # Convert Rating to numeric
    df['rating'] = pd.to_numeric(df['Rating'], errors='coerce')
    df = df.dropna(subset=['rating'])
    
    # Clip ratings to 1-5 range and round
    df['rating'] = df['rating'].clip(1, 5).round().astype(int)
    
    # Create user_id (each app review from different user)
    df['user_id'] = range(1, len(df) + 1)
    
    # Create item_id based on app name
    app_to_id = {app: idx for idx, app in enumerate(df['App'].unique(), 1)}
    df['item_id'] = df['App'].map(app_to_id)
    
    # Keep only required columns
    result = df[['user_id', 'item_id', 'rating']].copy()
    
    print(f"✅ Transformed shape: {result.shape}")
    print(f"📊 Rating distribution:\n{result['rating'].value_counts().sort_index()}")
    
    return result

def transform_movielens():
    """Transform MovieLens to federated learning format"""
    print("🎬 Transforming MovieLens...")
    
    df = pd.read_csv('data/processed/cleaned_movielens.csv')
    print(f"📊 Original shape: {df.shape}")
    
    # Simply rename movie_id to item_id
    result = df[['user_id', 'movie_id', 'rating']].copy()
    result = result.rename(columns={'movie_id': 'item_id'})
    
    # Ensure rating is integer
    result['rating'] = result['rating'].round().astype(int)
    
    print(f"✅ Transformed shape: {result.shape}")
    print(f"📊 Rating distribution:\n{result['rating'].value_counts().sort_index()}")
    
    return result

def transform_spotify():
    """Transform Spotify to federated learning format"""
    print("🎵 Transforming Spotify...")
    
    df = pd.read_csv('data/processed/cleaned_spotify_dataset.csv')
    print(f"📊 Original shape: {df.shape}")
    
    # Create synthetic user_id
    np.random.seed(44)
    df['user_id'] = np.random.randint(1, 5000, len(df))  # 5000 users
    
    # Use track_id as item_id (create numeric mapping)
    track_to_id = {track: idx for idx, track in enumerate(df['track_id'].unique(), 1)}
    df['item_id'] = df['track_id'].map(track_to_id)
    
    # Convert popularity to rating (0-100 -> 1-5 stars)
    df['rating'] = ((df['popularity'] / 100) * 4 + 1).round().astype(int)
    df['rating'] = df['rating'].clip(1, 5)
    
    # Keep only required columns
    result = df[['user_id', 'item_id', 'rating']].copy()
    
    print(f"✅ Transformed shape: {result.shape}")
    print(f"📊 Rating distribution:\n{result['rating'].value_counts().sort_index()}")
    
    return result

def create_apple_ecosystem():
    """Transform all datasets and create Apple ecosystem simulation"""
    print("🍎 CREATING APPLE ECOSYSTEM DATASETS")
    print("=" * 50)
    
    # Transform each dataset
    amazon_data = transform_amazon_reviews()
    playstore_data = transform_google_playstore()
    movielens_data = transform_movielens()
    spotify_data = transform_spotify()
    
    # Save transformed datasets with new names
    print("\n💾 Saving transformed datasets...")
    
    amazon_data.to_csv('data/processed/apple_music_data.csv', index=False)
    print("✅ Saved: apple_music_data.csv (from Amazon reviews)")
    
    playstore_data.to_csv('data/processed/app_store_data.csv', index=False)
    print("✅ Saved: app_store_data.csv (from Google Play Store)")
    
    movielens_data.to_csv('data/processed/apple_tv_data.csv', index=False)
    print("✅ Saved: apple_tv_data.csv (from MovieLens)")
    
    spotify_data.to_csv('data/processed/apple_podcasts_data.csv', index=False)
    print("✅ Saved: apple_podcasts_data.csv (from Spotify)")
    
    # Create summary
    total_users = len(set(
        list(amazon_data['user_id']) + 
        list(playstore_data['user_id']) + 
        list(movielens_data['user_id']) + 
        list(spotify_data['user_id'])
    ))
    
    total_items = len(set(
        list(amazon_data['item_id']) + 
        list(playstore_data['item_id']) + 
        list(movielens_data['item_id']) + 
        list(spotify_data['item_id'])
    ))
    
    total_interactions = len(amazon_data) + len(playstore_data) + len(movielens_data) + len(spotify_data)
    
    print(f"\n🎯 APPLE ECOSYSTEM SUMMARY:")
    print(f"🎵 Apple Music: {len(amazon_data):,} interactions")
    print(f"📱 App Store: {len(playstore_data):,} interactions")
    print(f"📺 Apple TV+: {len(movielens_data):,} interactions")
    print(f"🎧 Apple Podcasts: {len(spotify_data):,} interactions")
    print(f"👥 Total Users: {total_users:,}")
    print(f"📦 Total Items: {total_items:,}")
    print(f"⭐ Total Interactions: {total_interactions:,}")
    
    return {
        'apple_music': amazon_data,
        'app_store': playstore_data,
        'apple_tv': movielens_data,
        'apple_podcasts': spotify_data,
        'summary': {
            'users': total_users,
            'items': total_items,
            'interactions': total_interactions
        }
    }

if __name__ == "__main__":
    ecosystem = create_apple_ecosystem()
    print("\n🚀 Apple Ecosystem ready for federated learning!")
