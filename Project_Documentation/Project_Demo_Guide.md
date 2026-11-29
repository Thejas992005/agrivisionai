# Project Demonstration & Viva Guide

**Project:** Plant Disease Detection and Classification Using Neural Networks (Tomato Leaf Disease Detector)  
**Course:** AIC205A – Machine Learning-II | **Domain:** Agriculture (Problem No. 4)

---

## 1. Environment & Quick Verification

Open PowerShell inside the project folder:
```powershell
cd "c:\Users\physi\OneDrive\Desktop\new agrivision ai\plant-disease-detection"
python --version
```
Required installed libraries: `torch`, `torchvision`, `opencv-python`, `numpy`, `scikit-learn`, `matplotlib`, `pandas`, `seaborn`.

---

## 2. Live Web Application Demonstration (`app.py`)

1. Start the local HTTP inference server:
   ```powershell
   python app.py
   ```
   Expected console output:
   `Tomato Disease Detector running at http://127.0.0.1:5000`

2. Open **http://127.0.0.1:5000** in Chrome or Edge.
3. Upload a healthy leaf image from:
   `PlantVillage\color\Tomato___healthy\`
   - Click **Predict Disease** → Observe `HEALTHY` badge, `healthy` label, confidence score, and Top-3 bars.
4. Upload a diseased leaf image from:
   `PlantVillage\color\Tomato___Early_blight\` or `PlantVillage\color\Tomato___Tomato_Yellow_Leaf_Curl_Virus\`
   - Click **Predict Disease** → Observe `DISEASE DETECTED` badge, predicted disease name, confidence score, and Top-3 probability bars.
5. Press `Ctrl+C` in PowerShell when finished.

---

## 3. CLI / Desktop Prediction Demonstration (`predict.py`)

Run with a file-picker dialog:
```powershell
python predict.py
```
Or pass an image path directly:
```powershell
python predict.py "PlantVillage\color\Tomato___Early_blight\0012b9d2-2130-4a06-a834-b1f3af34f30e___RS_Erly.B 8389.JPG"
```

---

## 4. Reproducing Experiments & Regenerating Documentation

1. Re-run the dataset audit, CNN test evaluation, and 13 ANN/MLP hyperparameter experiments:
   ```powershell
   python Project_Documentation\scripts\run_experiments.py
   ```
2. Regenerate all 17+ figures:
   ```powershell
   python Project_Documentation\scripts\generate_figures.py
   ```
3. Regenerate the Word report, PDF, Viva PDF, and PowerPoint slides:
   ```powershell
   python Project_Documentation\scripts\build_report.py
   python Project_Documentation\scripts\build_viva.py
   python Project_Documentation\scripts\build_presentation.py
   ```

---

## 5. Key Talking Points for Viva
- **Why CNN over MLP?** Flattened RGB pixels (`3,072` features) lose 2D spatial neighborhood structure, yielding `60.00%` test accuracy (`EXP-ARCH4`), whereas `PlantDiseaseCNN` preserves spatial edges, spots, and lesions via `3×3` convolutions, reaching **`85.75%`** test accuracy on the same 400 held-out images.
- **Data Leakage Prevention:** `2,000` balanced Tomato images (`200/class`) were split into `1,600` train/val and `400` strictly held-out test (`random_state=42`, stratified). Hyperparameter experiments used only the `1,280` train / `320` val split.
- **Observations from Experiments:**
  - *Activation:* `ReLU` (`50.94%`, val loss `1.4674`) and `Tanh` (`50.94%`, val loss `1.7674`) clearly outperformed `Sigmoid` (`32.19%`) due to gradient saturation in `Sigmoid`.
  - *Epochs:* `20 epochs` (`50.94%`) outperformed `30 epochs` (`34.69%`, val loss `3.3903`) where overfitting degraded generalization.
  - *Hardest Class:* `Tomato___Early_blight` (`45%` recall on CNN) shows visual overlap with `Spider_mites` and `Target_Spot`.
