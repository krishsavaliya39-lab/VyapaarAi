from pathlib import Path
import numpy as np, keras
from PIL import Image

model = keras.models.load_model("ml/box_model.keras")
right = 0
files = sorted(Path("test_upload").iterdir())
for f in files:
    img = Image.open(f).convert("RGB").resize((160, 160))
    p = float(model.predict(np.array([img], dtype="float32"), verbose=0)[0][0])
    got = "intact" if p >= 0.5 else "damaged"
    ok = f.name.startswith(got)
    right += ok
    print(f"{f.name:20} -> {got:8} {'Sachu' if ok else 'KHOTU'}")
print(f"Total: {right}/{len(files)}")