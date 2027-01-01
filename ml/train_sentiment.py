import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

data = pd.read_csv("ml/sentiment.csv")

model = make_pipeline(TfidfVectorizer(), LogisticRegression())
model.fit(data["message"], data["sentiment"])
joblib.dump(model, "ml/sentiment_model.joblib")
print("Sentiment saved")