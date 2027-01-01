import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline


def train(csv_file, column, model_file):
    data = pd.read_csv(csv_file)
    model = make_pipeline(TfidfVectorizer(), LogisticRegression())
    model.fit(data["message"], data[column])
    joblib.dump(model, model_file)
    print("Saved:", model_file)


train("ml/tickets.csv", "category", "ml/category_model.joblib")
train("ml/sentiment.csv", "sentiment", "ml/sentiment_model.joblib")
