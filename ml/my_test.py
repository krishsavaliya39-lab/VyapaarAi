import joblib

model = joblib.load("ml/category_model.joblib")

tests = [
    ("money cut from bank but order not placed", "Billing"),
    ("still waiting for my parcel since 10 days", "Order"),
    ("item is broken, give my money back", "Refund"),
    ("app closes when I open cart", "Technical"),
    ("are you open on sunday", "General"),
    ("paisa cut ho gaya but no order", "Billing"),
    ("wen wil my stuff reach", "Order"),
    ("screen goes blank after login", "Technical"),
]

correct = 0
for text, expected in tests:
    result = model.predict([text])[0]
    correct += result == expected
    print(f"{text} -> {result} (expected {expected})")

print(f"Sacha: {correct}/{len(tests)}")