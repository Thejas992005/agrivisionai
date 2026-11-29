import csv
import hashlib
import json
import os
import pickle
import sys
import time
from collections import Counter

import cv2
import numpy as np
import pandas as pd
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
from torch.utils.data import DataLoader, TensorDataset

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA_DIR = os.path.join(ROOT_DIR, "PlantVillage", "color")
OUT_DIR = os.path.join(ROOT_DIR, "outputs")
DOC_DIR = os.path.join(ROOT_DIR, "Project_Documentation")
EXP_DIR = os.path.join(DOC_DIR, "experimental_results")
os.makedirs(EXP_DIR, exist_ok=True)

sys.path.insert(0, ROOT_DIR)
from app import PlantDiseaseCNN  # noqa: E402

SEED = 42
N_IMAGES_PER_CLASS = 200
CNN_IMG_SIZE = (128, 128)
MLP_IMG_SIZE = (32, 32)
BATCH_SIZE = 32

torch.manual_seed(SEED)
np.random.seed(SEED)
DEVICE = torch.device("cpu")


def collect_dataset_stats():
    all_classes = sorted(
        d for d in os.listdir(DATA_DIR) if os.path.isdir(os.path.join(DATA_DIR, d))
    )
    all_species = sorted(set(d.split("___")[0] for d in all_classes))
    all_counts = {}
    for d in all_classes:
        files = [
            f
            for f in os.listdir(os.path.join(DATA_DIR, d))
            if f.lower().endswith((".jpg", ".jpeg", ".png"))
        ]
        all_counts[d] = len(files)

    tomato_classes = [d for d in all_classes if d.startswith("Tomato___")]
    tomato_rows = []
    healthy_count = 0
    diseased_count = 0
    corrupt_tomato = 0
    dim_counter = Counter()
    ext_counter = Counter()
    hashes = set()
    dup_count = 0

    for d in tomato_classes:
        cdir = os.path.join(DATA_DIR, d)
        files = sorted(os.listdir(cdir))
        valid_files = [f for f in files if f.lower().endswith((".jpg", ".jpeg", ".png"))]
        cnt = len(valid_files)
        is_healthy = "healthy" in d.lower()
        if is_healthy:
            healthy_count += cnt
        else:
            diseased_count += cnt

        # Check all subset images (first 200) and sample check rest for dims/hashes
        for idx, fname in enumerate(valid_files):
            ext_counter[os.path.splitext(fname)[1].lower()] += 1
            if idx < N_IMAGES_PER_CLASS:
                fpath = os.path.join(cdir, fname)
                with open(fpath, "rb") as fh:
                    h = hashlib.md5(fh.read()).hexdigest()
                if h in hashes:
                    dup_count += 1
                else:
                    hashes.add(h)
                img = cv2.imread(fpath)
                if img is None:
                    corrupt_tomato += 1
                else:
                    dim_counter[f"{img.shape[1]}x{img.shape[0]}x{img.shape[2]}"] += 1

        tomato_rows.append(
            {
                "class_name": d,
                "display_name": d.replace("Tomato___", "").replace("_", " "),
                "category": "Healthy" if is_healthy else "Diseased",
                "full_count": cnt,
                "subset_count": min(cnt, N_IMAGES_PER_CLASS),
            }
        )

    pd.DataFrame(tomato_rows).to_csv(
        os.path.join(EXP_DIR, "tomato_class_counts.csv"), index=False
    )

    stats = {
        "full_plantvillage_classes": len(all_classes),
        "full_plantvillage_species": len(all_species),
        "full_plantvillage_images": sum(all_counts.values()),
        "tomato_classes": len(tomato_classes),
        "tomato_total_images": sum(r["full_count"] for r in tomato_rows),
        "tomato_healthy_images": healthy_count,
        "tomato_diseased_images": diseased_count,
        "subset_total_images": sum(r["subset_count"] for r in tomato_rows),
        "subset_healthy_images": sum(
            r["subset_count"] for r in tomato_rows if r["category"] == "Healthy"
        ),
        "subset_diseased_images": sum(
            r["subset_count"] for r in tomato_rows if r["category"] == "Diseased"
        ),
        "image_formats": dict(ext_counter),
        "checked_subset_dimensions": dict(dim_counter),
        "checked_subset_corrupt": corrupt_tomato,
        "checked_subset_exact_duplicates": dup_count,
        "class_table": tomato_rows,
    }
    with open(os.path.join(EXP_DIR, "dataset_stats.json"), "w") as f:
        json.dump(stats, f, indent=2)
    print("[STATS] Dataset statistics saved.")
    return stats


class TomatoMLP(nn.Module):
    def __init__(self, input_dim, hidden_layers, n_classes, activation="relu"):
        super().__init__()
        self.activation_name = activation
        layers = []
        in_d = input_dim
        for h in hidden_layers:
            layers.append(nn.Linear(in_d, h))
            layers.append(nn.BatchNorm1d(h))
            if activation == "relu":
                layers.append(nn.ReLU(inplace=True))
            elif activation == "tanh":
                layers.append(nn.Tanh())
            elif activation == "sigmoid":
                layers.append(nn.Sigmoid())
            else:
                raise ValueError(activation)
            layers.append(nn.Dropout(0.3))
            in_d = h
        layers.append(nn.Linear(in_d, n_classes))
        self.net = nn.Sequential(*layers)
        self._init_weights()

    def _init_weights(self):
        for m in self.modules():
            if isinstance(m, nn.Linear):
                if self.activation_name == "relu":
                    nn.init.kaiming_normal_(m.weight, nonlinearity="relu")
                else:
                    nn.init.xavier_uniform_(m.weight)
                if m.bias is not None:
                    nn.init.zeros_(m.bias)

    def forward(self, x):
        return self.net(x)


def load_subset_data(le):
    classes = list(le.classes_)
    X_cnn, X_mlp, y_list, paths = [], [], [], []
    for cls in classes:
        cdir = os.path.join(DATA_DIR, cls)
        files = sorted(os.listdir(cdir))[:N_IMAGES_PER_CLASS]
        for fname in files:
            if not fname.lower().endswith((".jpg", ".jpeg", ".png")):
                continue
            fpath = os.path.join(cdir, fname)
            img = cv2.imread(fpath)
            if img is None:
                continue
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img_128 = cv2.resize(img_rgb, CNN_IMG_SIZE).astype(np.float32) / 255.0
            img_32 = cv2.resize(img_rgb, MLP_IMG_SIZE).astype(np.float32) / 255.0
            X_cnn.append(np.transpose(img_128, (2, 0, 1)))
            X_mlp.append(img_32.reshape(-1))
            y_list.append(cls)
            paths.append(fpath)

    X_cnn = np.array(X_cnn, dtype=np.float32)
    X_mlp = np.array(X_mlp, dtype=np.float32)
    y = le.transform(y_list)
    paths = np.array(paths)
    return X_cnn, X_mlp, y, paths


def evaluate_saved_cnn(X_cnn_test, y_test, paths_test, le):
    model = PlantDiseaseCNN(len(le.classes_))
    state = torch.load(os.path.join(OUT_DIR, "plant_disease_cnn.pth"), map_location="cpu")
    model.load_state_dict(state)
    model.eval()

    # Architecture layer table
    arch_rows = []
    dummy = torch.zeros(1, 3, 128, 128)
    x = dummy
    for name, layer in model.features.named_children():
        in_shape = tuple(x.shape[1:])
        x = layer(x)
        out_shape = tuple(x.shape[1:])
        params = sum(p.numel() for p in layer.parameters() if p.requires_grad)
        arch_rows.append(
            {
                "block": "Features",
                "layer": f"features.{name}",
                "type": layer.__class__.__name__,
                "input_shape": str(in_shape),
                "output_shape": str(out_shape),
                "trainable_params": params,
            }
        )
    for name, layer in model.classifier.named_children():
        in_shape = tuple(x.shape[1:])
        x = layer(x)
        out_shape = tuple(x.shape[1:])
        params = sum(p.numel() for p in layer.parameters() if p.requires_grad)
        arch_rows.append(
            {
                "block": "Classifier",
                "layer": f"classifier.{name}",
                "type": layer.__class__.__name__,
                "input_shape": str(in_shape),
                "output_shape": str(out_shape),
                "trainable_params": params,
            }
        )
    pd.DataFrame(arch_rows).to_csv(
        os.path.join(EXP_DIR, "cnn_architecture.csv"), index=False
    )

    loader = DataLoader(
        TensorDataset(torch.from_numpy(X_cnn_test), torch.from_numpy(y_test).long()),
        batch_size=32,
        shuffle=False,
    )
    all_probs, all_preds = [], []
    t_inf = time.time()
    with torch.no_grad():
        for bx, _ in loader:
            logits = model(bx)
            probs = torch.softmax(logits, dim=1)
            all_probs.append(probs.numpy())
            all_preds.append(probs.argmax(1).numpy())
    inf_time = time.time() - t_inf

    probs = np.concatenate(all_probs, axis=0)
    y_pred = np.concatenate(all_preds, axis=0)

    acc = accuracy_score(y_test, y_pred)
    prec_w = precision_score(y_test, y_pred, average="weighted", zero_division=0)
    rec_w = recall_score(y_test, y_pred, average="weighted", zero_division=0)
    f1_w = f1_score(y_test, y_pred, average="weighted", zero_division=0)
    prec_m = precision_score(y_test, y_pred, average="macro", zero_division=0)
    rec_m = recall_score(y_test, y_pred, average="macro", zero_division=0)
    f1_m = f1_score(y_test, y_pred, average="macro", zero_division=0)

    rep_dict = classification_report(
        y_test, y_pred, target_names=le.classes_, output_dict=True, zero_division=0
    )
    rep_rows = []
    for k, v in rep_dict.items():
        if isinstance(v, dict):
            rep_rows.append(
                {
                    "class": k,
                    "precision": round(v["precision"], 4),
                    "recall": round(v["recall"], 4),
                    "f1_score": round(v["f1-score"], 4),
                    "support": int(v["support"]),
                }
            )
    pd.DataFrame(rep_rows).to_csv(
        os.path.join(EXP_DIR, "cnn_classification_report.csv"), index=False
    )

    cm = confusion_matrix(y_test, y_pred)
    pd.DataFrame(cm, index=le.classes_, columns=le.classes_).to_csv(
        os.path.join(EXP_DIR, "cnn_confusion_matrix.csv")
    )

    # Collect sample predictions (correct + misclassified)
    correct_idx = np.where(y_pred == y_test)[0]
    wrong_idx = np.where(y_pred != y_test)[0]
    samples = []
    for i in list(correct_idx[:8]) + list(wrong_idx[:4]):
        samples.append(
            {
                "path": str(paths_test[i]),
                "filename": os.path.basename(paths_test[i]),
                "actual": le.classes_[y_test[i]],
                "predicted": le.classes_[y_pred[i]],
                "confidence": round(float(probs[i, y_pred[i]]) * 100.0, 2),
                "correct": bool(y_pred[i] == y_test[i]),
            }
        )
    with open(os.path.join(EXP_DIR, "cnn_sample_predictions.json"), "w") as f:
        json.dump(samples, f, indent=2)

    total_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    summary = {
        "model_name": "PlantDiseaseCNN (5-Block CNN + Dense)",
        "total_trainable_params": total_params,
        "test_samples": int(len(y_test)),
        "test_accuracy": round(acc * 100, 2),
        "precision_weighted": round(prec_w * 100, 2),
        "recall_weighted": round(rec_w * 100, 2),
        "f1_weighted": round(f1_w * 100, 2),
        "precision_macro": round(prec_m * 100, 2),
        "recall_macro": round(rec_m * 100, 2),
        "f1_macro": round(f1_m * 100, 2),
        "inference_time_400_sec": round(inf_time, 3),
        "correct_count": int((y_pred == y_test).sum()),
        "misclassified_count": int((y_pred != y_test).sum()),
    }
    print(f"[CNN EVAL] Test Accuracy: {summary['test_accuracy']}% ({summary['correct_count']}/{summary['test_samples']})")
    return summary


def train_mlp_config(X_tr, y_tr, X_val, y_val, hidden_layers, activation, lr, epochs, n_classes):
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    tr_loader = DataLoader(
        TensorDataset(torch.from_numpy(X_tr), torch.from_numpy(y_tr).long()),
        batch_size=BATCH_SIZE,
        shuffle=True,
    )
    va_loader = DataLoader(
        TensorDataset(torch.from_numpy(X_val), torch.from_numpy(y_val).long()),
        batch_size=BATCH_SIZE,
        shuffle=False,
    )
    model = TomatoMLP(X_tr.shape[1], hidden_layers, n_classes, activation=activation).to(DEVICE)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=lr)

    history = {"train_loss": [], "val_loss": [], "train_acc": [], "val_acc": []}
    t0 = time.time()
    for _ in range(epochs):
        model.train()
        tl, tc, tt = 0.0, 0, 0
        for bx, by in tr_loader:
            optimizer.zero_grad()
            out = model(bx)
            loss = criterion(out, by)
            loss.backward()
            optimizer.step()
            tl += loss.item() * bx.size(0)
            tc += (out.argmax(1) == by).sum().item()
            tt += bx.size(0)

        model.eval()
        vl, vc, vt = 0.0, 0, 0
        with torch.no_grad():
            for bx, by in va_loader:
                out = model(bx)
                loss = criterion(out, by)
                vl += loss.item() * bx.size(0)
                vc += (out.argmax(1) == by).sum().item()
                vt += bx.size(0)

        history["train_loss"].append(tl / tt)
        history["val_loss"].append(vl / vt)
        history["train_acc"].append(tc / tt)
        history["val_acc"].append(vc / vt)

    elapsed = time.time() - t0
    params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return model, history, elapsed, params


def run_mlp_experiments(X_tr, y_tr, X_val, y_val, X_test, y_test, le):
    n_classes = len(le.classes_)
    configs = [
        # Group A: Learning Rate (baseline [128, 64], ReLU, 20 epochs)
        ("EXP-LR1", "Learning Rate", [128, 64], "relu", 0.01, 20),
        ("EXP-LR2", "Learning Rate", [128, 64], "relu", 0.001, 20),
        ("EXP-LR3", "Learning Rate", [128, 64], "relu", 0.0001, 20),
        # Group B: Hidden Layers & Neurons (ReLU, LR=0.001, 20 epochs)
        ("EXP-ARCH1", "Architecture", [64], "relu", 0.001, 20),
        ("EXP-ARCH2", "Architecture", [128, 64], "relu", 0.001, 20),
        ("EXP-ARCH3", "Architecture", [256, 128, 64], "relu", 0.001, 20),
        ("EXP-ARCH4", "Architecture", [512, 256, 128], "relu", 0.001, 20),
        # Group C: Number of Epochs ([256, 128, 64], ReLU, LR=0.001)
        ("EXP-EP1", "Epochs", [256, 128, 64], "relu", 0.001, 10),
        ("EXP-EP2", "Epochs", [256, 128, 64], "relu", 0.001, 20),
        ("EXP-EP3", "Epochs", [256, 128, 64], "relu", 0.001, 30),
        # Group D: Activation Function ([256, 128, 64], LR=0.001, 20 epochs)
        ("EXP-ACT1", "Activation", [256, 128, 64], "relu", 0.001, 20),
        ("EXP-ACT2", "Activation", [256, 128, 64], "tanh", 0.001, 20),
        ("EXP-ACT3", "Activation", [256, 128, 64], "sigmoid", 0.001, 20),
    ]

    results = []
    best_model = None
    best_hist = None
    best_val_acc = -1.0
    best_cfg = None

    for exp_id, group, hidden, act, lr, ep in configs:
        m, h, elapsed, params = train_mlp_config(
            X_tr, y_tr, X_val, y_val, hidden, act, lr, ep, n_classes
        )
        tr_acc = round(h["train_acc"][-1] * 100, 2)
        va_acc = round(h["val_acc"][-1] * 100, 2)
        va_loss = round(h["val_loss"][-1], 4)
        tr_loss = round(h["train_loss"][-1], 4)
        row = {
            "experiment_id": exp_id,
            "group": group,
            "hidden_layers": len(hidden),
            "neurons": "-".join(map(str, hidden)),
            "activation": act.upper(),
            "learning_rate": lr,
            "epochs": ep,
            "trainable_params": params,
            "train_accuracy": tr_acc,
            "val_accuracy": va_acc,
            "train_loss": tr_loss,
            "val_loss": va_loss,
            "training_time_sec": round(elapsed, 2),
        }
        results.append(row)
        print(
            f"[{exp_id}] {group:13s} | {row['neurons']:11s} | {act:7s} | lr={lr:<6} | ep={ep:2d} -> "
            f"Train: {tr_acc:5.2f}%, Val: {va_acc:5.2f}%, ValLoss: {va_loss:.4f} ({elapsed:.2f}s)"
        )
        if h["val_acc"][-1] > best_val_acc:
            best_val_acc = h["val_acc"][-1]
            best_model = m
            best_hist = h
            best_cfg = row

    pd.DataFrame(results).to_csv(
        os.path.join(EXP_DIR, "experiment_results.csv"), index=False
    )

    # Save best MLP weights & history
    torch.save(best_model.state_dict(), os.path.join(EXP_DIR, "best_mlp_model.pth"))
    with open(os.path.join(EXP_DIR, "mlp_history.json"), "w") as f:
        json.dump(best_hist, f, indent=2)

    # Save MLP architecture table
    arch_rows = []
    dummy = torch.zeros(2, X_tr.shape[1])
    x = dummy
    for name, layer in best_model.net.named_children():
        in_shape = tuple(x.shape[1:])
        x = layer(x)
        out_shape = tuple(x.shape[1:])
        params = sum(p.numel() for p in layer.parameters() if p.requires_grad)
        arch_rows.append(
            {
                "layer": f"net.{name}",
                "type": layer.__class__.__name__,
                "input_shape": str(in_shape),
                "output_shape": str(out_shape),
                "trainable_params": params,
            }
        )
    pd.DataFrame(arch_rows).to_csv(
        os.path.join(EXP_DIR, "mlp_architecture.csv"), index=False
    )

    # Evaluate best MLP once on held-out Test set (400 images)
    best_model.eval()
    t_inf = time.time()
    with torch.no_grad():
        logits = best_model(torch.from_numpy(X_test))
        probs = torch.softmax(logits, dim=1).numpy()
        y_pred = probs.argmax(1)
    inf_time = time.time() - t_inf

    acc = accuracy_score(y_test, y_pred)
    prec_w = precision_score(y_test, y_pred, average="weighted", zero_division=0)
    rec_w = recall_score(y_test, y_pred, average="weighted", zero_division=0)
    f1_w = f1_score(y_test, y_pred, average="weighted", zero_division=0)

    rep_dict = classification_report(
        y_test, y_pred, target_names=le.classes_, output_dict=True, zero_division=0
    )
    rep_rows = []
    for k, v in rep_dict.items():
        if isinstance(v, dict):
            rep_rows.append(
                {
                    "class": k,
                    "precision": round(v["precision"], 4),
                    "recall": round(v["recall"], 4),
                    "f1_score": round(v["f1-score"], 4),
                    "support": int(v["support"]),
                }
            )
    pd.DataFrame(rep_rows).to_csv(
        os.path.join(EXP_DIR, "mlp_classification_report.csv"), index=False
    )
    cm = confusion_matrix(y_test, y_pred)
    pd.DataFrame(cm, index=le.classes_, columns=le.classes_).to_csv(
        os.path.join(EXP_DIR, "mlp_confusion_matrix.csv")
    )

    mlp_summary = {
        "model_name": f"Best ANN/MLP Baseline ({best_cfg['neurons']}, {best_cfg['activation']})",
        "best_config": best_cfg,
        "total_trainable_params": best_cfg["trainable_params"],
        "test_samples": int(len(y_test)),
        "test_accuracy": round(acc * 100, 2),
        "precision_weighted": round(prec_w * 100, 2),
        "recall_weighted": round(rec_w * 100, 2),
        "f1_weighted": round(f1_w * 100, 2),
        "inference_time_400_sec": round(inf_time, 3),
        "correct_count": int((y_pred == y_test).sum()),
        "misclassified_count": int((y_pred != y_test).sum()),
    }
    print(f"[MLP EVAL] Best Config {best_cfg['experiment_id']} Test Accuracy: {mlp_summary['test_accuracy']}%")
    return mlp_summary


def main():
    stats = collect_dataset_stats()
    with open(os.path.join(OUT_DIR, "label_encoder.pkl"), "rb") as f:
        le = pickle.load(f)

    X_cnn, X_mlp, y, paths = load_subset_data(le)
    # Exact 80/20 test split (1600 train_full / 400 test)
    idx_all = np.arange(len(y))
    idx_train_full, idx_test = train_test_split(
        idx_all, test_size=0.2, random_state=SEED, stratify=y
    )
    # Split train_full into Train (1280) and Validation (320) without touching Test
    idx_tr, idx_val = train_test_split(
        idx_train_full, test_size=0.2, random_state=SEED, stratify=y[idx_train_full]
    )

    split_info = {
        "total_subset": int(len(y)),
        "train_count": int(len(idx_tr)),
        "train_pct": 64.0,
        "val_count": int(len(idx_val)),
        "val_pct": 16.0,
        "test_count": int(len(idx_test)),
        "test_pct": 20.0,
    }
    with open(os.path.join(EXP_DIR, "split_info.json"), "w") as f:
        json.dump(split_info, f, indent=2)

    cnn_summary = evaluate_saved_cnn(X_cnn[idx_test], y[idx_test], paths[idx_test], le)
    mlp_summary = run_mlp_experiments(
        X_mlp[idx_tr], y[idx_tr],
        X_mlp[idx_val], y[idx_val],
        X_mlp[idx_test], y[idx_test],
        le,
    )

    comparison = {"cnn": cnn_summary, "mlp": mlp_summary, "split": split_info}
    with open(os.path.join(EXP_DIR, "cnn_vs_mlp_comparison.json"), "w") as f:
        json.dump(comparison, f, indent=2)
    print("[DONE] All experiments & evaluations complete!")


if __name__ == "__main__":
    main()
