import base64
import json
import os
import pickle
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import cv2
import numpy as np
import torch
import torch.nn as nn

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "outputs")
HOST = "127.0.0.1"
PORT = 5000

with open(os.path.join(OUT_DIR, "label_encoder.pkl"), "rb") as f:
    LABEL_ENCODER = pickle.load(f)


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


class PlantDiseaseCNN(nn.Module):
    def __init__(self, n_classes, hidden_units=512):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.BatchNorm2d(32),
            nn.MaxPool2d(2),
            nn.Dropout2d(0.25),
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.BatchNorm2d(64),
            nn.Conv2d(64, 64, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.BatchNorm2d(64),
            nn.MaxPool2d(2),
            nn.Dropout2d(0.25),
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.BatchNorm2d(128),
            nn.Conv2d(128, 128, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.BatchNorm2d(128),
            nn.MaxPool2d(2),
            nn.Dropout2d(0.25),
            nn.AdaptiveAvgPool2d((4, 4)),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(128 * 4 * 4, hidden_units),
            nn.ReLU(inplace=True),
            nn.BatchNorm1d(hidden_units),
            nn.Dropout(0.5),
            nn.Linear(hidden_units, n_classes),
        )

    def forward(self, x):
        return self.classifier(self.features(x))


_state_dict = torch.load(
    os.path.join(OUT_DIR, "plant_disease_cnn.pth"), map_location="cpu"
)
if "features.13.weight" in _state_dict:
    IMG_SIZE = (128, 128)
    MODEL = PlantDiseaseCNN(len(LABEL_ENCODER.classes_))
else:
    IMG_SIZE = (64, 64)
    MODEL = FastTomatoCNN(len(LABEL_ENCODER.classes_))
MODEL.load_state_dict(_state_dict)
MODEL.eval()

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Tomato Leaf Disease Detector</title>
  <style>
    :root {
      --bg: #f3f7f4;
      --card: #ffffff;
      --primary: #1b7a43;
      --primary-dark: #145c32;
      --text: #1c2822;
      --muted: #5b6d63;
      --border: #d5e2da;
      --danger: #c0392b;
      --ok: #1b7a43;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      background: linear-gradient(135deg, #eaf4ed 0%, #f7faf8 100%);
      color: var(--text);
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 24px;
    }
    .card {
      background: var(--card);
      width: 100%;
      max-width: 560px;
      border-radius: 18px;
      box-shadow: 0 14px 40px rgba(20, 60, 35, 0.1);
      padding: 24px 28px;
      border: 1px solid var(--border);
    }
    h1 {
      font-size: 1.65rem;
      margin-bottom: 6px;
      color: var(--primary-dark);
    }
    .subtitle {
      color: var(--muted);
      font-size: 0.95rem;
      margin-bottom: 24px;
    }
    .drop-zone {
      display: block;
      width: 100%;
      border: 2px dashed #9ec2ab;
      border-radius: 14px;
      padding: 24px 18px;
      text-align: center;
      cursor: pointer;
      transition: background 0.2s, border-color 0.2s;
      background: #f9fcfa;
    }
    .drop-zone:hover, .drop-zone.dragover {
      background: #edf7f0;
      border-color: var(--primary);
    }
    .drop-zone input { display: none; }
    .drop-icon { font-size: 2.2rem; margin-bottom: 8px; }
    .drop-text { font-weight: 600; color: var(--primary-dark); }
    .drop-hint { font-size: 0.85rem; color: var(--muted); margin-top: 4px; }
    #preview-wrap {
      display: none;
      margin-top: 20px;
      text-align: center;
    }
    #preview-img {
      max-width: 100%;
      max-height: 200px;
      border-radius: 12px;
      border: 1px solid var(--border);
      object-fit: contain;
    }
    .btn {
      margin-top: 18px;
      width: 100%;
      padding: 13px;
      border: none;
      border-radius: 10px;
      background: var(--primary);
      color: #fff;
      font-size: 1rem;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.2s;
    }
    .btn:hover { background: var(--primary-dark); }
    .btn:disabled { background: #9ab9a7; cursor: not-allowed; }
    .result-box {
      display: none;
      margin-top: 22px;
      padding: 18px;
      border-radius: 12px;
      background: #f6faf7;
      border: 1px solid var(--border);
    }
    .badge {
      display: inline-block;
      font-size: 0.78rem;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 999px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      margin-bottom: 8px;
    }
    .badge.healthy { background: #dff4e6; color: var(--ok); }
    .badge.disease { background: #fde8e6; color: var(--danger); }
    .disease-title {
      font-size: 1.35rem;
      font-weight: 700;
      margin-bottom: 4px;
    }
    .confidence {
      font-size: 0.95rem;
      color: var(--muted);
      margin-bottom: 14px;
    }
    .top3-title {
      font-size: 0.85rem;
      font-weight: 600;
      color: var(--muted);
      margin-bottom: 8px;
    }
    .bar-row { margin-bottom: 8px; }
    .bar-label {
      display: flex;
      justify-content: space-between;
      font-size: 0.86rem;
      margin-bottom: 3px;
    }
    .bar-track {
      height: 8px;
      background: #e1ebe4;
      border-radius: 999px;
      overflow: hidden;
    }
    .bar-fill {
      height: 100%;
      background: var(--primary);
      border-radius: 999px;
    }
    .error {
      color: var(--danger);
      margin-top: 12px;
      font-size: 0.9rem;
      display: none;
    }
  </style>
</head>
<body>
  <div class="card">
    <h1>Tomato Leaf Disease Detector</h1>
    <p class="subtitle">Upload a tomato leaf photo to identify the disease using the trained CNN model.</p>

    <div class="drop-zone" id="drop-zone">
      <input type="file" id="file-input" accept="image/*" />
      <div class="drop-icon">🌿</div>
      <div class="drop-text">Click to upload or drag &amp; drop a leaf image</div>
      <div class="drop-hint">Supports JPG, JPEG, PNG</div>
    </div>

    <div id="preview-wrap">
      <img id="preview-img" alt="Leaf preview" />
    </div>

    <button class="btn" id="predict-btn" disabled>Predict Disease</button>
    <div class="error" id="error-msg"></div>

    <div class="result-box" id="result-box">
      <span class="badge" id="status-badge"></span>
      <div class="disease-title" id="disease-name"></div>
      <div class="confidence" id="confidence-text"></div>
      <div class="top3-title">Top Predictions</div>
      <div id="top3-list"></div>
    </div>
  </div>

  <script>
    const dropZone = document.getElementById("drop-zone");
    const fileInput = document.getElementById("file-input");
    const previewWrap = document.getElementById("preview-wrap");
    const previewImg = document.getElementById("preview-img");
    const predictBtn = document.getElementById("predict-btn");
    const resultBox = document.getElementById("result-box");
    const errorMsg = document.getElementById("error-msg");
    let currentDataUrl = null;

    function handleFile(file) {
      if (!file) return;
      errorMsg.style.display = "none";
      resultBox.style.display = "none";
      const reader = new FileReader();
      reader.onload = (e) => {
        currentDataUrl = e.target.result;
        previewImg.src = currentDataUrl;
        previewWrap.style.display = "block";
        predictBtn.disabled = false;
      };
      reader.readAsDataURL(file);
    }

    dropZone.addEventListener("click", () => fileInput.click());
    fileInput.addEventListener("change", (e) => handleFile(e.target.files[0]));
    dropZone.addEventListener("dragover", (e) => {
      e.preventDefault();
      dropZone.classList.add("dragover");
    });
    dropZone.addEventListener("dragleave", () => dropZone.classList.remove("dragover"));
    dropZone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropZone.classList.remove("dragover");
      handleFile(e.dataTransfer.files[0]);
    });

    predictBtn.addEventListener("click", async () => {
      if (!currentDataUrl) return;
      predictBtn.disabled = true;
      predictBtn.textContent = "Analyzing...";
      errorMsg.style.display = "none";
      try {
        const res = await fetch("/predict", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ image: currentDataUrl }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Prediction failed");

        const badge = document.getElementById("status-badge");
        badge.textContent = data.is_healthy ? "Healthy" : "Disease Detected";
        badge.className = "badge " + (data.is_healthy ? "healthy" : "disease");
        document.getElementById("disease-name").textContent = data.disease;
        document.getElementById("confidence-text").textContent =
          `Confidence: ${data.confidence.toFixed(2)}%`;

        const list = document.getElementById("top3-list");
        list.innerHTML = data.top3
          .map(
            (item) => `
          <div class="bar-row">
            <div class="bar-label">
              <span>${item.name}</span>
              <span>${item.confidence.toFixed(1)}%</span>
            </div>
            <div class="bar-track">
              <div class="bar-fill" style="width: ${Math.min(100, item.confidence)}%"></div>
            </div>
          </div>`
          )
          .join("");
        resultBox.style.display = "block";
      } catch (err) {
        errorMsg.textContent = err.message;
        errorMsg.style.display = "block";
      } finally {
        predictBtn.disabled = false;
        predictBtn.textContent = "Predict Disease";
      }
    });
  </script>
</body>
</html>
"""


def format_label(raw):
    return raw.replace("Tomato___", "").replace("_", " ").strip()


class AppHandler(BaseHTTPRequestHandler):
    def _send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/predict":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            img_b64 = data["image"].split(",", 1)[-1]
            img_bytes = base64.b64decode(img_b64)
            arr = np.frombuffer(img_bytes, dtype=np.uint8)
            img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
            if img is None:
                self._send_json(400, {"error": "Invalid image file."})
                return

            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            resized = cv2.resize(img_rgb, IMG_SIZE).astype(np.float32) / 255.0
            tensor = torch.from_numpy(np.transpose(resized, (2, 0, 1))).unsqueeze(0)

            with torch.no_grad():
                probs = torch.softmax(MODEL(tensor), dim=1)[0].numpy()

            top_indices = probs.argsort()[::-1][:3]
            best_idx = int(top_indices[0])
            best_raw = LABEL_ENCODER.classes_[best_idx]
            result = {
                "disease": format_label(best_raw),
                "confidence": round(float(probs[best_idx]) * 100.0, 2),
                "is_healthy": "healthy" in best_raw.lower(),
                "top3": [
                    {
                        "name": format_label(LABEL_ENCODER.classes_[int(i)]),
                        "confidence": round(float(probs[int(i)]) * 100.0, 2),
                    }
                    for i in top_indices
                ],
            }
            self._send_json(200, result)
        except Exception as exc:
            self._send_json(500, {"error": str(exc)})

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), AppHandler)
    print(f"Tomato Disease Detector running at http://{HOST}:{PORT}", flush=True)
    server.serve_forever()
