import nltk 
nltk.download('punkt')
nltk.download('stopwords')
import pandas as pd
import numpy as np
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split

data = pd.read_csv('data/raw/Amazon-Product-Reviews-Dataset.csv')

def clean_text(text):
    text = re.sub(r'<.*?>', '', text)
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    text = text.lower()
    text = re.sub(r'\s+', ' ', text).strip()
    return text

data['Review'] = data['Review'].fillna('').astype(str)

data['Review'] = data['Review'].apply(clean_text)
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords

stop_words = set(stopwords.words('english'))

def tokenize_and_remove_stopwords(text):
    tokens = word_tokenize(text)
    tokens = [word for word in tokens if word not in stop_words]
    return ' '.join(tokens)

data['Review'] = data['Review'].apply(tokenize_and_remove_stopwords)

vectorizer = TfidfVectorizer(max_features=5000)
X = vectorizer.fit_transform(data['Review'])

y = data['Sentiment']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print("Preprocessing complete! Ready for local model training.")

data.to_csv('data/processed/cleaned_amazon_reviews_dataset.csv', index=False)
