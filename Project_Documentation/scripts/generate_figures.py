import json
import os
import shutil

import cv2
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA_DIR = os.path.join(ROOT_DIR, "PlantVillage", "color")
OUT_DIR = os.path.join(ROOT_DIR, "outputs")
DOC_DIR = os.path.join(ROOT_DIR, "Project_Documentation")
EXP_DIR = os.path.join(DOC_DIR, "experimental_results")
FIG_DIR = os.path.join(DOC_DIR, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#334155"


def draw_box(ax, x, y, w, h, text, fc="#eff6ff", ec="#1d4ed8", fontsize=9, bold=False):
    box = patches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        facecolor=fc,
        edgecolor=ec,
        linewidth=1.5,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2,
        y + h / 2,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        fontweight="bold" if bold else "normal",
        color="#0f172a",
    )


def draw_arrow(ax, x1, y1, x2, y2, color="#334155"):
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6, shrinkA=2, shrinkB=2),
    )


def fig01_sample_grid(stats):
    classes = [r["class_name"] for r in stats["class_table"]]
    fig, axes = plt.subplots(2, 5, figsize=(15, 6.8))
    fig.suptitle(
        "Representative Tomato Leaf Samples Across All 10 PlantVillage Classes",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )
    for ax, cls in zip(axes.flat, classes):
        cdir = os.path.join(DATA_DIR, cls)
        f = sorted(os.listdir(cdir))[0]
        img = cv2.cvtColor(cv2.imread(os.path.join(cdir, f)), cv2.COLOR_BGR2RGB)
        ax.imshow(img)
        lbl = cls.replace("Tomato___", "").replace("_", " ")
        if len(lbl) > 22:
            lbl = lbl.replace("Two-spotted ", "Two-spotted\n").replace("Yellow Leaf ", "Yellow Leaf\n")
        ax.set_title(lbl, fontsize=9.5, fontweight="bold", pad=6)
        ax.axis("off")
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(os.path.join(FIG_DIR, "fig01_dataset_sample_grid.png"), dpi=200)
    plt.close()


def fig02_class_distribution(stats):
    df = pd.DataFrame(stats["class_table"])
    names = [n.replace("Tomato ", "") for n in df["display_name"]]
    x = np.arange(len(names))
    fig, ax = plt.subplots(figsize=(12, 5.5))
    bars1 = ax.bar(x - 0.18, df["full_count"], width=0.36, label="Full Tomato Subset (18,160)", color="#1b7a43")
    bars2 = ax.bar(x + 0.18, df["subset_count"], width=0.36, label="Balanced Experimental Subset (2,000)", color="#2563eb")
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=30, ha="right", fontsize=9)
    ax.set_ylabel("Number of Images", fontsize=11)
    ax.set_title("Class Distribution: Full Tomato Dataset vs. Balanced Experimental Subset", fontsize=13, fontweight="bold")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    for b in bars1:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 60, f"{int(b.get_height())}", ha="center", va="bottom", fontsize=7.5)
    for b in bars2:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 60, f"{int(b.get_height())}", ha="center", va="bottom", fontsize=7.5)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig02_class_distribution.png"), dpi=200)
    plt.close()


def fig03_dataset_splitting(split_info):
    labels = [
        f"Training Set\n({split_info['train_count']} images, {split_info['train_pct']:.0f}%)",
        f"Validation Set\n({split_info['val_count']} images, {split_info['val_pct']:.0f}%)",
        f"Held-Out Test Set\n({split_info['test_count']} images, {split_info['test_pct']:.0f}%)",
    ]
    sizes = [split_info["train_count"], split_info["val_count"], split_info["test_count"]]
    colors = ["#1b7a43", "#f59e0b", "#2563eb"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
    ax1.pie(sizes, labels=labels, autopct="%1.1f%%", colors=colors, startangle=140, textprops={"fontsize": 9.5})
    ax1.set_title("Stratified Dataset Partition (2,000 Images)", fontsize=12, fontweight="bold")

    ax2.barh(["Test (Held-out)", "Validation", "Training"], [sizes[2], sizes[1], sizes[0]], color=[colors[2], colors[1], colors[0]])
    ax2.set_xlabel("Number of Images (10 Classes Balanced)", fontsize=10)
    ax2.set_title("Images per Partition (Stratified, Seed=42)", fontsize=12, fontweight="bold")
    for i, v in enumerate([sizes[2], sizes[1], sizes[0]]):
        ax2.text(v + 20, i, f"{v} ({v//10}/class)", va="center", fontsize=9.5, fontweight="bold")
    ax2.set_xlim(0, 1650)
    ax2.grid(axis="x", alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig03_dataset_splitting.png"), dpi=200)
    plt.close()


def fig04_preprocessing_flowchart():
    fig, ax = plt.subplots(figsize=(13, 4.2))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title("Data Preprocessing Pipeline Flowchart", fontsize=13, fontweight="bold", pad=10)

    steps = [
        ("Raw JPG Images\n(10 Tomato Classes,\n256x256x3)", "#ecfdf5", "#047857"),
        ("Image Loading &\nIntegrity Check\n(cv2.imread)", "#eff6ff", "#1d4ed8"),
        ("BGR to RGB &\nResize\n(128x128 / 32x32)", "#eff6ff", "#1d4ed8"),
        ("Pixel Normalization\nX = X / 255.0\n([0.0, 1.0])", "#fef3c7", "#b45309"),
        ("Label Encoding\n(LabelEncoder:\n0 to 9)", "#fef3c7", "#b45309"),
        ("Stratified Split\n64% Train / 16% Val\n/ 20% Test", "#f3e8ff", "#7e22ce"),
    ]
    xs = np.linspace(0.3, 10.6, len(steps))
    w, h, y = 1.85, 1.6, 1.4
    for i, (txt, fc, ec) in enumerate(steps):
        draw_box(ax, xs[i], y, w, h, txt, fc=fc, ec=ec, fontsize=8.5, bold=True)
        if i < len(steps) - 1:
            draw_arrow(ax, xs[i] + w, y + h / 2, xs[i + 1], y + h / 2)

    draw_box(ax, 9.7, 0.25, 2.9, 0.75, "Train Only: Random Horizontal Flip\n& Tensor Conversion (NCHW / Flat)", fc="#fee2e2", ec="#b91c1c", fontsize=8)
    draw_arrow(ax, xs[-1] + w / 2, y, 11.15, 1.0)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig04_preprocessing_flowchart.png"), dpi=200)
    plt.close()


def fig05_system_architecture():
    fig, ax = plt.subplots(figsize=(13, 4.8))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 4.8)
    ax.axis("off")
    ax.set_title("System Architecture: Tomato Leaf Disease Detection Web Application", fontsize=13, fontweight="bold")

    draw_box(ax, 0.3, 2.0, 2.1, 1.5, "User / Browser\n(HTML5/CSS3/JS)\nDrag & Drop Upload\nBase64 Encode", "#ecfdf5", "#047857", 8.5, True)
    draw_box(ax, 3.0, 2.0, 2.3, 1.5, "HTTP Backend\n(app.py)\nThreadingHTTPServer\nGET / & POST /predict", "#eff6ff", "#1d4ed8", 8.5, True)
    draw_box(ax, 5.9, 2.0, 2.2, 1.5, "Preprocessing\nBase64 Decode\ncv2.imdecode\nRGB + Resize 128x128\nNormalize / 255", "#fef3c7", "#b45309", 8.5, True)
    draw_box(ax, 8.7, 2.0, 2.1, 1.5, "Trained Model\nPlantDiseaseCNN\n(plant_disease_cnn.pth)\nSoftmax Output", "#f3e8ff", "#7e22ce", 8.5, True)
    draw_box(ax, 11.3, 2.0, 1.45, 1.5, "JSON & UI\nDisease Name\nConfidence %\nTop-3 Bars", "#fee2e2", "#b91c1c", 8.5, True)

    draw_arrow(ax, 2.4, 2.9, 3.0, 2.9)
    draw_arrow(ax, 5.3, 2.75, 5.9, 2.75)
    draw_arrow(ax, 8.1, 2.75, 8.7, 2.75)
    draw_arrow(ax, 10.8, 2.75, 11.3, 2.75)
    draw_arrow(ax, 12.0, 2.0, 1.35, 0.9, "#047857")
    draw_box(ax, 3.5, 0.35, 6.2, 0.75, "label_encoder.pkl maps predicted index (0-9) to Tomato class name & Healthy/Diseased status", "#f8fafc", "#475569", 8.5)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig05_system_architecture.png"), dpi=200)
    plt.close()


def fig06_methodology_flowchart():
    fig, ax = plt.subplots(figsize=(12, 6.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("End-to-End Project Methodology Workflow", fontsize=13, fontweight="bold")

    top = [
        ("1. PlantVillage\nDataset Collection\n(54,304 -> 18,160 Tomato)", "#ecfdf5", "#047857"),
        ("2. Data Cleaning\n(Corrupt, Format,\nDuplicate Checks)", "#eff6ff", "#1d4ed8"),
        ("3. Preprocessing\n(Resize, Normalize,\nLabel Encoding)", "#eff6ff", "#1d4ed8"),
        ("4. Stratified Split\n(64% Train / 16% Val\n/ 20% Test)", "#fef3c7", "#b45309"),
    ]
    bot = [
        ("8. Web & CLI\nIntegration\n(app.py, predict.py)", "#fee2e2", "#b91c1c"),
        ("7. Saved Artifacts\n(.pth Weights &\nlabel_encoder.pkl)", "#f3e8ff", "#7e22ce"),
        ("6. Held-Out Test\nEvaluation (Acc, P,\nR, F1, Confusion Mat)", "#f3e8ff", "#7e22ce"),
        ("5. Model Training &\nParam Experiments\n(MLP & 5-Block CNN)", "#fef3c7", "#b45309"),
    ]
    xs = [0.4, 3.3, 6.2, 9.1]
    for i, (t, fc, ec) in enumerate(top):
        draw_box(ax, xs[i], 3.8, 2.4, 1.5, t, fc, ec, 8.5, True)
        if i < 3:
            draw_arrow(ax, xs[i] + 2.4, 4.55, xs[i + 1], 4.55)
    draw_arrow(ax, xs[3] + 1.2, 3.8, xs[3] + 1.2, 2.3)
    for i, (t, fc, ec) in enumerate(bot):
        draw_box(ax, xs[i], 0.8, 2.4, 1.5, t, fc, ec, 8.5, True)
        if i > 0:
            draw_arrow(ax, xs[i], 1.55, xs[i - 1] + 2.4, 1.55)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig06_methodology_flowchart.png"), dpi=200)
    plt.close()


def fig07_mlp_architecture():
    fig, ax = plt.subplots(figsize=(12, 5.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    ax.set_title("ANN / Multilayer Perceptron (MLP) Baseline Architecture (EXP-ARCH4: 512-256-128)", fontsize=12.5, fontweight="bold")

    layers = [
        ("Input Layer\nFlattened RGB\n(32x32x3)\n3,072 neurons", 1.2, 6, "#ecfdf5", "#047857"),
        ("Hidden Layer 1\nLinear + BN +\nReLU + Drop(0.3)\n512 neurons", 3.8, 5, "#eff6ff", "#1d4ed8"),
        ("Hidden Layer 2\nLinear + BN +\nReLU + Drop(0.3)\n256 neurons", 6.4, 4, "#eff6ff", "#1d4ed8"),
        ("Hidden Layer 3\nLinear + BN +\nReLU + Drop(0.3)\n128 neurons", 8.8, 3, "#fef3c7", "#b45309"),
        ("Output Layer\nLinear + Softmax\n10 Tomato\nClasses", 10.9, 4, "#f3e8ff", "#7e22ce"),
    ]
    coords = []
    for label, x, n_nodes, fc, ec in layers:
        ys = np.linspace(1.6, 4.4, n_nodes)
        pts = []
        for y in ys:
            circ = patches.Circle((x, y), 0.17, facecolor=fc, edgecolor=ec, lw=1.6, zorder=3)
            ax.add_patch(circ)
            pts.append((x, y))
        coords.append(pts)
        ax.text(x, 0.7, label, ha="center", va="center", fontsize=8.5, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.3", facecolor=fc, edgecolor=ec, alpha=0.8))

    for i in range(len(coords) - 1):
        for (x1, y1) in coords[i]:
            for (x2, y2) in coords[i + 1]:
                ax.plot([x1, x2], [y1, y2], color="#94a3b8", lw=0.7, alpha=0.6, zorder=1)

    ax.text(6.0, 5.15, "Total Trainable Parameters: 1,740,682 (Representative neurons shown per layer)",
            ha="center", fontsize=9.5, style="italic", color="#334155")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig07_mlp_architecture.png"), dpi=200)
    plt.close()


def fig08_cnn_architecture():
    fig, ax = plt.subplots(figsize=(13.5, 4.6))
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    ax.set_title("Primary Deep Learning Model: PlantDiseaseCNN Architecture (1,333,834 Trainable Parameters)", fontsize=12.5, fontweight="bold")

    blocks = [
        ("Input\n3x128x128\nRGB Leaf", "#ecfdf5", "#047857"),
        ("Conv Block 1\nConv2d(3->32, 3x3)\nReLU + BN2d\nMaxPool(2) + Drop(0.25)\n-> 32x64x64", "#eff6ff", "#1d4ed8"),
        ("Conv Block 2\n2x Conv2d(64, 3x3)\nReLU + BN2d\nMaxPool(2) + Drop(0.25)\n-> 64x32x32", "#eff6ff", "#1d4ed8"),
        ("Conv Block 3\n2x Conv2d(128, 3x3)\nReLU + BN2d\nMaxPool(2) + Drop(0.25)\nAdaptivePool -> 128x4x4", "#dbeafe", "#1e40af"),
        ("Flatten &\nDense Hidden\n2,048 -> 512\nReLU + BN1d\nDropout(0.5)", "#fef3c7", "#b45309"),
        ("Output Layer\nLinear(512->10)\nSoftmax\n10 Tomato Classes", "#f3e8ff", "#7e22ce"),
    ]
    xs = np.linspace(0.25, 11.2, len(blocks))
    w, h, y = 1.9, 2.3, 1.2
    for i, (txt, fc, ec) in enumerate(blocks):
        draw_box(ax, xs[i], y, w, h, txt, fc, ec, fontsize=8.2, bold=True)
        if i < len(blocks) - 1:
            draw_arrow(ax, xs[i] + w, y + h / 2, xs[i + 1], y + h / 2)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig08_cnn_architecture.png"), dpi=200)
    plt.close()


def fig09_activation_functions():
    x = np.linspace(-5, 5, 400)
    relu = np.maximum(0, x)
    tanh = np.tanh(x)
    sigmoid = 1 / (1 + np.exp(-x))

    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
    plots = [
        (axes[0], relu, "ReLU: f(x) = max(0, x)", "#1b7a43"),
        (axes[1], tanh, "Tanh: f(x) = (e^x - e^-x)/(e^x + e^-x)", "#2563eb"),
        (axes[2], sigmoid, "Sigmoid: f(x) = 1 / (1 + e^-x)", "#b45309"),
    ]
    for ax, y, title, col in plots:
        ax.plot(x, y, color=col, lw=2.3)
        ax.axhline(0, color="#94a3b8", lw=0.8)
        ax.axvline(0, color="#94a3b8", lw=0.8)
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.set_xlabel("Input (z)")
        ax.set_ylabel("Activation f(z)")
        ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig09_activation_functions.png"), dpi=200)
    plt.close()


def fig10_backpropagation():
    fig, ax = plt.subplots(figsize=(12, 4.4))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 4.4)
    ax.axis("off")
    ax.set_title("Forward Propagation and Backpropagation Weight Update Cycle", fontsize=12.5, fontweight="bold")

    draw_box(ax, 0.4, 2.3, 2.2, 1.3, "1. Forward Pass\nz = Wx + b\na = Activation(z)", "#ecfdf5", "#047857", 8.8, True)
    draw_box(ax, 3.3, 2.3, 2.4, 1.3, "2. Loss Calculation\nCross-Entropy Loss\nL = -sum(y * log(p))", "#eff6ff", "#1d4ed8", 8.8, True)
    draw_box(ax, 6.4, 2.3, 2.5, 1.3, "3. Backward Pass\nChain Rule Gradients\ndL/dW = (dL/dz)*(dz/dW)", "#fef3c7", "#b45309", 8.8, True)
    draw_box(ax, 9.6, 2.3, 2.1, 1.3, "4. Adam Update\nW_new = W - lr * m / sqrt(v)", "#fee2e2", "#b91c1c", 8.5, True)

    draw_arrow(ax, 2.6, 2.95, 3.3, 2.95)
    draw_arrow(ax, 5.7, 2.95, 6.4, 2.95)
    draw_arrow(ax, 8.9, 2.95, 9.6, 2.95)
    draw_arrow(ax, 10.65, 2.3, 1.5, 1.2, "#475569")
    draw_box(ax, 3.5, 0.45, 5.2, 0.8, "Repeat across mini-batches (Batch Size = 32) over epochs to minimize validation loss", "#f8fafc", "#475569", 8.5)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig10_backpropagation_diagram.png"), dpi=200)
    plt.close()


def fig11_12_curves(mlp_hist):
    # Copy genuine CNN curves
    src_cnn_curves = os.path.join(OUT_DIR, "accuracy_loss_curves.png")
    if os.path.exists(src_cnn_curves):
        shutil.copyfile(src_cnn_curves, os.path.join(FIG_DIR, "fig11_cnn_training_curves.png"))

    epochs = range(1, len(mlp_hist["train_loss"]) + 1)
    # Loss graph
    plt.figure(figsize=(8, 4.6))
    plt.plot(epochs, mlp_hist["train_loss"], "b-o", markersize=4, label="Training Loss")
    plt.plot(epochs, mlp_hist["val_loss"], "r-s", markersize=4, label="Validation Loss")
    plt.title("ANN/MLP Baseline: Training vs. Validation Loss", fontsize=12, fontweight="bold")
    plt.xlabel("Epochs")
    plt.ylabel("Cross-Entropy Loss")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig12_mlp_loss_curve.png"), dpi=200)
    plt.close()

    # Accuracy graph
    plt.figure(figsize=(8, 4.6))
    plt.plot(epochs, [a * 100 for a in mlp_hist["train_acc"]], "b-o", markersize=4, label="Training Accuracy")
    plt.plot(epochs, [a * 100 for a in mlp_hist["val_acc"]], "r-s", markersize=4, label="Validation Accuracy")
    plt.title("ANN/MLP Baseline: Training vs. Validation Accuracy", fontsize=12, fontweight="bold")
    plt.xlabel("Epochs")
    plt.ylabel("Accuracy (%)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig13_mlp_accuracy_curve.png"), dpi=200)
    plt.close()


def plot_annotated_cm(csv_path, out_name, title):
    df = pd.read_csv(csv_path, index_col=0)
    labels = [c.replace("Tomato___", "").replace("_", " ") for c in df.columns]
    cm = df.values
    fig, ax = plt.subplots(figsize=(11, 9))
    im = ax.imshow(cm, interpolation="nearest", cmap="Blues")
    ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ticks = np.arange(len(labels))
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.set_xticklabels(labels, rotation=40, ha="right", fontsize=8.5)
    ax.set_yticklabels(labels, fontsize=8.5)
    thresh = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(
                j, i, str(cm[i, j]),
                ha="center", va="center",
                color="white" if cm[i, j] > thresh else "#0f172a",
                fontsize=8.5, fontweight="bold" if i == j else "normal",
            )
    ax.set_ylabel("Actual Class", fontsize=11, fontweight="bold")
    ax.set_xlabel("Predicted Class", fontsize=11, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, out_name), dpi=200)
    plt.close()


def fig14_hyperparameter_experiments():
    df = pd.read_csv(os.path.join(EXP_DIR, "experiment_results.csv"))
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5))
    fig.suptitle("ANN/MLP Hyperparameter Experimentation (Validation Set: 320 Images)", fontsize=14, fontweight="bold")

    groups = [
        (axes[0, 0], "Learning Rate", "learning_rate", "A. Effect of Learning Rate (128-64, ReLU, 20 Ep)"),
        (axes[0, 1], "Architecture", "neurons", "B. Effect of Hidden Layers & Neurons (ReLU, LR=0.001)"),
        (axes[1, 0], "Epochs", "epochs", "C. Effect of Number of Epochs (256-128-64, ReLU)"),
        (axes[1, 1], "Activation", "activation", "D. Effect of Activation Function (256-128-64, LR=0.001)"),
    ]
    for ax, grp, col, title in groups:
        sub = df[df["group"] == grp]
        x = np.arange(len(sub))
        b1 = ax.bar(x - 0.18, sub["train_accuracy"], width=0.35, label="Train Acc (%)", color="#93c5fd")
        b2 = ax.bar(x + 0.18, sub["val_accuracy"], width=0.35, label="Val Acc (%)", color="#1b7a43")
        ax.set_xticks(x)
        ax.set_xticklabels([str(v) for v in sub[col]], fontsize=9.5)
        ax.set_ylim(0, 112)
        ax.set_ylabel("Accuracy (%)")
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.legend(fontsize=8.5)
        ax.grid(axis="y", alpha=0.3)
        for b in b1:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f"{b.get_height():.1f}", ha="center", fontsize=7.5)
        for b in b2:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f"{b.get_height():.1f}", ha="center", fontsize=7.5, fontweight="bold")

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(os.path.join(FIG_DIR, "fig14_hyperparameter_experiments.png"), dpi=200)
    plt.close()


def fig15_model_comparison(comp):
    metrics = ["Test Accuracy", "Precision (W)", "Recall (W)", "F1-Score (W)"]
    cnn_vals = [
        comp["cnn"]["test_accuracy"],
        comp["cnn"]["precision_weighted"],
        comp["cnn"]["recall_weighted"],
        comp["cnn"]["f1_weighted"],
    ]
    mlp_vals = [
        comp["mlp"]["test_accuracy"],
        comp["mlp"]["precision_weighted"],
        comp["mlp"]["recall_weighted"],
        comp["mlp"]["f1_weighted"],
    ]
    x = np.arange(len(metrics))
    fig, ax = plt.subplots(figsize=(9, 4.8))
    b1 = ax.bar(x - 0.18, mlp_vals, width=0.35, label="Best ANN/MLP Baseline", color="#f59e0b")
    b2 = ax.bar(x + 0.18, cnn_vals, width=0.35, label="PlantDiseaseCNN (5-Block CNN)", color="#1b7a43")
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=10.5)
    ax.set_ylim(0, 105)
    ax.set_ylabel("Score (%)")
    ax.set_title("Model Performance Comparison on Held-Out Test Set (400 Images)", fontsize=12.5, fontweight="bold")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    for b in list(b1) + list(b2):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f"{b.get_height():.2f}%", ha="center", fontsize=8.5, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig15_model_comparison.png"), dpi=200)
    plt.close()


def fig16_sample_predictions():
    with open(os.path.join(EXP_DIR, "cnn_sample_predictions.json")) as f:
        samples = json.load(f)
    show = samples[:4] + samples[-4:]
    fig, axes = plt.subplots(2, 4, figsize=(14, 7.2))
    fig.suptitle("Sample Test Predictions (Top Row: Correct | Bottom Row: Misclassified)", fontsize=13.5, fontweight="bold", y=0.98)
    for ax, s in zip(axes.flat, show):
        img = cv2.cvtColor(cv2.imread(s["path"]), cv2.COLOR_BGR2RGB)
        ax.imshow(img)
        act = s["actual"].replace("Tomato___", "").replace("_", " ")
        pred = s["predicted"].replace("Tomato___", "").replace("_", " ")
        col = "#15803d" if s["correct"] else "#b91c1c"
        status = "CORRECT" if s["correct"] else "MISCLASSIFIED"
        ax.set_title(f"[{status}]\nActual: {act[:22]}\nPred: {pred[:22]} ({s['confidence']}%)", fontsize=8.2, color=col, fontweight="bold")
        ax.axis("off")
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(os.path.join(FIG_DIR, "fig16_sample_predictions.png"), dpi=200)
    plt.close()


def fig17_use_case_and_activity():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2))
    # Use Case Diagram
    ax1.set_xlim(0, 6.5)
    ax1.set_ylim(0, 5.5)
    ax1.axis("off")
    ax1.set_title("Use Case Diagram", fontsize=12, fontweight="bold")
    rect = patches.Rectangle((1.8, 0.4), 4.3, 4.7, fill=False, edgecolor="#334155", lw=1.6)
    ax1.add_patch(rect)
    ax1.text(3.95, 4.85, "Tomato Disease Detector System", ha="center", fontsize=9.5, fontweight="bold")
    # Actor
    ax1.add_patch(patches.Circle((0.7, 3.3), 0.25, fill=False, lw=1.6, edgecolor="#0f172a"))
    ax1.plot([0.7, 0.7], [3.05, 2.2], color="#0f172a", lw=1.6)
    ax1.plot([0.35, 1.05], [2.75, 2.75], color="#0f172a", lw=1.6)
    ax1.plot([0.7, 0.45], [2.2, 1.7], color="#0f172a", lw=1.6)
    ax1.plot([0.7, 0.95], [2.2, 1.7], color="#0f172a", lw=1.6)
    ax1.text(0.7, 1.4, "User /\nFarmer", ha="center", fontsize=9, fontweight="bold")

    ucs = [
        (3.95, 4.1, "Upload Leaf Image"),
        (3.95, 3.1, "Preview Uploaded Image"),
        (3.95, 2.1, "Run Disease Classification"),
        (3.95, 1.1, "View Disease Name & Top-3 Confidence"),
    ]
    for cx, cy, lbl in ucs:
        el = patches.Ellipse((cx, cy), 3.3, 0.65, facecolor="#eff6ff", edgecolor="#1d4ed8", lw=1.4)
        ax1.add_patch(el)
        ax1.text(cx, cy, lbl, ha="center", va="center", fontsize=8.5, fontweight="bold")
        ax1.plot([1.05, cx - 1.65], [2.7, cy], color="#475569", lw=1.1)

    # Activity Diagram
    ax2.set_xlim(0, 6.5)
    ax2.set_ylim(0, 5.5)
    ax2.axis("off")
    ax2.set_title("Activity Diagram (Inference Flow)", fontsize=12, fontweight="bold")
    acts = [
        (3.25, 4.75, "Start -> Open Web App (127.0.0.1:5000)"),
        (3.25, 3.85, "Select / Drag-and-Drop Leaf Photo"),
        (3.25, 2.95, "Validate & Preview Image; Click Predict"),
        (3.25, 2.05, "POST /predict -> Decode, Resize, Normalize"),
        (3.25, 1.15, "CNN Inference & Softmax Probabilities"),
        (3.25, 0.3, "Display Disease Badge, Name & Top-3 Bars"),
    ]
    for i, (cx, cy, lbl) in enumerate(acts):
        draw_box(ax2, 0.6, cy - 0.25, 5.3, 0.52, lbl, "#ecfdf5" if i in (0, 5) else "#eff6ff", "#047857" if i in (0, 5) else "#1d4ed8", 8.5, True)
        if i < len(acts) - 1:
            draw_arrow(ax2, 3.25, cy - 0.25, 3.25, acts[i + 1][1] + 0.27)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig17_use_case_activity.png"), dpi=200)
    plt.close()


def main():
    with open(os.path.join(EXP_DIR, "dataset_stats.json")) as f:
        stats = json.load(f)
    with open(os.path.join(EXP_DIR, "split_info.json")) as f:
        split_info = json.load(f)
    with open(os.path.join(EXP_DIR, "mlp_history.json")) as f:
        mlp_hist = json.load(f)
    with open(os.path.join(EXP_DIR, "cnn_vs_mlp_comparison.json")) as f:
        comp = json.load(f)

    fig01_sample_grid(stats)
    fig02_class_distribution(stats)
    fig03_dataset_splitting(split_info)
    fig04_preprocessing_flowchart()
    fig05_system_architecture()
    fig06_methodology_flowchart()
    fig07_mlp_architecture()
    fig08_cnn_architecture()
    fig09_activation_functions()
    fig10_backpropagation()
    fig11_12_curves(mlp_hist)
    plot_annotated_cm(os.path.join(EXP_DIR, "cnn_confusion_matrix.csv"), "fig13_cnn_confusion_matrix.png", "PlantDiseaseCNN Confusion Matrix (400 Held-Out Test Images, Acc = 85.75%)")
    plot_annotated_cm(os.path.join(EXP_DIR, "mlp_confusion_matrix.csv"), "fig13b_mlp_confusion_matrix.png", "ANN/MLP Baseline Confusion Matrix (400 Held-Out Test Images)")
    fig14_hyperparameter_experiments()
    fig15_model_comparison(comp)
    fig16_sample_predictions()
    fig17_use_case_and_activity()
    print("[DONE] Generated all figures in", FIG_DIR)


if __name__ == "__main__":
    main()
