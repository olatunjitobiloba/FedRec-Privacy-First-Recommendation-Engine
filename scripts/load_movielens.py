import pandas as pd

def load_movielens_data():
    url = "https://files.grouplens.org/datasets/movielens/ml-100k/u.data"
    columns = ["user_id", "item_id", "rating", "timestamp"]
    data = pd.read_csv(url, sep="\t", names=columns)
    return data

def preprocess_data(data):

    data['rating'] = data['rating'] / data['rating'].max()
    return data

def convert_timestamp(data):

    data["timestamp"] = pd.to_datetime(data["timestamp"], unit="s")
    return data

def load_movie_metadata():
    url = "https://files.grouplens.org/datasets/movielens/ml-100k/u.item"
    columns = ["item_id", "title", "release_date", "video_release_date", "IMDb_url", "genres"]
    movies = pd.read_csv(url, sep="|", names=columns, encoding="latin-1", usecols=[0, 1])
    return movies

def merge_data(ratings, movies):

    merged_data = pd.merge(ratings, movies, on="item_id")
    return merged_data


def load_and_preprocess():
    ratings = load_movielens_data()
    ratings = preprocess_data(ratings)
    ratings = convert_timestamp(ratings)
    movies = load_movie_metadata()
    full_data = merge_data(ratings, movies)
    return full_data


if __name__ == "__main__":
    data = load_and_preprocess()
    print(data.head())