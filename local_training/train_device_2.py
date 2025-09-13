from sklearn.preprocessing import MinMaxScaler
import pandas as pd

google_playstore_dataset = pd.read_csv('data/processed/cleaned_google_playstore_dataset.csv')

features = ['Rating', 'Reviews', 'Installs', 'Sentiment_Polarity', 'Sentiment_Subjectivity'] + \
           [col for col in google_playstore_dataset.columns if 'Category_' in col or 'Content Rating_' in col]

scaler = MinMaxScaler()
google_playstore_dataset[features] = scaler.fit_transform(google_playstore_dataset[features])

print("Normalized Features:")
print(google_playstore_dataset[features].head())

from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

similarity_matrix = cosine_similarity(google_playstore_dataset[features])

def recommend_apps(app_name, data, similarity_matrix, top_n=5):
    app_index = data[data['App'] == app_name].index[0]

    similarity_scores = list(enumerate(similarity_matrix[app_index]))

    sorted_apps = sorted(similarity_scores, key=lambda x: x[1], reverse=True)

    recommend_indices = [i[0] for i in sorted_apps[1:top_n+1]]
    recommended_apps = data.iloc[recommend_indices]['App'].values

    return recommended_apps

recommended = recommend_apps("Photo Editor & Candy Camera & Grid & ScrapBook", google_playstore_dataset, similarity_matrix)
print("Recommended Apps:")
print(recommended)

apps_to_test = ["Photo Editor & Candy Camera & Grid & ScrapBook", "Sketch - Draw & Paint"]
for app in apps_to_test:
    recommended = recommend_apps(app, google_playstore_dataset, similarity_matrix)
    print(f"Recommendations for 'app': {recommended}")

model_updates = similarity_matrix

np.save('model_updates_device_2.npy', model_updates)

print("Model Updates Saved!")