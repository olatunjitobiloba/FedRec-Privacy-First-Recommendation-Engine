import pandas as pd
import numpy as np
from sklearn.metrics import mean_squared_error
from scipy.sparse.linalg import svds

data = pd.read_csv('data/processed/cleaned_amazon_reviews_dataset.csv')

data['ProductID'] = range(len(data))
data['UserID'] = np.random.randint(1, 1000, len(data))

data['Rating'] = data['Sentiment'].map({1:1, 5:5})

interaction_matrix = data.pivot_table(index='Review', columns='ProductID', values='Rating', fill_value=0)

R = interaction_matrix.values

R = R.astype(float)

k = 50
U, sigma, Vt = svds(R, k=k)

sigma = np.diag(sigma)

predicted_ratings = np.dot(np.dot(U, sigma), Vt)

predicted_ratings_df = pd.DataFrame(predicted_ratings, index=interaction_matrix.index, columns=interaction_matrix.columns)

actual_ratings = R[R > 0]
predicted_ratings_nonzero = predicted_ratings[R > 0]

rmse = np.sqrt(mean_squared_error(actual_ratings, predicted_ratings_nonzero))
print("RMSE:",rmse)

user_id = interaction_matrix.index[0] 
user_predictions = predicted_ratings_df.loc[user_id].sort_values(ascending=False)

print("Top 5 recommended products for User {}:".format(user_id))
print(user_predictions.head(5))

np.save('model_updates_device_4/U.npy', U)
np.save('model_updates_device_4/Vt.npy', Vt)
np.save('model_updates_device_4/sigma.npy', sigma)
