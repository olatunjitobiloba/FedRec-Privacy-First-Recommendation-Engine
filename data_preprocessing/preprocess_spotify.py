import pandas as pd

spotify_data = pd.read_csv('data/raw/spotify_dataset.csv')
print(spotify_data.head())

print("Basic Information")
print(spotify_data.info())

print("\nFirst 5 Rows:")
print(spotify_data.head())

print("\nCheck for Null Values:")
print(spotify_data.isnull().sum())

print("\nCheck for Duplicates:")
print(f"Number of duplicate rows: {spotify_data.duplicated().sum()}")

print("\nSummary Statistics:")
print(spotify_data.describe())


spotify_data = spotify_data.dropna()

spotify_data = spotify_data.drop_duplicates()

from sklearn.preprocessing import MinMaxScaler

numerical_cols = ['popularity', 'duration_ms', 'danceability', 'energy', 'loudness', 'tempo']

scaler = MinMaxScaler()
spotify_data[numerical_cols] = scaler.fit_transform(spotify_data[numerical_cols])

spotify_data['explicit'] = spotify_data['explicit'].astype(int)

print(spotify_data['track_genre'])