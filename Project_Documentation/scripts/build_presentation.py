import json
import os
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DOC_DIR = os.path.join(ROOT_DIR, "Project_Documentation")
EXP_DIR = os.path.join(DOC_DIR, "experimental_results")
FIG_DIR = os.path.join(DOC_DIR, "figures")
SHOT_DIR = os.path.join(DOC_DIR, "screenshots")
OUT_PPTX = os.path.join(DOC_DIR, "Plant_Disease_Classification_Presentation.pptx")

GREEN_DARK = RGBColor(0x14, 0x53, 0x2D)
GREEN_ACCENT = RGBColor(0x1B, 0x7A, 0x43)
BLUE_DARK = RGBColor(0x1E, 0x3A, 0x8A)
SLATE = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
LIGHT_BG = RGBColor(0xF3, 0xF7, 0xF4)


def add_header(slide, title_text, slide_num):
    # Top accent bar
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.9))
    bar.fill.solid()
    bar.fill.fore_color.rgb = GREEN_DARK
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.15), Inches(11.5), Inches(0.65))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Footer
    fb = slide.shapes.add_textbox(Inches(0.5), Inches(7.1), Inches(12.3), Inches(0.35))
    fp = fb.text_frame.paragraphs[0]
    fp.text = f"AIC205A – Machine Learning-II | Plant Disease Detection (RUAS)          Slide {slide_num} / 15"
    fp.font.size = Pt(10.5)
    fp.font.color.rgb = MUTED


def add_bullets(slide, items, left=0.6, top=1.2, width=12.0, height=5.5, font_size=16):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        if isinstance(item, tuple):
            r1 = p.add_run()
            r1.text = "• " + item[0]
            r1.font.bold = True
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = GREEN_DARK
            r2 = p.add_run()
            r2.text = item[1]
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = SLATE
        else:
            p.text = "• " + item
            p.font.size = Pt(font_size)
            p.font.color.rgb = SLATE


def add_table_slide(slide, headers, rows, left=0.5, top=1.3, width=12.3, height=5.0, font_size=11):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table
    for j, h in enumerate(headers):
        c = tbl.cell(0, j)
        c.fill.solid()
        c.fill.fore_color.rgb = GREEN_DARK
        p = c.text_frame.paragraphs[0]
        p.text = str(h)
        p.font.bold = True
        p.font.size = Pt(font_size)
        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = tbl.cell(i + 1, j)
            c.fill.solid()
            c.fill.fore_color.rgb = RGBColor(0xF8, 0xFA, 0xFC) if i % 2 == 1 else RGBColor(0xFF, 0xFF, 0xFF)
            p = c.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.size = Pt(font_size)
            p.font.color.rgb = SLATE


def build_pptx():
    with open(os.path.join(EXP_DIR, "dataset_stats.json")) as f:
        stats = json.load(f)
    with open(os.path.join(EXP_DIR, "cnn_vs_mlp_comparison.json")) as f:
        comp = json.load(f)
    df_exp = pd.read_csv(os.path.join(EXP_DIR, "experiment_results.csv"))

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Title Slide
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = LIGHT_BG
    bg.line.fill.background()

    accent = s1.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.45), Inches(7.5))
    accent.fill.solid()
    accent.fill.fore_color.rgb = GREEN_DARK
    accent.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(1.0), Inches(1.2), Inches(11.5), Inches(5.4))
    tf = tb.text_frame
    tf.word_wrap = True
    lines = [
        ("RAMAIAH UNIVERSITY OF APPLIED SCIENCES", 16, True, GREEN_ACCENT),
        ("Faculty of Engineering & Technology | Department of CSE (B.Tech. AI & ML)", 14, False, MUTED),
        ("\nPLANT DISEASE DETECTION AND CLASSIFICATION USING NEURAL NETWORKS", 30, True, GREEN_DARK),
        ("Tomato Leaf Disease Detector (AIC205A – Machine Learning-II Mini Project)", 18, True, BLUE_DARK),
        ("\nSubmitted By: [Enter Student Name]   |   Reg. No.: [Enter Registration Number]", 15, False, SLATE),
        ("Course Leader: Dr. Swetha K B   |   5th Semester (Batch 2024)", 15, False, SLATE),
    ]
    for idx, (txt, sz, bld, col) in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = txt
        p.font.size = Pt(sz)
        p.font.bold = bld
        p.font.color.rgb = col
        p.space_after = Pt(10)

    # Slide 2: Introduction & Motivation
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "1. Introduction & Motivation", 2)
    add_bullets(s2, [
        ("Agricultural Impact: ", "Tomato is a globally vital crop, yet foliar diseases (blights, leaf mold, spots, viruses, mites) cause severe yield and quality losses."),
        ("Limitations of Manual Diagnosis: ", "Human visual scouting is time-consuming, subjective, prone to confusion across overlapping symptoms, and scarce in rural areas."),
        ("Role of Neural Networks: ", "Artificial Neural Networks (ANN/MLP) and Convolutional Neural Networks (CNNs) automatically learn visual leaf patterns from RGB images."),
        ("Early Intervention: ", "Rapid preliminary classification supports timely crop protection and reduces indiscriminate chemical usage."),
    ], font_size=18)

    # Slide 3: Problem Statement
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "2. Problem Statement", 3)
    add_bullets(s3, [
        ("Core Challenge: ", "Distinguishing healthy tomato leaves from 9 visually similar tomato diseases accurately using standard RGB leaf photographs."),
        ("Engineering Goal: ", "Build a reproducible PyTorch preprocessing, training, and evaluation pipeline on CPU hardware without data leakage."),
        ("Comparative Requirement: ", "Benchmark an ANN/MLP baseline against a spatial CNN (PlantDiseaseCNN) on identical held-out test partitions."),
        ("Deployment Goal: ", "Provide an interactive web application (http://127.0.0.1:5000) where users upload a leaf image and immediately obtain the disease name and confidence."),
    ], font_size=18)

    # Slide 4: Project Objectives
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "3. Project Objectives", 4)
    add_bullets(s4, [
        "Audit and curate a class-balanced 10-class Tomato dataset (2,000 images) from PlantVillage (54,304 total images).",
        "Implement clean image preprocessing: integrity checks, RGB resizing, [0, 1] normalization, and LabelEncoder mapping.",
        "Maintain strict stratified partitions: 64% Training (1,280), 16% Validation (320), and 20% Held-Out Test (400).",
        "Conduct 13 hyperparameter experiments on learning rate, hidden neurons/layers, epochs, and activation functions.",
        "Compare ANN/MLP baseline vs. PlantDiseaseCNN using Accuracy, Precision, Recall, F1-Score, and Confusion Matrices.",
        "Deploy the trained model behind a local web UI (app.py) and desktop predictor (predict.py).",
    ], font_size=17)

    # Slide 5: Literature Survey
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "4. Literature Survey", 5)
    add_table_slide(
        s5,
        ["Author & Year", "Dataset", "Methodology", "Reported Result", "Key Limitation"],
        [
            ["Mohanty et al. (2016) [1]", "PlantVillage (54,306 imgs, 38 classes)", "AlexNet & GoogLeNet", "99.35% (GoogLeNet)", "Drops (~31.4%) on field backgrounds"],
            ["Ferentinos (2018) [2]", "87,848 imgs (25 plants, 58 classes)", "VGG, AlexNet, GoogleNet", "99.53% (VGG)", "High GPU compute & memory"],
            ["Too et al. (2019) [3]", "PlantVillage (54,305 imgs, 38 classes)", "Fine-tuned ResNet, DenseNet-121", "99.75% (DenseNet)", "Requires pretrained GPU backbone"],
            ["This Project (2026)", "PlantVillage Tomato (2,000 balanced)", "MLP Baseline vs. 5-Block CNN", "85.75% (CNN) / 60% (MLP)", "CPU subset (200/class); studio bg"],
        ],
        top=1.5, height=4.4, font_size=13,
    )

    # Slide 6: Dataset Description
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "5. Dataset Description (PlantVillage – Tomato Subset)", 6)
    add_bullets(s6, [
        ("Full Repository: ", f"{stats['full_plantvillage_images']:,} images across {stats['full_plantvillage_species']} crop species and {stats['full_plantvillage_classes']} classes."),
        ("Tomato Subset: ", f"{stats['tomato_total_images']:,} images across 10 classes ({stats['tomato_healthy_images']:,} healthy, {stats['tomato_diseased_images']:,} diseased)."),
        ("Curated Experimental Subset: ", "2,000 balanced images (200 per class, 256×256×3 RGB); verified 0 corrupt files and 0 duplicates."),
    ], left=0.5, top=1.1, width=5.3, height=5.5, font_size=15)
    s6.shapes.add_picture(os.path.join(FIG_DIR, "fig01_dataset_sample_grid.png"), Inches(5.9), Inches(1.2), width=Inches(7.0))

    # Slide 7: Data Preprocessing & Splitting
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "6. Data Preprocessing & Stratified Splitting", 7)
    s7.shapes.add_picture(os.path.join(FIG_DIR, "fig04_preprocessing_flowchart.png"), Inches(0.5), Inches(1.1), width=Inches(12.3))
    s7.shapes.add_picture(os.path.join(FIG_DIR, "fig03_dataset_splitting.png"), Inches(2.2), Inches(4.0), width=Inches(8.8))

    # Slide 8: System Architecture
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "7. System Architecture & Methodology", 8)
    s8.shapes.add_picture(os.path.join(FIG_DIR, "fig05_system_architecture.png"), Inches(0.5), Inches(1.2), width=Inches(12.3))
    add_bullets(s8, [
        ("Backend: ", "Python ThreadingHTTPServer (app.py) loading plant_disease_cnn.pth & label_encoder.pkl on startup."),
        ("Frontend: ", "HTML5/CSS3/JS drag-and-drop uploader sending Base64 JSON to POST /predict and rendering Top-3 probabilities."),
    ], left=0.6, top=5.3, width=12.0, height=1.6, font_size=15)

    # Slide 9: ANN/MLP Baseline Architecture
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "8. ANN / MLP Baseline Model Architecture", 9)
    s9.shapes.add_picture(os.path.join(FIG_DIR, "fig07_mlp_architecture.png"), Inches(0.6), Inches(1.1), width=Inches(8.2))
    add_bullets(s9, [
        ("Input: ", "3,072 flattened RGB features (32×32×3)."),
        ("Hidden Layers: ", "512 → 256 → 128 neurons with BatchNorm1d, ReLU, Dropout(0.3)."),
        ("Initialization: ", "He Normal (ReLU) / Xavier (Tanh, Sigmoid)."),
        ("Loss & Optimizer: ", "CrossEntropyLoss + Adam (lr=0.001)."),
        ("Parameters: ", "1,740,682 trainable weights."),
    ], left=9.0, top=1.3, width=4.0, height=5.2, font_size=14)

    # Slide 10: Primary CNN Architecture
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "9. Primary Deep Learning Model: PlantDiseaseCNN", 10)
    s10.shapes.add_picture(os.path.join(FIG_DIR, "fig08_cnn_architecture.png"), Inches(0.4), Inches(1.3), width=Inches(12.5))
    add_bullets(s10, [
        ("Feature Extractor: ", "3 Convolutional blocks (5 Conv2d layers: 32→64→64→128→128) + BatchNorm2d + MaxPool2d + Dropout2d(0.25)."),
        ("Classifier Head: ", "AdaptiveAvgPool2d(4×4) → Flatten(2,048) → Linear(512) + ReLU + BN1d + Dropout(0.5) → Linear(10)."),
        ("Efficiency: ", "1,333,834 trainable parameters (23.4% fewer than 512-256-128 MLP) with +25.75% higher test accuracy."),
    ], left=0.6, top=5.1, width=12.1, height=1.8, font_size=15)

    # Slide 11: Hyperparameter Experimentation
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "10. Hyperparameter Experimentation (13 MLP Runs)", 11)
    s11.shapes.add_picture(os.path.join(FIG_DIR, "fig14_hyperparameter_experiments.png"), Inches(0.4), Inches(1.05), width=Inches(8.4))
    add_bullets(s11, [
        ("Best Config (EXP-ARCH4): ", "512-256-128, ReLU, LR=0.001, 20 Epochs → 60.94% Val Acc (1.3565 Loss)."),
        ("Activation: ", "ReLU (50.94%) & Tanh (50.94%) beat Sigmoid (32.19%, vanishing gradient)."),
        ("Epochs: ", "30 epochs overfit (95.00% Train vs. 34.69% Val)."),
        ("LR: ", "0.0001 regularized better (54.37%) on 128-64."),
    ], left=9.0, top=1.4, width=4.0, height=5.2, font_size=14)

    # Slide 12: Training & Validation Curves
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "11. Training & Validation Accuracy and Loss Curves", 12)
    s12.shapes.add_picture(os.path.join(FIG_DIR, "fig11_cnn_training_curves.png"), Inches(0.5), Inches(1.15), width=Inches(12.3))
    add_bullets(s12, [
        "PlantDiseaseCNN converges smoothly across 15 epochs from ~38% to 85.75% validation/test accuracy with steady loss reduction.",
    ], left=0.6, top=5.9, width=12.1, height=0.9, font_size=15)

    # Slide 13: Confusion Matrix & Performance Metrics
    s13 = prs.slides.add_slide(blank)
    add_header(s13, "12. Confusion Matrix & Held-Out Test Evaluation (400 Images)", 13)
    s13.shapes.add_picture(os.path.join(FIG_DIR, "fig13_cnn_confusion_matrix.png"), Inches(0.4), Inches(1.05), width=Inches(6.8))
    s13.shapes.add_picture(os.path.join(FIG_DIR, "fig15_model_comparison.png"), Inches(7.3), Inches(1.3), width=Inches(5.7))
    add_bullets(s13, [
        ("CNN Test Accuracy: ", f"{comp['cnn']['test_accuracy']}% (343/400) | F1: {comp['cnn']['f1_weighted']}%"),
        ("MLP Test Accuracy: ", f"{comp['mlp']['test_accuracy']}% (240/400) | F1: {comp['mlp']['f1_weighted']}%"),
        ("Top Classes: ", "YLCV (0.963 F1), Healthy (0.962 F1), Mosaic Virus (0.952 F1)."),
    ], left=7.3, top=4.7, width=5.7, height=2.2, font_size=13.5)

    # Slide 14: Live Web Application Demonstration
    s14 = prs.slides.add_slide(blank)
    add_header(s14, "13. Working Web Application Demonstration (127.0.0.1:5000)", 14)
    s14.shapes.add_picture(os.path.join(SHOT_DIR, "03_healthy_prediction.png"), Inches(0.5), Inches(1.15), width=Inches(6.0))
    s14.shapes.add_picture(os.path.join(SHOT_DIR, "04_diseased_early_blight.png"), Inches(6.8), Inches(1.15), width=Inches(6.0))

    # Slide 15: Conclusion & Future Enhancements
    s15 = prs.slides.add_slide(blank)
    add_header(s15, "14. Conclusion & Future Enhancements", 15)
    add_bullets(s15, [
        ("Conclusion: ", "Successfully built and evaluated a 10-class Tomato Disease Classifier; PlantDiseaseCNN (85.75%) outperformed the tuned ANN/MLP baseline (60.00%) by +25.75% and runs live via app.py."),
        ("Limitation — Subset & Lab Background: ", "Trained on 200 images/class (of 18,160) on CPU; uniform lab backgrounds differ from cluttered field photos."),
        ("Future — Full Dataset & Transfer Learning: ", "Train on all 38 PlantVillage classes with MobileNetV2 / EfficientNet on GPU."),
        ("Future — Explainability & Mobile Deployment: ", "Integrate Grad-CAM lesion heatmaps and lightweight ONNX/TFLite mobile deployment for farmers."),
    ], font_size=17)

    prs.save(OUT_PPTX)
    print(f"[DONE] Presentation saved to {OUT_PPTX} | Slides: {len(prs.slides)}")


if __name__ == "__main__":
    build_pptx()
