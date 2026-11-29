import os
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Mm, Pt, RGBColor

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DOC_DIR = os.path.join(ROOT_DIR, "Project_Documentation")
FIG_DIR = os.path.join(DOC_DIR, "figures")
OUT_DOCX = os.path.join(DOC_DIR, "Training_and_Validation_Results.docx")


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=45, bottom=45, left=80, right=80):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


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
        set_cell_margins(cell, 50, 50, 75, 75)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(str(h))
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, row in enumerate(rows):
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            set_cell_shading(cell, bg)
            set_cell_margins(cell, 40, 40, 75, 75)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)
            if i == len(rows) - 1:
                r.bold = True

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

    h1 = doc.add_heading("6. Training and Validation Results", level=1)
    h1.runs[0].font.name = "Times New Roman"
    h1.runs[0].font.size = Pt(16)
    h1.runs[0].font.bold = True
    h1.runs[0].font.color.rgb = RGBColor(0x14, 0x53, 0x2D)

    def add_h2(txt):
        h = doc.add_heading(txt, level=2)
        h.runs[0].font.name = "Times New Roman"
        h.runs[0].font.size = Pt(14)
        h.runs[0].font.bold = True
        h.runs[0].font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    add_h2("6.1 Dataset Partitioning")
    add_para(
        doc,
        "From the curated 2,000-image Tomato leaf subset (200 images per class across 10 PlantVillage Tomato classes), "
        "400 images (20%, 40 per class) were held out strictly for final testing. For ANN/MLP training and hyperparameter "
        "validation, the remaining 1,600 images were divided via stratified splitting (random_state=42) into 1,280 "
        "training images (64%) and 320 validation images (16%) to prevent data leakage.",
    )

    add_h2("6.2 Primary Model Training (PlantDiseaseCNN)")
    add_bullet(
        doc,
        "5 convolutional layers (32 -> 64 -> 64 -> 128 -> 128 filters) + Dense(512) + Dense(10), 128x128x3 RGB input, "
        "Adam optimizer (lr = 0.001), CrossEntropyLoss, batch size 32, trained for 15 epochs (1,333,834 trainable parameters).",
        bold_prefix="Configuration: ",
    )
    add_bullet(
        doc,
        "At Epoch 1, training accuracy started at ~36% (loss ~2.3) and validation accuracy at ~38% (loss ~2.15). Across "
        "15 epochs, accuracy increased steadily while both training and validation loss decreased smoothly toward ~0.5, "
        "achieving 85.75% accuracy (343/400 correct) on the held-out test set without severe divergence.",
        bold_prefix="Convergence Behavior: ",
    )
    add_figure(
        doc,
        os.path.join(FIG_DIR, "fig11_cnn_training_curves.png"),
        "Figure 6.1: PlantDiseaseCNN Training vs. Validation Accuracy and Loss (15 Epochs)",
        width_in=5.8,
    )

    add_h2("6.3 ANN/MLP Baseline Training (TomatoMLP – Best Config EXP-ARCH4)")
    add_bullet(
        doc,
        "3,072 flattened RGB inputs (32x32x3) -> 512 -> 256 -> 128 -> 10 with BatchNorm1d, ReLU activation, Dropout (0.3), "
        "He Normal weight initialization, Adam (lr = 0.001), CrossEntropyLoss, trained for 20 epochs (29.70 s on CPU; 1,740,682 parameters).",
        bold_prefix="Configuration: ",
    )
    add_table(
        doc,
        "Table 6.1: ANN/MLP Baseline (EXP-ARCH4) Epoch-by-Epoch Training and Validation Progression",
        ["Epoch", "Training Loss", "Training Accuracy", "Validation Loss", "Validation Accuracy"],
        [
            ["1", "2.1716", "27.97%", "1.8090", "38.44%"],
            ["5", "0.9792", "67.19%", "1.2633", "59.38%"],
            ["10", "0.4625", "85.55%", "1.3396", "57.19%"],
            ["14", "0.2664", "92.81%", "1.3750", "60.00%"],
            ["20 (Final)", "0.1744", "94.14%", "1.3565", "60.94%"],
        ],
        col_widths=[1.1, 1.3, 1.35, 1.3, 1.35],
    )
    add_figure(
        doc,
        os.path.join(FIG_DIR, "fig12_mlp_loss_curve.png"),
        "Figure 6.2: ANN/MLP Baseline (EXP-ARCH4) Training vs. Validation Loss Curve",
        width_in=5.0,
    )
    add_figure(
        doc,
        os.path.join(FIG_DIR, "fig13_mlp_accuracy_curve.png"),
        "Figure 6.3: ANN/MLP Baseline (EXP-ARCH4) Training vs. Validation Accuracy Curve",
        width_in=5.0,
    )

    add_h2("6.4 Key Training and Validation Observations")
    add_bullet(
        doc,
        "The MLP memorized training pixel intensities rapidly (94.14% training accuracy vs. 60.94% validation accuracy and "
        "60.00% held-out test accuracy) because flattening discards 2D spatial neighborhood structure.",
        bold_prefix="Generalization Gap in MLP: ",
    )
    add_bullet(
        doc,
        "In experiment EXP-EP3 (30 epochs on the 256-128-64 MLP), training accuracy rose to 95.00% while validation "
        "accuracy dropped to 34.69% (val loss = 3.3903), demonstrating classic overfitting beyond 20 epochs.",
        bold_prefix="Effect of Excessive Epochs: ",
    )
    add_bullet(
        doc,
        "Using 3x3 spatial convolutions, BatchNorm2d, Dropout2d (0.25), and random horizontal flip augmentation enabled "
        "PlantDiseaseCNN to achieve 85.75% test accuracy (+25.75 percentage points higher than the best MLP) with fewer "
        "trainable parameters (1,333,834 vs. 1,740,682).",
        bold_prefix="CNN Spatial Advantage: ",
    )

    doc.save(OUT_DOCX)
    print("[DONE] Created", OUT_DOCX)


if __name__ == "__main__":
    main()
