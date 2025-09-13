from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd
import numpy as np

N = 1000
spotify_data = pd.read_csv('data/processed/cleaned_spotify_dataset.csv')

spotify_data = spotify_data.sort_values(by='popularity', ascending=False).head(N)

features = ['danceability', 'energy', 'loudness', 'tempo', 'explicit', 'track_genre']
song_features = spotify_data[features]


similarity_matrix = cosine_similarity(song_features)


similarity_df = pd.DataFrame(similarity_matrix, index=spotify_data['track_id'], columns=spotify_data['track_id'])
similarity_df = similarity_df.loc[:, ~similarity_df.columns.duplicated()]

print("Track IDs in dataset:")
print(spotify_data['track_id'].unique())

print("Similarity DataFrame:")
print(similarity_df.head())

def recommend_songs(song_id, num_recommendations=5):
    if song_id not in similarity_df.columns:
        print(f"Error: Song ID '{song_id}' not found in dataset.")
        return []
    
    print(f"Similarity scores for song ID '{song_id}':")
    print(similarity_df[song_id])

    if len(similarity_df[song_id]) < num_recommendations + 1:
        print(f"Not enough recommendations for song ID '{song_id}'.")
        return []
    
    similar_songs = similarity_df[song_id].sort_values(ascending=False)[1:num_recommendations+1]
    return similar_songs.index.tolist()


recommended_songs = recommend_songs(song_id='3nqQXoyQOWXiESFLlDF1hG', num_recommendations=5)
print(f"Recommended Songs: {recommended_songs}")

model_updates = similarity_matrix

np.save('model_updates_device_1.npy', model_updates)

print("Model Updates Saved!")
