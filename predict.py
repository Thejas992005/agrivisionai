import os
import pickle
import sys

import cv2
import matplotlib.pyplot as plt
import numpy as np
import torch
from train_and_evaluate import FastTomatoCNN, IMG_SIZE, OUT_DIR


def predict_image(image_path):
    with open(os.path.join(OUT_DIR, "label_encoder.pkl"), "rb") as f:
        le = pickle.load(f)

    model = FastTomatoCNN(len(le.classes_))
    model.load_state_dict(
        torch.load(os.path.join(OUT_DIR, "plant_disease_cnn.pth"), map_location="cpu")
    )
    model.eval()

    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Could not read image: {image_path}")

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    resized = cv2.resize(img_rgb, IMG_SIZE).astype(np.float32) / 255.0
    tensor = torch.from_numpy(np.transpose(resized, (2, 0, 1))).unsqueeze(0)

    with torch.no_grad():
        probs = torch.softmax(model(tensor), dim=1)[0]
        idx = int(probs.argmax().item())
        conf = float(probs[idx].item()) * 100.0

    disease_name = le.classes_[idx].replace("Tomato___", "").replace("_", " ")
    print(f"Predicted Disease: {disease_name} ({conf:.2f}% confidence)")

    plt.imshow(img_rgb)
    plt.title(f"{disease_name} ({conf:.1f}%)")
    plt.axis("off")
    plt.show()
    return disease_name, conf


if __name__ == "__main__":
    if len(sys.argv) > 1:
        path = sys.argv[1]
    else:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        path = filedialog.askopenfilename(
            title="Select a Tomato Leaf Photo",
            filetypes=[("Image files", "*.jpg *.jpeg *.png")],
        )
        if not path:
            print("No image selected.")
            sys.exit(0)

    predict_image(path)
