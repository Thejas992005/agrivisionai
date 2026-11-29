import json
import os
import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Mm, Pt, RGBColor

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DOC_DIR = os.path.join(ROOT_DIR, "Project_Documentation")
EXP_DIR = os.path.join(DOC_DIR, "experimental_results")
FIG_DIR = os.path.join(DOC_DIR, "figures")
OUT_DOCX = os.path.join(DOC_DIR, "Performance_Metrics_and_Graphs.docx")


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=40, bottom=40, left=75, right=75):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_h1(doc, txt):
    h = doc.add_heading(txt, level=1)
    h.runs[0].font.name = "Times New Roman"
    h.runs[0].font.size = Pt(16)
    h.runs[0].font.bold = True
    h.runs[0].font.color.rgb = RGBColor(0x14, 0x53, 0x2D)
    return h


def add_h2(doc, txt):
    h = doc.add_heading(txt, level=2)
    h.runs[0].font.name = "Times New Roman"
    h.runs[0].font.size = Pt(14)
    h.runs[0].font.bold = True
    h.runs[0].font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    return h


def add_para(doc, text, bold_prefix=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(12)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p


def add_bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.4
    p.paragraph_format.space_after = Pt(4)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(12)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p


def add_table(doc, caption, headers, rows, col_widths):
    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_before = Pt(6)
    pc.paragraph_format.space_after = Pt(3)
    pc.paragraph_format.keep_with_next = True
    rc = pc.add_run(caption)
    rc.bold = True
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(10.5)

    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        set_cell_shading(cell, "14532D")
        set_cell_margins(cell, 45, 45, 70, 70)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(str(h))
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, row in enumerate(rows):
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            set_cell_shading(cell, bg)
            set_cell_margins(cell, 35, 35, 70, 70)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.5)

    for row_obj in tbl.rows:
        for j, w in enumerate(col_widths):
            row_obj.cells[j].width = Inches(w)
    doc.add_paragraph()


def add_figure(doc, img_path, caption, width_in=5.4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(img_path, width=Inches(width_in))

    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_after = Pt(8)
    rc = pc.add_run(caption)
    rc.italic = True
    rc.bold = True
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(10)


def main():
    with open(os.path.join(EXP_DIR, "cnn_vs_mlp_comparison.json")) as f:
        comp = json.load(f)
    df_cnn = pd.read_csv(os.path.join(EXP_DIR, "cnn_classification_report.csv"))
    df_mlp = pd.read_csv(os.path.join(EXP_DIR, "mlp_classification_report.csv"))

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.0)
    sec.left_margin = Inches(1.0)
    sec.right_margin = Inches(1.0)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)

    # Section 7: Performance Metrics
    add_h1(doc, "7. Performance Metrics")
    add_para(
        doc,
        "Both the primary PlantDiseaseCNN model and the best ANN/MLP baseline (EXP-ARCH4: 512-256-128, ReLU, lr=0.001) "
        "were evaluated on the strictly held-out test set of 400 Tomato leaf images (40 images per class across 10 classes). "
        "Classification quality was quantified using four standard metrics:",
    )
    add_bullet(doc, "Accuracy = (TP + TN) / (TP + TN + FP + FN) — overall ratio of correctly classified leaf images.", bold_prefix="Accuracy: ")
    add_bullet(doc, "Precision = TP / (TP + FP) — proportion of predicted disease instances that match the true class.", bold_prefix="Precision: ")
    add_bullet(doc, "Recall (Sensitivity) = TP / (TP + FN) — proportion of actual diseased leaves successfully detected.", bold_prefix="Recall: ")
    add_bullet(doc, "F1-Score = 2 x (Precision x Recall) / (Precision + Recall) — harmonic mean balancing Precision and Recall.", bold_prefix="F1-Score: ")

    add_h2(doc, "7.1 Overall Model Comparison")
    add_table(
        doc,
        "Table 7.1: Overall Test Performance Comparison (400 Held-Out Images)",
        ["Model", "Params", "Test Accuracy", "Precision (W)", "Recall (W)", "F1-Score (W)", "Inference (400 imgs)"],
        [
            [
                "PlantDiseaseCNN (5-Block CNN)",
                f"{comp['cnn']['total_trainable_params']:,}",
                f"{comp['cnn']['test_accuracy']:.2f}% (343/400)",
                f"{comp['cnn']['precision_weighted']:.2f}%",
                f"{comp['cnn']['recall_weighted']:.2f}%",
                f"{comp['cnn']['f1_weighted']:.2f}%",
                f"{comp['cnn']['inference_time_400_sec']:.3f}s",
            ],
            [
                "TomatoMLP Baseline (512-256-128)",
                f"{comp['mlp']['total_trainable_params']:,}",
                f"{comp['mlp']['test_accuracy']:.2f}% (240/400)",
                f"{comp['mlp']['precision_weighted']:.2f}%",
                f"{comp['mlp']['recall_weighted']:.2f}%",
                f"{comp['mlp']['f1_weighted']:.2f}%",
                f"{comp['mlp']['inference_time_400_sec']:.3f}s",
            ],
        ],
        col_widths=[1.75, 0.85, 1.0, 0.8, 0.7, 0.7, 0.6],
    )
    add_figure(
        doc,
        os.path.join(FIG_DIR, "fig15_model_comparison.png"),
        "Figure 7.1: Overall Performance Comparison — PlantDiseaseCNN vs. ANN/MLP Baseline",
        width_in=5.2,
    )

    add_h2(doc, "7.2 Class-Wise Classification Reports")
    cnn_rows = [
        [r["class"].replace("Tomato___", ""), f"{r['precision']:.4f}", f"{r['recall']:.4f}", f"{r['f1_score']:.4f}", int(r["support"])]
        for _, r in df_cnn.iterrows()
    ]
    add_table(
        doc,
        "Table 7.2: PlantDiseaseCNN Per-Class Classification Report (400 Held-Out Test Images)",
        ["Class Name", "Precision", "Recall", "F1-Score", "Support"],
        cnn_rows,
        col_widths=[2.7, 0.9, 0.9, 0.9, 0.9],
    )
    add_para(
        doc,
        "PlantDiseaseCNN achieves top performance on Tomato_Yellow_Leaf_Curl_Virus (F1 = 0.9630, Recall = 97.50%), "
        "healthy leaves (F1 = 0.9620, Precision = 97.44%), and Tomato_mosaic_virus (F1 = 0.9524, Recall = 100.00%). "
        "The lowest recall occurred on Early_blight (Recall = 0.4500, F1 = 0.5902), where 18/40 samples were correctly "
        "classified and the remaining errors overlapped primarily with Spider_mites (7 cases) and Target_Spot (6 cases).",
    )

    mlp_rows = [
        [r["class"].replace("Tomato___", ""), f"{r['precision']:.4f}", f"{r['recall']:.4f}", f"{r['f1_score']:.4f}", int(r["support"])]
        for _, r in df_mlp.iterrows()
    ]
    add_table(
        doc,
        "Table 7.3: ANN/MLP Baseline (EXP-ARCH4) Per-Class Classification Report (400 Held-Out Test Images)",
        ["Class Name", "Precision", "Recall", "F1-Score", "Support"],
        mlp_rows,
        col_widths=[2.7, 0.9, 0.9, 0.9, 0.9],
    )

    # Section 8: Graphs
    doc.add_page_break()
    add_h1(doc, "8. Graphs and Visualizations")

    add_h2(doc, "8.1 Training vs. Validation Loss and Accuracy vs. Epochs")
    add_para(
        doc,
        "Figure 8.1 illustrates PlantDiseaseCNN convergence over 15 epochs: accuracy rises steadily from ~36–38% to "
        "85.75% while both training and validation loss decrease smoothly toward ~0.5. Figures 8.2 and 8.3 show the "
        "ANN/MLP baseline (EXP-ARCH4) over 20 epochs, where training accuracy reaches 94.14% (loss 0.1744) while "
        "validation accuracy plateaus at 60.94% (loss 1.3565), reflecting the spatial limitation of flattened pixel inputs.",
    )
    add_figure(
        doc,
        os.path.join(FIG_DIR, "fig11_cnn_training_curves.png"),
        "Figure 8.1: PlantDiseaseCNN Accuracy vs. Epochs and Training vs. Validation Loss (15 Epochs)",
        width_in=5.8,
    )
    add_figure(
        doc,
        os.path.join(FIG_DIR, "fig12_mlp_loss_curve.png"),
        "Figure 8.2: ANN/MLP Baseline (EXP-ARCH4) Training vs. Validation Loss Curve",
        width_in=5.0,
    )
    add_figure(
        doc,
        os.path.join(FIG_DIR, "fig13_mlp_accuracy_curve.png"),
        "Figure 8.3: ANN/MLP Baseline (EXP-ARCH4) Accuracy vs. Epochs Curve",
        width_in=5.0,
    )

    add_h2(doc, "8.2 Confusion Matrices")
    add_para(
        doc,
        "Figures 8.4 and 8.5 present the annotated 10x10 confusion matrices on the 400 held-out test images (40 images per "
        "class). Strong diagonal counts in Figure 8.4 confirm accurate separation across Bacterial_spot (36/40), "
        "Spider_mites (38/40), Target_Spot (36/40), Yellow_Leaf_Curl_Virus (39/40), Mosaic_virus (40/40), and healthy (38/40).",
    )
    add_figure(
        doc,
        os.path.join(FIG_DIR, "fig13_cnn_confusion_matrix.png"),
        "Figure 8.4: PlantDiseaseCNN Annotated Confusion Matrix (Test Accuracy = 85.75%)",
        width_in=5.4,
    )
    add_figure(
        doc,
        os.path.join(FIG_DIR, "fig13b_mlp_confusion_matrix.png"),
        "Figure 8.5: ANN/MLP Baseline Annotated Confusion Matrix (Test Accuracy = 60.00%)",
        width_in=5.4,
    )

    doc.save(OUT_DOCX)
    print("[DONE] Created", OUT_DOCX)


if __name__ == "__main__":
    main()
