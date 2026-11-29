import json
import os
import pickle
import time

import cv2
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from torch.utils.data import DataLoader, TensorDataset

DATA_DIR = os.path.join(os.path.dirname(__file__), "PlantVillage", "color")
OUT_DIR = os.path.join(os.path.dirname(__file__), "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

IMG_SIZE = (64, 64)
N_IMAGES = 100  # images per Tomato class
CLASS_PREFIX = "Tomato___"
BATCH_SIZE = 32
EPOCHS = 12
LR = 1e-3
SEED = 42

torch.manual_seed(SEED)
np.random.seed(SEED)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def load_dataset(data_dir, n_images=100, img_size=(64, 64)):
    images, labels = [], []
    classes = sorted(
        d
        for d in os.listdir(data_dir)
        if os.path.isdir(os.path.join(data_dir, d)) and d.startswith(CLASS_PREFIX)
    )
    print(f"[INFO] Found {len(classes)} Tomato classes.")
    for cls in classes:
        cls_dir = os.path.join(data_dir, cls)
        files = sorted(os.listdir(cls_dir))[:n_images]
        for fname in files:
            if not fname.lower().endswith((".jpg", ".jpeg", ".png")):
                continue
            img = cv2.imread(os.path.join(cls_dir, fname))
            if img is None:
                continue
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = cv2.resize(img, img_size)
            images.append(img)
            labels.append(cls)

    X = np.array(images, dtype=np.float32) / 255.0
    X = np.transpose(X, (0, 3, 1, 2))
    le = LabelEncoder()
    y = le.fit_transform(labels)
    print(f"[INFO] Loaded {len(X)} images across {len(le.classes_)} classes.")
    return X, y, le


class FastTomatoCNN(nn.Module):
    def __init__(self, n_classes):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.BatchNorm2d(32),
            nn.MaxPool2d(2),
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.BatchNorm2d(64),
            nn.MaxPool2d(2),
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.BatchNorm2d(128),
            nn.AdaptiveAvgPool2d((4, 4)),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(128 * 4 * 4, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.4),
            nn.Linear(256, n_classes),
        )

    def forward(self, x):
        return self.classifier(self.features(x))


def main():
    t0 = time.time()
    X, y, le = load_dataset(DATA_DIR, n_images=N_IMAGES, img_size=IMG_SIZE)
    n_classes = len(le.classes_)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEED, stratify=y
    )

    train_loader = DataLoader(
        TensorDataset(torch.from_numpy(X_train), torch.from_numpy(y_train).long()),
        batch_size=BATCH_SIZE,
        shuffle=True,
    )
    val_loader = DataLoader(
        TensorDataset(torch.from_numpy(X_test), torch.from_numpy(y_test).long()),
        batch_size=BATCH_SIZE,
        shuffle=False,
    )

    model = FastTomatoCNN(n_classes).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=LR)

    history = {"train_loss": [], "val_loss": [], "train_acc": [], "val_acc": []}

    print(f"[INFO] Training on {device} for {EPOCHS} epochs...")
    for epoch in range(1, EPOCHS + 1):
        model.train()
        tr_loss, tr_correct, tr_total = 0.0, 0, 0
        for bx, by in train_loader:
            bx, by = bx.to(device), by.to(device)
            if np.random.rand() < 0.5:
                bx = torch.flip(bx, dims=[3])
            optimizer.zero_grad()
            out = model(bx)
            loss = criterion(out, by)
            loss.backward()
            optimizer.step()
            tr_loss += loss.item() * bx.size(0)
            tr_correct += (out.argmax(1) == by).sum().item()
            tr_total += bx.size(0)

        model.eval()
        va_loss, va_correct, va_total = 0.0, 0, 0
        with torch.no_grad():
            for bx, by in val_loader:
                bx, by = bx.to(device), by.to(device)
                out = model(bx)
                loss = criterion(out, by)
                va_loss += loss.item() * bx.size(0)
                va_correct += (out.argmax(1) == by).sum().item()
                va_total += bx.size(0)

        history["train_loss"].append(tr_loss / tr_total)
        history["val_loss"].append(va_loss / va_total)
        history["train_acc"].append(tr_correct / tr_total)
        history["val_acc"].append(va_correct / va_total)
        print(
            f"Epoch {epoch:02d}/{EPOCHS} | "
            f"Train Acc: {history['train_acc'][-1]*100:.2f}% | "
            f"Val Acc: {history['val_acc'][-1]*100:.2f}%",
            flush=True,
        )

    torch.save(model.state_dict(), os.path.join(OUT_DIR, "plant_disease_cnn.pth"))
    with open(os.path.join(OUT_DIR, "label_encoder.pkl"), "wb") as f:
        pickle.dump(le, f)

    # Evaluate
    model.eval()
    y_preds = []
    with torch.no_grad():
        for bx, _ in val_loader:
            y_preds.append(model(bx.to(device)).argmax(1).cpu().numpy())
    y_pred = np.concatenate(y_preds)

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, average="weighted", zero_division=0)
    rec = recall_score(y_test, y_pred, average="weighted", zero_division=0)
    f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)

    print(f"\n[EVAL] Test Accuracy : {acc*100:.2f}%")
    print(f"[EVAL] Precision (W) : {prec*100:.2f}%")
    print(f"[EVAL] Recall (W)    : {rec*100:.2f}%")
    print(f"[EVAL] F1-Score (W)  : {f1*100:.2f}%")

    with open(os.path.join(OUT_DIR, "classification_report.txt"), "w") as f:
        f.write(classification_report(y_test, y_pred, target_names=le.classes_, zero_division=0))

    # Plot Accuracy & Loss
    epochs_r = range(1, EPOCHS + 1)
    plt.figure(figsize=(12, 4))
    plt.subplot(1, 2, 1)
    plt.plot(epochs_r, [a * 100 for a in history["train_acc"]], "b-o", label="Train Acc")
    plt.plot(epochs_r, [a * 100 for a in history["val_acc"]], "r-o", label="Val Acc")
    plt.title("Training vs. Validation Accuracy")
    plt.xlabel("Epochs")
    plt.ylabel("Accuracy (%)")
    plt.legend()
    plt.grid(True, alpha=0.3)

    plt.subplot(1, 2, 2)
    plt.plot(epochs_r, history["train_loss"], "b-o", label="Train Loss")
    plt.plot(epochs_r, history["val_loss"], "r-o", label="Val Loss")
    plt.title("Training vs. Validation Loss")
    plt.xlabel("Epochs")
    plt.ylabel("Loss")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "accuracy_loss_curves.png"), dpi=150)
    plt.close()

    # Plot Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    short_names = [c.replace("Tomato___", "") for c in le.classes_]
    plt.figure(figsize=(10, 8))
    plt.imshow(cm, interpolation="nearest", cmap="Blues")
    plt.title("Tomato Disease Confusion Matrix")
    plt.colorbar()
    ticks = np.arange(n_classes)
    plt.xticks(ticks, short_names, rotation=45, ha="right", fontsize=8)
    plt.yticks(ticks, short_names, fontsize=8)
    plt.xlabel("Predicted")
    plt.ylabel("True")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "confusion_matrix.png"), dpi=150)
    plt.close()

    summary = {
        "classes": list(le.classes_),
        "n_images": int(len(X)),
        "epochs": EPOCHS,
        "test_accuracy": round(acc * 100, 2),
        "precision_weighted": round(prec * 100, 2),
        "recall_weighted": round(rec * 100, 2),
        "f1_weighted": round(f1 * 100, 2),
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    with open(os.path.join(OUT_DIR, "results_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(f"[DONE] Finished in {summary['elapsed_seconds']}s!")


if __name__ == "__main__":
    main()
