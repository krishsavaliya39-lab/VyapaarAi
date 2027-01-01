import keras

data = keras.utils.image_dataset_from_directory(
    "ml/download/test", image_size=(160, 160), label_mode="binary", shuffle=False)
loss, acc = keras.models.load_model("ml/box_model.keras").evaluate(data)
print(f"Test accuracy: {acc:.1%}")