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
OUT_DOCX = os.path.join(DOC_DIR, "MLP_ANN_Architecture_Diagram.docx")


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
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j in (0, 1) else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.5)
            if i == len(rows) - 1:
                r.bold = True

    for row_obj in tbl.rows:
        for j, w in enumerate(col_widths):
            row_obj.cells[j].width = Inches(w)
    doc.add_paragraph()


def add_figure(doc, img_path, caption, width_in=5.8):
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
    df_mlp = pd.read_csv(os.path.join(EXP_DIR, "mlp_architecture.csv"))
    df_cnn = pd.read_csv(os.path.join(EXP_DIR, "cnn_architecture.csv"))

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

    add_h1(doc, "4. MLP / ANN Architecture Diagram and Specifications")

    add_h2(doc, "4.1 ANN / Multilayer Perceptron (MLP) Baseline (TomatoMLP)")
    add_para(
        doc,
        "To benchmark standard feedforward Artificial Neural Networks on Tomato leaf disease classification, "
        "TomatoMLP processes flattened 32x32x3 RGB leaf images (3,072 input features) through three dense hidden "
        "layers (512 -> 256 -> 128 neurons in the best configuration EXP-ARCH4), each paired with 1D Batch "
        "Normalization, ReLU activation, and Dropout (0.3), before a 10-neuron output layer (1,740,682 trainable parameters).",
    )
    add_bullet(doc, "Input Layer: 3,072 features (flattened 32x32x3 normalized RGB pixels in [0.0, 1.0]).", bold_prefix="Input: ")
    add_bullet(doc, "Hidden Layers: 512, 256, and 128 neurons with ReLU activation and He Normal (kaiming_normal_) weight initialization.", bold_prefix="Hidden Layers: ")
    add_bullet(doc, "Output Layer: 10 logits trained with CrossEntropyLoss (Softmax probabilities at inference).", bold_prefix="Output: ")
    add_figure(
        doc,
        os.path.join(FIG_DIR, "fig07_mlp_architecture.png"),
        "Figure 4.1: ANN / Multilayer Perceptron (MLP) Baseline Architecture (EXP-ARCH4: 512-256-128)",
        width_in=6.0,
    )

    mlp_rows = [
        [r["layer"], r["type"], r["input_shape"], r["output_shape"], f"{int(r['trainable_params']):,}"]
        for _, r in df_mlp.iterrows()
    ]
    mlp_rows.append(["Total", "TomatoMLP (512-256-128)", "(3072,)", "(10,)", f"{comp['mlp']['total_trainable_params']:,}"])
    add_table(
        doc,
        "Table 4.1: ANN / MLP Baseline Layer-by-Layer Architecture and Parameters",
        ["Layer", "Layer Type", "Input Shape", "Output Shape", "Trainable Params"],
        mlp_rows,
        col_widths=[1.0, 1.4, 1.3, 1.3, 1.4],
    )

    doc.add_page_break()
    add_h2(doc, "4.2 Primary Deep Learning Architecture (PlantDiseaseCNN)")
    add_para(
        doc,
        "Unlike flattened MLPs, PlantDiseaseCNN preserves 2D spatial structure across 128x128x3 RGB images using "
        "three convolutional blocks (5 Conv2d layers: 32 -> 64 -> 64 -> 128 -> 128 filters with 3x3 kernels), "
        "BatchNorm2d, MaxPool2d, Dropout2d (0.25), AdaptiveAvgPool2d (4x4), and a dense classifier head "
        "(2,048 -> 512 -> 10) totaling 1,333,834 trainable parameters.",
    )
    add_figure(
        doc,
        os.path.join(FIG_DIR, "fig08_cnn_architecture.png"),
        "Figure 4.2: Primary Deep Learning Model — PlantDiseaseCNN Architecture (1,333,834 Parameters)",
        width_in=6.1,
    )

    cnn_rows = [
        [r["layer"], r["type"], r["input_shape"], r["output_shape"], f"{int(r['trainable_params']):,}"]
        for _, r in df_cnn.iterrows()
    ]
    cnn_rows.append(["Total", "PlantDiseaseCNN", "(3, 128, 128)", "(10,)", f"{comp['cnn']['total_trainable_params']:,}"])
    add_table(
        doc,
        "Table 4.2: PlantDiseaseCNN Layer-by-Layer Architecture and Parameters",
        ["Layer", "Layer Type", "Input Shape", "Output Shape", "Trainable Params"],
        cnn_rows,
        col_widths=[1.1, 1.4, 1.3, 1.3, 1.3],
    )

    doc.save(OUT_DOCX)
    print("[DONE] Created", OUT_DOCX)


if __name__ == "__main__":
    main()
