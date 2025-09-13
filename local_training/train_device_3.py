import pandas as pd
import numpy as np
from sklearn.metrics import mean_squared_error
from math import sqrt

data = pd.read_csv('data/processed/cleaned_movielens.csv')

user_item_matrix = data.pivot_table(index='user_id', columns = 'movie_id', values = 'rating')

user_item_matrix = user_item_matrix.fillna(0)

from scipy.sparse.linalg import svds
from scipy.sparse import csr_matrix

user_item_matrix_sparse = csr_matrix(user_item_matrix.values)

U, sigma, Vt = svds(user_item_matrix_sparse, k=50)
sigma = np.diag(sigma)

predicted_ratings = np.dot(np.dot(U, sigma), Vt)

predicted_ratings_df = pd. DataFrame(predicted_ratings, index=user_item_matrix.index, columns=user_item_matrix.columns)

def rmse(true_ratings, predicted_ratings):
    true_ratings = true_ratings.values.flatten()
    predicted_ratings = predicted_ratings.values.flatten()
    mask = true_ratings > 0
    return sqrt(mean_squared_error(true_ratings[mask], predicted_ratings[mask]))

error = rmse(user_item_matrix, predicted_ratings_df)
print(f"Model RMSE: {error}")

predicted_ratings_df.to_csv('predicted_ratings_movielens.csv', index=True)
print("Predicted ratings saved!")

np.save('U_matrix_movielens.npy', U)
np.save('Vt_matrix_movielens.npy', Vt)
print("Model updates (U and Vt matrices) saved!")