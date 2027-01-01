import joblib
import pandas as pd
from datasets import load_dataset
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

name = "bitext/Bitext-customer-support-llm-chatbot-training-dataset"
data = load_dataset(name, split="train").to_pandas()

mapping = {"REFUND": "Refund", "PAYMENT": "Billing", "INVOICE": "Billing",
           "ORDER": "Order", "DELIVERY": "Order", "SHIPPING": "Order",
           "CANCEL": "Order", "ACCOUNT": "Technical"}
data["label"] = data["category"].map(mapping).fillna("General")

big = data.groupby("label").sample(300, random_state=42)
big = big[["instruction", "label"]]
big.columns = ["message", "category"]
own = pd.read_csv("ml/tickets.csv")
train = pd.concat([big] + [own] * 10, ignore_index=True)

model = make_pipeline(
    TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)),
    LogisticRegression(max_iter=1000))
model.fit(train["message"], train["category"])
joblib.dump(model, "ml/category_model.joblib")
print("Model saved")