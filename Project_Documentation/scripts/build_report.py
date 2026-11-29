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
SHOT_DIR = os.path.join(DOC_DIR, "screenshots")

DOCX_PATH = os.path.join(DOC_DIR, "Plant_Disease_Classification_Report.docx")
PDF_PATH = os.path.join(DOC_DIR, "Plant_Disease_Classification_Report.pdf")


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=40, bottom=40, left=70, right=70):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_page_number_field(run):
    for xml in [
        r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"),
        r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"),
        r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"),
        r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"),
    ]:
        run._r.append(parse_xml(xml))


def add_numpages_field(run):
    for xml in [
        r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"),
        r'<w:instrText %s xml:space="preserve"> NUMPAGES </w:instrText>' % nsdecls("w"),
        r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"),
        r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"),
    ]:
        run._r.append(parse_xml(xml))


def add_toc_field(doc):
    p = doc.add_paragraph()
    run = p.add_run()
    for xml in [
        r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"),
        r'<w:instrText %s xml:space="preserve"> TOC \o "1-2" \h \z \u </w:instrText>' % nsdecls("w"),
        r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"),
        r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"),
    ]:
        run._r.append(parse_xml(xml))


def configure_document():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.0)
    sec.left_margin = Inches(1.0)
    sec.right_margin = Inches(1.0)
    sec.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for level, size, color in [
        ("Heading 1", 16, RGBColor(0x14, 0x53, 0x2D)),
        ("Heading 2", 14, RGBColor(0x1E, 0x3A, 0x8A)),
        ("Heading 3", 12.5, RGBColor(0x0F, 0x17, 0x2A)),
    ]:
        st = doc.styles[level]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color
        st.paragraph_format.space_before = Pt(8)
        st.paragraph_format.space_after = Pt(5)
        st.paragraph_format.keep_with_next = True

    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hrun = hdr.add_run("AIC205A – Machine Learning-II | Plant Disease Detection and Classification")
    hrun.font.name = "Times New Roman"
    hrun.font.size = Pt(9.5)
    hrun.font.italic = True
    hrun.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = ftr.add_run("Department of CSE (AI & ML), RUAS   |   Page ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(10)
    r_pg = ftr.add_run()
    r_pg.font.name = "Times New Roman"
    r_pg.font.size = Pt(10)
    add_page_number_field(r_pg)
    r2 = ftr.add_run(" of ")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(10)
    r_num = ftr.add_run()
    r_num.font.name = "Times New Roman"
    r_num.font.size = Pt(10)
    add_numpages_field(r_num)

    return doc


def add_chapter(doc, title, page_break=True):
    h = doc.add_heading(title, level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if page_break:
        h.paragraph_format.page_break_before = True
    return h


def add_section(doc, title):
    h = doc.add_heading(title, level=2)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return h


def add_para(doc, text, bold_prefix=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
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
    p.paragraph_format.line_spacing = 1.35
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(11.5)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11.5)
    return p


def add_code_block(doc, code_str, caption=None):
    if caption:
        pc = doc.add_paragraph()
        pc.paragraph_format.keep_with_next = True
        rc = pc.add_run(caption)
        rc.bold = True
        rc.font.name = "Times New Roman"
        rc.font.size = Pt(10.5)
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, "F8FAFC")
    set_cell_margins(cell, 80, 80, 110, 110)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.08
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(code_str.strip())
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)


def add_table(doc, caption, headers, rows, col_widths=None, font_pt=9.0):
    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_before = Pt(4)
    pc.paragraph_format.space_after = Pt(2)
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
        set_cell_margins(cell, 40, 40, 65, 65)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(str(h))
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_pt)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, row in enumerate(rows):
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            set_cell_shading(cell, bg)
            set_cell_margins(cell, 30, 30, 65, 65)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.05
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_pt)

    if col_widths:
        for row_obj in tbl.rows:
            for j, w in enumerate(col_widths):
                row_obj.cells[j].width = Inches(w)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)


def add_figure(doc, img_path, caption, width_in=5.1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(img_path, width=Inches(width_in))

    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_after = Pt(6)
    rc = pc.add_run(caption)
    rc.italic = True
    rc.bold = True
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(9.5)


def add_two_figures(doc, img1, cap1, img2, cap2, width_each=3.05):
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)
    for col_idx, (im, cap) in enumerate([(img1, cap1), (img2, cap2)]):
        c0 = tbl.cell(0, col_idx)
        set_cell_margins(c0, 20, 20, 40, 40)
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.paragraph_format.space_after = Pt(0)
        p0.add_run().add_picture(im, width=Inches(width_each))

        c1 = tbl.cell(1, col_idx)
        set_cell_margins(c1, 20, 40, 40, 40)
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.paragraph_format.line_spacing = 1.05
        p1.paragraph_format.space_after = Pt(2)
        rc = p1.add_run(cap)
        rc.italic = True
        rc.bold = True
        rc.font.name = "Times New Roman"
        rc.font.size = Pt(9)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)


def read_snippet(rel_path, start, end):
    p = os.path.join(ROOT_DIR, rel_path)
    with open(p, "r", encoding="utf-8") as f:
        lines = f.readlines()
    return "".join(lines[start - 1 : end])


def build_report():
    with open(os.path.join(EXP_DIR, "dataset_stats.json")) as f:
        stats = json.load(f)
    with open(os.path.join(EXP_DIR, "cnn_vs_mlp_comparison.json")) as f:
        comp = json.load(f)
    with open(os.path.join(EXP_DIR, "cnn_sample_predictions.json")) as f:
        samples = json.load(f)
    df_exp = pd.read_csv(os.path.join(EXP_DIR, "experiment_results.csv"))
    df_cnn_rep = pd.read_csv(os.path.join(EXP_DIR, "cnn_classification_report.csv"))
    df_mlp_rep = pd.read_csv(os.path.join(EXP_DIR, "mlp_classification_report.csv"))
    df_cnn_arch = pd.read_csv(os.path.join(EXP_DIR, "cnn_architecture.csv"))
    df_mlp_arch = pd.read_csv(os.path.join(EXP_DIR, "mlp_architecture.csv"))

    doc = configure_document()

    # ==========================================================
    # COVER PAGE
    # ==========================================================
    def center_line(text, size=14, bold=False, italic=False, color=None, after=8):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.25
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        if color:
            r.font.color.rgb = color
        return p

    center_line("RAMAIAH UNIVERSITY OF APPLIED SCIENCES", 18, bold=True, color=RGBColor(0x14, 0x53, 0x2D), after=4)
    center_line("Faculty of Engineering and Technology", 14, bold=True, after=2)
    center_line("Department of Computer Science and Engineering", 13, bold=True, after=2)
    center_line("B.Tech. in Artificial Intelligence and Machine Learning", 12, italic=True, after=28)

    center_line("MINI PROJECT REPORT", 15, bold=True, color=RGBColor(0x1E, 0x3A, 0x8A), after=10)
    center_line("ON", 12, bold=True, after=10)
    center_line(
        "PLANT DISEASE DETECTION AND CLASSIFICATION USING NEURAL NETWORKS\n(Tomato Leaf Disease Detector)",
        18, bold=True, color=RGBColor(0x0F, 0x17, 0x2A), after=24,
    )
    center_line("Submitted in partial fulfillment of the requirements for Component-1(B) Assignment (Question 2)", 11.5, italic=True, after=6)
    center_line("Course Code: AIC205A   |   Course Title: Machine Learning-II", 13, bold=True, after=28)

    add_table(
        doc,
        "Submission Details",
        ["Field", "Details"],
        [
            ["Submitted By (Student Name)", "[Enter Student Name]"],
            ["Registration Number", "[Enter Registration Number]"],
            ["Programme / Semester / Batch", "B.Tech. in AI & ML  |  5th Semester  |  2024 Batch"],
            ["Problem Domain & Number", "Agriculture  |  Problem No. 4 (Plant Disease Classification)"],
            ["Submitted To (Course Leader)", "Dr. Swetha K B, Department of CSE"],
            ["Academic Year", "2026–2027 (Submission Date: 20th November 2026)"],
        ],
        col_widths=[2.6, 3.8],
    )

    # ==========================================================
    # CERTIFICATE
    # ==========================================================
    add_chapter(doc, "CERTIFICATE", page_break=True)
    add_para(
        doc,
        "This is to certify that the Machine Learning-II (AIC205A) Mini Project entitled "
        "\"Plant Disease Detection and Classification Using Neural Networks (Tomato Leaf Disease Detector)\" "
        "is a bonafide record of academic work carried out by [Enter Student Name] "
        "(Registration No.: [Enter Registration Number]) of 5th Semester, B.Tech. in Artificial Intelligence "
        "and Machine Learning, Batch 2024, Department of Computer Science and Engineering, Faculty of Engineering "
        "and Technology, Ramaiah University of Applied Sciences, during the academic year 2026–2027.",
    )
    doc.add_paragraph()
    add_table(
        doc,
        "Evaluation & Approval Signatures",
        ["Role", "Name", "Signature & Date"],
        [
            ["Course Leader", "Dr. Swetha K B", "\n____________________________\nDate: _______________"],
            ["First Examiner", "____________________________", "\n____________________________\nDate: _______________"],
            ["Moderator / Second Examiner", "____________________________", "\n____________________________\nDate: _______________"],
        ],
        col_widths=[1.8, 2.2, 2.4],
    )

    # ==========================================================
    # DECLARATION
    # ==========================================================
    add_chapter(doc, "DECLARATION", page_break=True)
    add_para(
        doc,
        "I, [Enter Student Name] (Registration No.: [Enter Registration Number]), hereby declare that the "
        "mini project work entitled \"Plant Disease Detection and Classification Using Neural Networks "
        "(Tomato Leaf Disease Detector)\" submitted for the course AIC205A – Machine Learning-II at Ramaiah "
        "University of Applied Sciences represents my academic implementation and experimentation. All external "
        "resources, including the open-access PlantVillage image dataset, open-source Python libraries (PyTorch, "
        "OpenCV, Scikit-learn, Matplotlib, NumPy, and Pandas), and peer-reviewed research publications cited in "
        "Chapter 12, have been duly acknowledged.",
    )
    doc.add_paragraph()
    add_para(
        doc,
        "Place: Bengaluru\nDate: _______________\n\nSignature of Student: ___________________________\n"
        "Name: [Enter Student Name]\nRegister No.: [Enter Registration Number]",
        align=WD_ALIGN_PARAGRAPH.LEFT,
    )

    # ==========================================================
    # ACKNOWLEDGEMENT
    # ==========================================================
    add_chapter(doc, "ACKNOWLEDGEMENT", page_break=True)
    add_para(
        doc,
        "I express my sincere gratitude to Ramaiah University of Applied Sciences and the Faculty of Engineering "
        "and Technology for providing the academic environment and computing curriculum that made this Machine "
        "Learning-II mini project possible. I extend my heartfelt thanks to the Department of Computer Science and "
        "Engineering for fostering strong foundations in artificial intelligence and deep learning.",
    )
    add_para(
        doc,
        "I am deeply indebted to our Course Leader, Dr. Swetha K B, for structuring the AIC205A Machine Learning-II "
        "mini project rubric, guiding our understanding of artificial neural networks, backpropagation, activation "
        "functions, and systematic hyperparameter experimentation, and providing continuous academic mentorship "
        "throughout the semester.",
    )
    add_para(
        doc,
        "I also gratefully acknowledge the authors of the open-access PlantVillage dataset (Hughes and Salathé, 2015) "
        "and the open-source communities behind PyTorch, OpenCV, Scikit-learn, and Matplotlib, whose tools enabled "
        "model training, experimental comparison, and deployment of the web-based Tomato Leaf Disease Detector. "
        "Finally, I thank my peers and family for their constant encouragement and constructive feedback during "
        "testing and documentation.",
    )

    # ==========================================================
    # ABSTRACT
    # ==========================================================
    add_chapter(doc, "ABSTRACT", page_break=True)
    add_para(
        doc,
        "Agriculture plays a vital role in global food security and rural livelihoods, yet plant foliar diseases "
        "routinely cause severe reductions in crop yield and market quality. Traditional disease identification relies "
        "on manual visual inspection by agronomists, which is time-consuming, subjective, and inaccessible to many "
        "smallholder farmers. Automated computer vision and neural network models offer fast, consistent preliminary "
        "classification from leaf photographs to support timely crop protection decisions.",
    )
    add_para(
        doc,
        "This project implements an end-to-end Tomato Leaf Disease Detection and Classification system using the "
        "open-access PlantVillage color leaf dataset. From the full 54,304-image PlantVillage repository spanning "
        "14 plant species and 38 classes, the 10 Tomato categories (18,160 total images: 1,591 healthy and 16,569 "
        "diseased) are selected, and a balanced subset of 2,000 images (200 per class) is curated and verified for "
        "integrity (zero corrupt files and zero exact duplicates). Images undergo RGB conversion, resizing, pixel "
        "normalization to [0, 1], integer label encoding, and stratified partitioning into 1,280 training (64%), "
        "320 validation (16%), and 400 strictly held-out test (20%) images.",
    )
    add_para(
        doc,
        "Two architectures are implemented in PyTorch: (1) an ANN/MLP baseline (TomatoMLP) trained across 13 "
        "systematic hyperparameter experiments covering learning rates, hidden layer depths, epochs, and activation "
        "functions, achieving 60.00% test accuracy; and (2) the primary five-layer convolutional neural network "
        "(PlantDiseaseCNN, 1,333,834 trainable parameters), achieving 85.75% test accuracy, 86.53% weighted precision, "
        "85.75% weighted recall, and 85.19% weighted F1-score on the 400 held-out test images. Furthermore, a local "
        "web application (app.py) and desktop predictor (predict.py) were developed to accept leaf uploads and display "
        "real-time disease predictions and top-3 confidence scores.",
    )
    add_para(
        doc,
        "Plant Disease Classification, Convolutional Neural Network (CNN), Multilayer Perceptron (MLP), "
        "PlantVillage Dataset, Hyperparameter Experimentation, PyTorch, Web Inference.",
        bold_prefix="Keywords: ",
    )

    # ==========================================================
    # TABLE OF CONTENTS
    # ==========================================================
    add_chapter(doc, "TABLE OF CONTENTS", page_break=True)
    add_toc_field(doc)

    add_section(doc, "List of Figures")
    figs_list = [
        ("Figure 3.1", "Representative Tomato Leaf Samples Across All 10 PlantVillage Classes"),
        ("Figure 3.2", "Class Distribution: Full Tomato Subset vs. Balanced Experimental Subset"),
        ("Figure 3.3", "Stratified Dataset Partition Visualization (Train / Validation / Test)"),
        ("Figure 3.4", "Data Preprocessing Pipeline Flowchart"),
        ("Figure 4.1", "ANN / Multilayer Perceptron (MLP) Baseline Architecture (512-256-128)"),
        ("Figure 4.2", "Primary PlantDiseaseCNN Model Architecture (1,333,834 Parameters)"),
        ("Figure 4.3", "Activation Functions (ReLU, Tanh, Sigmoid) & Backpropagation Cycle"),
        ("Figure 5.1", "System Architecture of Tomato Leaf Disease Detector Web Application"),
        ("Figure 5.2", "Web Application Homepage (127.0.0.1:5000) & Uploaded Leaf Preview"),
        ("Figure 5.3", "Healthy Leaf Prediction (100.00%) & Early Blight Prediction (82.01%)"),
        ("Figure 5.4", "Diseased Leaf Prediction: Tomato Yellow Leaf Curl Virus (98.81%)"),
        ("Figure 6.1", "PlantDiseaseCNN Training vs. Validation Accuracy and Loss (15 Epochs)"),
        ("Figure 7.1", "Model Performance Comparison: PlantDiseaseCNN vs. ANN/MLP Baseline"),
        ("Figure 7.2", "Sample Correct and Misclassified Test Image Predictions"),
        ("Figure 8.1", "ANN/MLP Baseline Training vs. Validation Loss Curve"),
        ("Figure 8.2", "ANN/MLP Baseline Accuracy vs. Epochs Curve"),
        ("Figure 8.3", "PlantDiseaseCNN Annotated Confusion Matrix (Acc = 85.75%)"),
        ("Figure 8.4", "ANN/MLP Baseline Annotated Confusion Matrix (Acc = 60.00%)"),
        ("Figure 9.1", "ANN/MLP Hyperparameter Experimentation Comparison Charts"),
    ]
    add_table(doc, "List of Figures", ["Figure No.", "Caption"], figs_list, col_widths=[1.3, 5.1], font_pt=8.5)

    add_section(doc, "List of Tables")
    tables_list = [
        ("Table 2.1", "Dataset Attributes and Schema"),
        ("Table 2.2", "Exact Image Counts per Tomato Class (Full Subset vs. Balanced Subset)"),
        ("Table 3.1", "Label Encoding Mapping (Integer Class IDs 0–9)"),
        ("Table 3.2", "Stratified Train, Validation, and Test Partition Summary"),
        ("Table 4.1", "ANN/MLP Baseline Layer-by-Layer Architecture and Parameters"),
        ("Table 4.2", "PlantDiseaseCNN Layer-by-Layer Architecture and Parameters"),
        ("Table 5.1", "Verified Software Stack and Package Versions"),
        ("Table 6.1", "ANN/MLP Baseline (EXP-ARCH4) Epoch-by-Epoch Training & Validation Progression"),
        ("Table 7.1", "Overall Model Performance Comparison on 400 Held-Out Test Images"),
        ("Table 7.2", "PlantDiseaseCNN Per-Class Classification Report (400 Test Images)"),
        ("Table 7.3", "ANN/MLP Baseline Per-Class Classification Report (400 Test Images)"),
        ("Table 9.1", "Comprehensive Hyperparameter Experimentation Results (13 Runs)"),
        ("Table 10.1", "Sample Test Predictions (Correct and Misclassified Cases)"),
    ]
    add_table(doc, "List of Tables", ["Table No.", "Caption"], tables_list, col_widths=[1.3, 5.1], font_pt=8.5)

    add_section(doc, "List of Abbreviations")
    add_table(
        doc,
        "Abbreviations Used in Report",
        ["Abbreviation", "Full Form"],
        [
            ["AI / ML", "Artificial Intelligence / Machine Learning"],
            ["ANN / MLP", "Artificial Neural Network / Multilayer Perceptron"],
            ["BN / ReLU", "Batch Normalization / Rectified Linear Unit"],
            ["CNN", "Convolutional Neural Network"],
            ["CPU / RGB", "Central Processing Unit / Red, Green, Blue Channels"],
            ["HTTP / JSON", "Hypertext Transfer Protocol / JavaScript Object Notation"],
            ["TP / FP / TN / FN", "True Positive / False Positive / True Negative / False Negative"],
        ],
        col_widths=[1.8, 4.6],
        font_pt=8.5,
    )

    # ==========================================================
    # CHAPTER 1 - INTRODUCTION
    # ==========================================================
    add_chapter(doc, "CHAPTER 1 – INTRODUCTION")
    add_section(doc, "1.1 Background and Motivation")
    add_para(
        doc,
        "Agriculture underpins food security, rural employment, and national economic stability. Among staple "
        "horticultural crops, tomato (Solanum lycopersicum) is cultivated worldwide across open fields and greenhouses. "
        "However, tomato plants are highly vulnerable to bacterial, fungal, oomycete, viral, and pest-induced foliar "
        "diseases—such as Early Blight, Late Blight, Bacterial Spot, Septoria Leaf Spot, Leaf Mold, Target Spot, "
        "Spider Mites, Mosaic Virus, and Yellow Leaf Curl Virus. Unchecked infections degrade photosynthetic leaf area, "
        "reduce marketable fruit yield, and force excessive broad-spectrum pesticide usage.",
    )
    add_para(
        doc,
        "Conventionally, plant disease diagnosis depends on visual scouting by farmers or laboratory inspection by "
        "plant pathologists. Manual scouting is labor-intensive, subjective, prone to misidentification when symptoms "
        "overlap, and often unavailable in remote agricultural regions. Recent advances in Artificial Intelligence (AI), "
        "Machine Learning (ML), computer vision, and Artificial Neural Networks (ANNs) enable automated pattern "
        "recognition directly from RGB leaf images, making rapid preliminary screening feasible on standard computing hardware.",
    )

    add_section(doc, "1.2 Problem Statement")
    add_para(
        doc,
        "Manual classification of tomato leaf diseases across multiple visually similar categories is slow and error-prone. "
        "There is a practical need for an automated, reproducible neural network classification pipeline capable of "
        "distinguishing healthy tomato leaves from nine distinct tomato diseases using leaf photographs, coupled with "
        "an intuitive local web interface for real-time image upload and prediction.",
    )

    add_section(doc, "1.3 Need for the Proposed System")
    for bp, txt in [
        ("Early Disease Identification: ", "Flagging symptomatic spots and lesions early enables timely agronomic intervention before pathogens spread across an entire crop."),
        ("Reduction of Manual Effort: ", "Automates repetitive visual inspection across multiple disease categories within milliseconds per image."),
        ("Accessibility: ", "Provides a browser-based upload interface (http://127.0.0.1:5000) and a desktop CLI tool requiring no specialized hardware."),
        ("Faster Preliminary Classification: ", "Outputs the top predicted class along with Top-3 probability bars to assist preliminary triage."),
        ("Decision Support (Non-Diagnostic Disclaimer): ", "Supports agricultural decision-making and potential crop-loss reduction, though automated predictions serve as decision support rather than guaranteed clinical diagnosis."),
    ]:
        add_bullet(doc, txt, bold_prefix=bp)

    add_section(doc, "1.4 Project Objectives")
    objectives = [
        "Curate and audit labeled tomato leaf images from the open-access PlantVillage color dataset across 10 classes.",
        "Implement a reproducible preprocessing pipeline covering integrity verification, RGB resizing, normalization, and label encoding.",
        "Construct and evaluate a Multilayer Perceptron (ANN/MLP) baseline and a multi-block Convolutional Neural Network (PlantDiseaseCNN).",
        "Prevent data leakage by maintaining strict stratified training (64%), validation (16%), and held-out test (20%) partitions.",
        "Conduct systematic hyperparameter experiments on learning rate, hidden layers/neurons, training epochs, and activation functions.",
        "Quantify classification performance using Accuracy, Precision, Recall, F1-Score, and annotated Confusion Matrices.",
        "Build and test a working local web application (app.py) and desktop predictor (predict.py) for end-user leaf classification.",
    ]
    for i, obj in enumerate(objectives, 1):
        add_bullet(doc, obj, bold_prefix=f"Objective {i}: ")

    add_section(doc, "1.5 Scope of the Project")
    add_para(
        doc,
        "The deployed classification system focuses specifically on 10 Tomato classes (9 diseases + 1 healthy category) "
        "from the PlantVillage color dataset, accepting standard JPG, JPEG, and PNG leaf photographs. Primary users "
        "include students, researchers, and agricultural extension workers seeking rapid leaf classification. Key scope "
        "boundaries include CPU-based training on a balanced 2,000-image experimental subset (200 images/class) and "
        "reliance on controlled single-leaf backgrounds characteristic of PlantVillage.",
    )

    add_section(doc, "1.6 Applications")
    for bp, txt in [
        ("Smart Farming & Precision Agriculture: ", "Targeted spraying and localized disease containment based on early foliar alerts."),
        ("Agricultural Extension & Advisory: ", "Preliminary screening support for field scouts and farmer cooperatives."),
        ("Academic & Research Benchmarking: ", "Comparing flattened MLP baselines against spatial CNN feature extractors."),
        ("Educational Demonstrations: ", "Interactive live visualization of neural network inference probabilities."),
    ]:
        add_bullet(doc, txt, bold_prefix=bp)

    add_section(doc, "1.7 Organization of the Report")
    add_para(
        doc,
        "Chapter 1 introduces the background, problem statement, objectives, and scope. Chapter 2 describes the PlantVillage "
        "dataset and exact class statistics. Chapter 3 details data cleaning, image preprocessing, label encoding, augmentation, "
        "and stratified splitting. Chapter 4 presents the ANN/MLP baseline and PlantDiseaseCNN architectures along with "
        "activation functions, weight initialization, loss, and backpropagation. Chapter 5 documents the Python implementation "
        "and web application screenshots. Chapter 6 summarizes training and validation curves, Chapter 7 reports performance "
        "metrics, Chapter 8 presents evaluation graphs and confusion matrices, Chapter 9 details hyperparameter experiments, "
        "Chapter 10 discusses results and limitations, Chapter 11 concludes with future enhancements, Chapter 12 lists IEEE "
        "references, and the Appendix provides the GitHub and Colab repository links.",
    )

    # ==========================================================
    # CHAPTER 2 - DATASET DESCRIPTION AND SOURCE
    # ==========================================================
    add_chapter(doc, "CHAPTER 2 – DATASET DESCRIPTION AND SOURCE")
    add_section(doc, "2.1 Dataset Description")
    add_para(
        doc,
        "This project uses the open-access PlantVillage dataset originally published by Hughes and Salathé (2015, "
        "arXiv:1511.08060) [4] and benchmarked for deep learning by Mohanty et al. (2016) [1]. Direct inspection of the "
        "extracted workspace directory (PlantVillage/color/) confirms 54,304 color leaf photographs spanning 14 crop "
        "species and 38 disease/healthy categories. Focusing on tomato pathology on local CPU hardware, the dataset is "
        "filtered to the 10 Tomato classes (18,160 total images: 1,591 healthy and 16,569 diseased), from which a balanced "
        "experimental subset of 2,000 images (200 images per class) is curated to avoid majority-class bias.",
    )

    add_section(doc, "2.2 Dataset Attributes")
    add_table(
        doc,
        "Table 2.1: Dataset Attributes and Schema",
        ["Attribute Name", "Data Type", "Description", "Example"],
        [
            ["image_file", "JPEG (.jpg/.jpeg)", "RGB photograph of an individual tomato leaf", "0012b9d2...___RS_Erly.B 8389.JPG"],
            ["class_label", "String (Categorical)", "Directory name combining species and disease", "Tomato___Early_blight"],
            ["plant_species", "String", "Crop species prefix before '___'", "Tomato"],
            ["disease_type", "String", "Pathogen/pest or healthy status suffix", "Early_blight / healthy"],
            ["image_dimensions", "Integer Tuple (H×W×C)", "Original RGB pixel resolution in PlantVillage", "256 × 256 × 3"],
            ["encoded_label", "Integer (0–9)", "Numerical target mapped via LabelEncoder", "1 (Early blight)"],
        ],
        col_widths=[1.4, 1.3, 2.0, 1.7],
    )

    add_section(doc, "2.3 Dataset Statistics")
    add_para(
        doc,
        f"Full Repository: {stats['full_plantvillage_images']:,} images across {stats['full_plantvillage_species']} species and {stats['full_plantvillage_classes']} classes. "
        f"Tomato Subset: {stats['tomato_total_images']:,} images across {stats['tomato_classes']} classes ({stats['tomato_healthy_images']:,} healthy, {stats['tomato_diseased_images']:,} diseased; "
        f"formats: 18,159 .jpg and 1 .jpeg). Experimental Balanced Subset: {stats['subset_total_images']:,} images "
        f"({stats['subset_healthy_images']} healthy, {stats['subset_diseased_images']} diseased; 200 per class).",
    )
    class_rows = [
        [r["class_name"], r["display_name"], r["category"], f"{r['full_count']:,}", str(r["subset_count"])]
        for r in stats["class_table"]
    ]
    class_rows.append(["TOTAL (10 Classes)", "All Tomato Classes", "1 Healthy / 9 Diseased", f"{stats['tomato_total_images']:,}", f"{stats['subset_total_images']:,}"])
    add_table(
        doc,
        "Table 2.2: Exact Image Counts per Tomato Class",
        ["Directory Class Name", "Display Label", "Status", "Full Tomato Count", "Balanced Subset"],
        class_rows,
        col_widths=[2.1, 1.5, 0.9, 1.0, 0.9],
    )

    # ==========================================================
    # CHAPTER 3 - DATA PREPROCESSING STEPS
    # ==========================================================
    add_chapter(doc, "CHAPTER 3 – DATA PREPROCESSING STEPS")
    add_section(doc, "3.1 Dataset Visualization")
    add_figure(doc, os.path.join(FIG_DIR, "fig01_dataset_sample_grid.png"), "Figure 3.1: Representative Tomato Leaf Samples Across All 10 PlantVillage Classes", 5.2)
    add_figure(doc, os.path.join(FIG_DIR, "fig02_class_distribution.png"), "Figure 3.2: Class Distribution — Full Tomato Dataset vs. Balanced Experimental Subset", 5.1)

    add_section(doc, "3.2 Data Cleaning")
    add_para(
        doc,
        "Automated integrity checks executed in run_experiments.py across all 2,000 curated subset images verified: "
        "(1) 0 missing or unreadable/corrupted images via cv2.imread(); (2) 100% consistent image dimensions of "
        "256×256×3 RGB across all 2,000 files; (3) 100% valid image extensions (.jpg/.jpeg); and (4) 0 exact binary "
        "duplicates verified via MD5 file hashing.",
    )

    add_section(doc, "3.3 Image Preprocessing")
    add_para(
        doc,
        "Each verified image undergoes BGR-to-RGB color conversion (since OpenCV loads images in BGR channel order), "
        "resizing to 128×128×3 for PlantDiseaseCNN (or 32×32×3 = 3,072 features for the flattened TomatoMLP baseline), "
        "and min-max pixel normalization: Normalized Pixel = Original Pixel / 255.0 (float32), mapping [0, 255] into "
        "[0.0, 1.0]. Normalization stabilizes gradient descent and prevents large raw pixel values from saturating "
        "activations. For PyTorch CNNs, arrays are transposed from NHWC to NCHW tensor layout.",
    )

    add_section(doc, "3.4 Label Encoding")
    add_para(
        doc,
        "String folder names are mapped deterministically in alphabetical order to integers 0–9 using Scikit-learn's "
        "LabelEncoder and serialized to outputs/label_encoder.pkl for consistent decoding during inference.",
    )
    enc_rows = [[i, r["class_name"], r["display_name"], r["category"]] for i, r in enumerate(stats["class_table"])]
    add_table(doc, "Table 3.1: Label Encoding Mapping (0–9)", ["ID", "Raw Class Folder", "Formatted Web Label", "Category"], enc_rows, col_widths=[0.5, 2.6, 2.2, 1.1])

    add_section(doc, "3.5 Data Augmentation")
    add_para(
        doc,
        "During CNN training (train_and_evaluate.py), random horizontal flipping (p = 0.5 via torch.flip) is applied "
        "exclusively to training mini-batches to encourage left-right invariance without altering validation or test "
        "distributions. In the MLP baseline experiments, raw normalized flattened vectors are fed directly without "
        "augmentation to maintain a clean baseline.",
    )

    add_section(doc, "3.6 Dataset Splitting")
    add_para(
        doc,
        "To prevent data leakage between model tuning and final evaluation, the 2,000-image subset is divided via "
        "stratified splitting (random_state=42) into 1,600 development images (80%) and 400 strictly held-out Test images "
        "(20%, 40/class). The 1,600 development images are further split 80/20 (stratified, random_state=42) into 1,280 "
        "Training images (64%) and 320 Validation images (16%).",
    )
    add_table(
        doc,
        "Table 3.2: Stratified Dataset Partition Summary",
        ["Partition", "Percentage", "Total Images", "Images per Class", "Role"],
        [
            ["Training Set", "64.0%", "1,280", "128", "Weight updates via backpropagation (MLP experiments)"],
            ["Validation Set", "16.0%", "320", "32", "Hyperparameter tuning & best model selection"],
            ["Test Set (Held-Out)", "20.0%", "400", "40", "Final unbiased evaluation (CNN & Best MLP)"],
            ["Total Balanced Subset", "100.0%", "2,000", "200", "Curated from 18,160 Tomato images"],
        ],
        col_widths=[1.4, 0.85, 0.9, 1.1, 2.15],
    )
    add_figure(doc, os.path.join(FIG_DIR, "fig03_dataset_splitting.png"), "Figure 3.3: Stratified Dataset Partition (Training, Validation, and Test)", 4.8)

    add_section(doc, "3.7 Data Preprocessing Flowchart")
    add_figure(doc, os.path.join(FIG_DIR, "fig04_preprocessing_flowchart.png"), "Figure 3.4: Data Preprocessing Pipeline Flowchart", 5.2)

    # ==========================================================
    # CHAPTER 4 - MLP/ANN ARCHITECTURE DIAGRAM AND SPECIFICATIONS
    # ==========================================================
    add_chapter(doc, "CHAPTER 4 – MLP/ANN ARCHITECTURE DIAGRAM AND SPECIFICATIONS")
    add_section(doc, "4.1 ANN/Multilayer Perceptron (MLP) Baseline")
    add_para(
        doc,
        "An Artificial Neural Network (ANN) computes weighted sums z = W·x + b followed by non-linear activations a = f(z). "
        "To evaluate standard feedforward neural networks on Tomato leaf classification, TomatoMLP flattens each 32×32×3 "
        "RGB leaf image into 3,072 input features. In the optimal configuration (EXP-ARCH4), features pass through three "
        "hidden layers of 512, 256, and 128 neurons—each paired with BatchNorm1d, ReLU activation, and Dropout (0.3)—before "
        "a 10-neuron output layer (1,740,682 trainable parameters). ReLU layers use He (Kaiming) Normal weight initialization "
        "[9], while Tanh/Sigmoid variants use Xavier (Glorot) Uniform initialization [10].",
    )
    add_figure(doc, os.path.join(FIG_DIR, "fig07_mlp_architecture.png"), "Figure 4.1: ANN / Multilayer Perceptron (MLP) Baseline Architecture (512-256-128)", 5.6)

    mlp_rows = [[r["layer"], r["type"], r["input_shape"], r["output_shape"], f"{int(r['trainable_params']):,}"] for _, r in df_mlp_arch.iterrows()]
    mlp_rows.append(["Total", "TomatoMLP (512-256-128)", "(3072,)", "(10,)", f"{comp['mlp']['total_trainable_params']:,}"])
    add_table(doc, "Table 4.1: ANN/MLP Baseline Layer-by-Layer Architecture", ["Layer", "Layer Type", "Input Shape", "Output Shape", "Trainable Params"], mlp_rows, col_widths=[1.0, 1.4, 1.3, 1.3, 1.4])

    add_section(doc, "4.2 Primary Deep Learning Architecture (PlantDiseaseCNN)")
    add_para(
        doc,
        "While MLPs treat pixels independently, PlantDiseaseCNN preserves 2D spatial structure across 128×128×3 RGB inputs "
        "using three convolutional blocks (Conv2d(3→32), 2×Conv2d(64), and 2×Conv2d(128) with 3×3 kernels), ReLU, "
        "BatchNorm2d, MaxPool2d(2), Dropout2d(0.25), AdaptiveAvgPool2d(4×4), and a dense classifier (2,048 → 512 → 10) "
        "totaling 1,333,834 trainable parameters. Both networks optimize Categorical Cross-Entropy Loss L = -sum(y_c * log(p_c)) "
        "using backpropagation and the Adam optimizer (lr = 0.001) [8], applying Softmax at inference time.",
    )
    add_figure(doc, os.path.join(FIG_DIR, "fig08_cnn_architecture.png"), "Figure 4.2: PlantDiseaseCNN Model Architecture (1,333,834 Trainable Parameters)", 5.8)

    cnn_rows = [[r["layer"], r["type"], r["input_shape"], r["output_shape"], f"{int(r['trainable_params']):,}"] for _, r in df_cnn_arch.iterrows()]
    cnn_rows.append(["Total", "PlantDiseaseCNN", "(3, 128, 128)", "(10,)", f"{comp['cnn']['total_trainable_params']:,}"])
    add_table(doc, "Table 4.2: PlantDiseaseCNN Layer-by-Layer Architecture", ["Layer", "Layer Type", "Input Shape", "Output Shape", "Trainable Params"], cnn_rows, col_widths=[1.1, 1.4, 1.3, 1.3, 1.3])

    add_two_figures(
        doc,
        os.path.join(FIG_DIR, "fig09_activation_functions.png"), "Figure 4.3a: Activation Functions (ReLU, Tanh, Sigmoid)",
        os.path.join(FIG_DIR, "fig10_backpropagation_diagram.png"), "Figure 4.3b: Forward Pass & Backpropagation Cycle",
        width_each=3.05,
    )

    # ==========================================================
    # CHAPTER 5 - PYTHON IMPLEMENTATION
    # ==========================================================
    add_chapter(doc, "CHAPTER 5 – PYTHON IMPLEMENTATION")
    add_section(doc, "5.1 Development Environment")
    add_table(
        doc,
        "Table 5.1: Verified Software Stack and Package Versions",
        ["Technology / Library", "Verified Version", "Purpose in Project"],
        [
            ["Python", "3.11.9 (Windows 64-bit)", "Core programming language"],
            ["PyTorch / Torchvision", "2.15.0+cpu / 0.29.2+cpu", "Neural network construction, autograd, and inference"],
            ["OpenCV (cv2)", "5.0.0.93", "Image reading, BGR-to-RGB conversion, resizing"],
            ["Scikit-learn", "1.9.1", "Stratified splitting, LabelEncoder, classification metrics"],
            ["NumPy / Pandas", "2.4.6 / Installed", "Tensor manipulation and experiment CSV logging"],
            ["Matplotlib / Seaborn", "3.10.8 / Installed", "Plots, confusion matrices, and diagrams"],
            ["HTTP Server & Frontend", "http.server + HTML5/CSS3/JS", "Local web server (127.0.0.1:5000) and drag-drop UI"],
        ],
        col_widths=[1.8, 1.7, 2.9],
    )

    add_section(doc, "5.2 Project Folder Structure")
    add_code_block(
        doc,
        """plant-disease-detection/
├── app.py                              # Web frontend (HTML5/CSS3/JS) + ThreadingHTTPServer backend
├── predict.py                          # Desktop Tkinter / CLI single-image predictor
├── train_and_evaluate.py               # Fast Tomato CNN trainer & evaluator
├── Plant Disease Classification.ipynb  # Jupyter Notebook (TensorFlow/Keras rubric version)
├── PlantVillage/color/                 # 54,304 PlantVillage images (10 Tomato classes = 18,160)
├── outputs/                            # Saved CNN checkpoint (plant_disease_cnn.pth), label_encoder.pkl, reports
└── Project_Documentation/              # University report, PPTX, Viva PDF, figures, screenshots, scripts/""",
        caption="Listing 5.1: Project Folder Structure",
    )

    add_section(doc, "5.3–5.8 Core Python Implementation")
    add_code_block(doc, read_snippet("Project_Documentation/scripts/run_experiments.py", 159, 185), caption="Listing 5.2: Dataset Loading and Preprocessing (run_experiments.py)")
    add_code_block(doc, read_snippet("app.py", 44, 100), caption="Listing 5.3: PlantDiseaseCNN Architecture and Dynamic Checkpoint Loader (app.py)")
    add_code_block(doc, read_snippet("Project_Documentation/scripts/run_experiments.py", 338, 380), caption="Listing 5.4: Training Loop with Forward Pass, Loss, and Backpropagation (run_experiments.py)")
    add_code_block(doc, read_snippet("app.py", 398, 435), caption="Listing 5.5: Web Inference Handler POST /predict (app.py)")

    add_section(doc, "5.9 User Interface Development")
    add_para(
        doc,
        "The web UI served by app.py provides a clean card interface with a dashed drag-and-drop / click-to-browse "
        "upload zone, client-side FileReader image preview, a Predict Disease button, status badge (Healthy vs. "
        "Disease Detected), confidence score, and Top-3 class probability progress bars.",
    )

    add_section(doc, "5.10 Frontend-Backend Integration")
    add_figure(doc, os.path.join(FIG_DIR, "fig05_system_architecture.png"), "Figure 5.1: System Architecture of Tomato Leaf Disease Detector Web Application", 5.2)
    add_para(
        doc,
        "When the user clicks Predict Disease, browser JavaScript encodes the image as Base64 and sends a JSON POST "
        "request to /predict. The Python ThreadingHTTPServer backend decodes the bytes via cv2.imdecode, converts BGR "
        "to RGB, resizes to 128×128, normalizes to [0, 1], evaluates PlantDiseaseCNN under torch.no_grad(), and returns "
        "the predicted disease name, confidence percentage, and Top-3 classes as JSON.",
    )

    add_section(doc, "5.11 Live Web Application Screenshots")
    add_two_figures(
        doc,
        os.path.join(SHOT_DIR, "01_homepage.png"), "Figure 5.2a: Homepage (http://127.0.0.1:5000)",
        os.path.join(SHOT_DIR, "02_uploaded_leaf.png"), "Figure 5.2b: Uploaded Leaf Preview",
        width_each=3.05,
    )
    add_two_figures(
        doc,
        os.path.join(SHOT_DIR, "03_healthy_prediction.png"), "Figure 5.3a: Healthy Leaf Prediction (100.00%)",
        os.path.join(SHOT_DIR, "04_diseased_early_blight.png"), "Figure 5.3b: Early Blight Prediction (82.01%)",
        width_each=3.05,
    )
    add_figure(doc, os.path.join(SHOT_DIR, "05_diseased_ylcv.png"), "Figure 5.4: Diseased Leaf Prediction — Tomato Yellow Leaf Curl Virus (98.81% Confidence)", 4.3)

    add_section(doc, "5.12 Algorithm and Pseudocode")
    add_code_block(
        doc,
        """ALGORITHM: Tomato Leaf Disease Training & Inference
INPUT: PlantVillage Tomato images {(X_i, y_i)} across 10 classes
1. Verify image integrity via cv2.imread; convert BGR->RGB, resize, normalize X = X / 255.0.
2. Encode labels {0..9} via LabelEncoder; split stratified into Train (64%), Val (16%), Test (20%).
3. Initialize network weights (He Normal for ReLU, Xavier for Tanh/Sigmoid) and Adam optimizer.
4. FOR epoch = 1 TO E:
      FOR each mini-batch (x_b, y_b) in Train:
         logits = Model(x_b) -> loss = CrossEntropyLoss(logits, y_b)
         loss.backward() -> optimizer.step()
      Evaluate Val Accuracy & Val Loss on Validation set.
5. Select best model on Validation set; evaluate once on held-out Test set (Accuracy, P, R, F1, CM).
6. INFERENCE: Given uploaded photo I -> preprocess -> logits = Model(I) -> probs = Softmax(logits) -> return Top-3.""",
        caption="Listing 5.6: Training and Classification Pseudocode",
    )

    # ==========================================================
    # CHAPTER 6 - TRAINING AND VALIDATION RESULTS
    # ==========================================================
    add_chapter(doc, "CHAPTER 6 – TRAINING AND VALIDATION RESULTS")
    add_section(doc, "6.1 Dataset Partitioning")
    add_para(
        doc,
        "From the curated 2,000-image Tomato subset (200 images/class across 10 classes), 400 images (20%, 40/class) "
        "were strictly held out for final testing. For ANN/MLP training and hyperparameter validation, the remaining "
        "1,600 images were split via stratified sampling (random_state=42) into 1,280 training images (64%) and 320 "
        "validation images (16%) to eliminate test-set leakage.",
    )

    add_section(doc, "6.2 Primary Model Training (PlantDiseaseCNN)")
    add_para(
        doc,
        "PlantDiseaseCNN (5 Conv2d layers 32→64→64→128→128 + Dense(512) + Dense(10), 1,333,834 params) was trained "
        "at 128×128×3 RGB resolution for 15 epochs using Adam (lr = 0.001), CrossEntropyLoss, and batch size 32. "
        "At Epoch 1, training accuracy began near ~36% (loss ~2.3) and validation accuracy near ~38% (loss ~2.15). "
        "Across 15 epochs, accuracy climbed steadily while loss decreased smoothly toward ~0.5, reaching 85.75% "
        "(343/400) on the held-out test partition without severe overfitting.",
    )
    add_figure(doc, os.path.join(FIG_DIR, "fig11_cnn_training_curves.png"), "Figure 6.1: PlantDiseaseCNN Training vs. Validation Accuracy and Loss (15 Epochs)", 5.4)

    add_section(doc, "6.3 ANN/MLP Baseline Training (TomatoMLP)")
    add_para(
        doc,
        "The best ANN/MLP baseline (EXP-ARCH4: 3,072 → 512 → 256 → 128 → 10, ReLU, He Normal initialization, Adam "
        "lr = 0.001, 20 epochs, 29.70 s CPU training time) showed rapid training convergence but early validation plateauing:",
    )
    add_table(
        doc,
        "Table 6.1: ANN/MLP Baseline (EXP-ARCH4) Epoch-by-Epoch Training & Validation Progression",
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

    add_section(doc, "6.4 Key Training and Validation Observations")
    for bp, txt in [
        ("Generalization Gap in MLP: ", "TomatoMLP reached 94.14% training accuracy vs. 60.94% validation accuracy (60.00% test) because flattening destroys 2D spatial neighborhood structure."),
        ("Overfitting with Excessive Epochs: ", "In EXP-EP3 (30 epochs on 256-128-64), training accuracy rose to 95.00% while validation accuracy fell to 34.69% (val loss 3.3903)."),
        ("Spatial Advantage of CNN: ", "3×3 convolutions, BatchNorm2d, Dropout2d(0.25), and horizontal flips enabled PlantDiseaseCNN to achieve 85.75% test accuracy (+25.75% over MLP) with fewer parameters."),
    ]:
        add_bullet(doc, txt, bold_prefix=bp)

    # ==========================================================
    # CHAPTER 7 - PERFORMANCE METRICS
    # ==========================================================
    add_chapter(doc, "CHAPTER 7 – PERFORMANCE METRICS")
    add_section(doc, "7.1 Overall Model Comparison")
    add_para(
        doc,
        "Both PlantDiseaseCNN and the selected ANN/MLP baseline (EXP-ARCH4) were evaluated once on the 400 strictly "
        "held-out Test images (40/class) using Accuracy = (TP+TN)/(TP+TN+FP+FN), Precision = TP/(TP+FP), "
        "Recall = TP/(TP+FN), and F1-Score = 2×(Precision×Recall)/(Precision+Recall).",
    )
    add_table(
        doc,
        "Table 7.1: Overall Model Performance Comparison on 400 Held-Out Test Images",
        ["Model", "Params", "Test Accuracy", "Precision (W)", "Recall (W)", "F1-Score (W)", "400-Img Inference"],
        [
            ["ANN/MLP Baseline (512-256-128)", f"{comp['mlp']['total_trainable_params']:,}", f"{comp['mlp']['test_accuracy']:.2f}%", f"{comp['mlp']['precision_weighted']:.2f}%", f"{comp['mlp']['recall_weighted']:.2f}%", f"{comp['mlp']['f1_weighted']:.2f}%", f"{comp['mlp']['inference_time_400_sec']:.3f}s"],
            ["PlantDiseaseCNN (5-Block CNN)", f"{comp['cnn']['total_trainable_params']:,}", f"{comp['cnn']['test_accuracy']:.2f}%", f"{comp['cnn']['precision_weighted']:.2f}%", f"{comp['cnn']['recall_weighted']:.2f}%", f"{comp['cnn']['f1_weighted']:.2f}%", f"{comp['cnn']['inference_time_400_sec']:.3f}s"],
        ],
        col_widths=[1.7, 0.9, 0.85, 0.85, 0.75, 0.75, 0.6],
    )
    add_figure(doc, os.path.join(FIG_DIR, "fig15_model_comparison.png"), "Figure 7.1: Model Comparison — PlantDiseaseCNN vs. ANN/MLP Baseline", 4.8)

    add_section(doc, "7.2 Class-Wise Classification Reports")
    cnn_rep_rows = [[r["class"].replace("Tomato___", ""), f"{r['precision']:.4f}", f"{r['recall']:.4f}", f"{r['f1_score']:.4f}", int(r["support"])] for _, r in df_cnn_rep.iterrows()]
    add_table(doc, "Table 7.2: PlantDiseaseCNN Per-Class Classification Report (400 Held-Out Test Images)", ["Class Name", "Precision", "Recall", "F1-Score", "Support"], cnn_rep_rows, col_widths=[2.6, 0.95, 0.95, 0.95, 0.95])

    mlp_rep_rows = [[r["class"].replace("Tomato___", ""), f"{r['precision']:.4f}", f"{r['recall']:.4f}", f"{r['f1_score']:.4f}", int(r["support"])] for _, r in df_mlp_rep.iterrows()]
    add_table(doc, "Table 7.3: ANN/MLP Baseline (EXP-ARCH4) Classification Report (400 Held-Out Test Images)", ["Class Name", "Precision", "Recall", "F1-Score", "Support"], mlp_rep_rows, col_widths=[2.6, 0.95, 0.95, 0.95, 0.95])

    add_figure(doc, os.path.join(FIG_DIR, "fig16_sample_predictions.png"), "Figure 7.2: Sample Test Predictions (Top Row: Correct | Bottom Row: Misclassified)", 5.1)

    # ==========================================================
    # CHAPTER 8 - GRAPHS AND VISUALIZATIONS
    # ==========================================================
    add_chapter(doc, "CHAPTER 8 – GRAPHS AND VISUALIZATIONS")
    add_section(doc, "8.1 Training and Validation Loss and Accuracy Graphs")
    add_para(
        doc,
        "Figures 8.1 and 8.2 plot the epoch-by-epoch training vs. validation loss and accuracy curves for the ANN/MLP "
        "baseline (EXP-ARCH4), complementing Figure 6.1 (PlantDiseaseCNN 15-epoch curves). While training loss drops "
        "monotonically from 2.1716 to 0.1744, validation loss stabilizes near 1.3565, demonstrating the capacity ceiling "
        "of flattened pixel representations.",
    )
    add_two_figures(
        doc,
        os.path.join(FIG_DIR, "fig12_mlp_loss_curve.png"), "Figure 8.1: ANN/MLP Training vs. Validation Loss",
        os.path.join(FIG_DIR, "fig13_mlp_accuracy_curve.png"), "Figure 8.2: ANN/MLP Accuracy vs. Epochs",
        width_each=3.05,
    )

    add_section(doc, "8.2 Confusion Matrices")
    add_para(
        doc,
        "Figures 8.3 and 8.4 show the annotated 10×10 confusion matrices across all 400 held-out test images (40/class). "
        "PlantDiseaseCNN achieves near-perfect separation on Mosaic_virus (40/40), Yellow_Leaf_Curl_Virus (39/40), "
        "Spider_mites (38/40), and healthy (38/40), whereas Early_blight (18/40) accounts for the main off-diagonal overlap.",
    )
    add_two_figures(
        doc,
        os.path.join(FIG_DIR, "fig13_cnn_confusion_matrix.png"), "Figure 8.3: PlantDiseaseCNN Confusion Matrix (Acc = 85.75%)",
        os.path.join(FIG_DIR, "fig13b_mlp_confusion_matrix.png"), "Figure 8.4: ANN/MLP Baseline Confusion Matrix (Acc = 60.00%)",
        width_each=3.1,
    )

    # ==========================================================
    # CHAPTER 9 - PARAMETER EXPERIMENTATION
    # ==========================================================
    add_chapter(doc, "CHAPTER 9 – PARAMETER EXPERIMENTATION")
    add_section(doc, "9.1 Experimental Setup")
    add_para(
        doc,
        "All 13 hyperparameter experiments were executed systematically on the ANN/MLP baseline (TomatoMLP) using the "
        "identical dataset partition (1,280 Training images, 320 Validation images), fixed random seed (42), batch size "
        "(32), and CPU execution environment. Only the Validation set (320 images) was used to compare configurations.",
    )

    add_section(doc, "9.2 Learning Rate Experiment")
    add_para(
        doc,
        "Using a 2-layer MLP (128-64, ReLU, 20 epochs), lr=0.01 reached 50.00% val accuracy (val loss 2.0313), lr=0.001 "
        "achieved 50.31% (val loss 1.6010), and lr=0.0001 achieved the lowest val loss (1.3893) and highest val accuracy "
        "in this group (54.37%) because smaller gradient steps reduced rapid memorization of training noise.",
    )

    add_section(doc, "9.3 Hidden Layers and Neurons Experiment")
    add_para(
        doc,
        "Keeping lr=0.001, ReLU, and 20 epochs constant: a single hidden layer [64] severely overfit (97.11% train vs. "
        "42.50% val, val loss 2.3053). Adding depth improved validation accuracy steadily: [128, 64] reached 50.31%, "
        "[256, 128, 64] reached 50.94%, and [512, 256, 128] achieved 60.94% val accuracy (val loss 1.3565).",
    )

    add_section(doc, "9.4 Number of Epochs Experiment")
    add_para(
        doc,
        "On the [256, 128, 64] ReLU MLP (lr=0.001): 10 epochs underfit (77.19% train, 42.81% val), 20 epochs peaked at "
        "50.94% val accuracy (val loss 1.4674), and 30 epochs pushed training accuracy to 95.00% while validation "
        "accuracy collapsed to 34.69% (val loss 3.3903), clearly demonstrating overfitting from excessive epochs.",
    )

    add_section(doc, "9.5 Activation Function Experiment")
    add_para(
        doc,
        "On the [256, 128, 64] MLP (lr=0.001, 20 epochs): ReLU and Tanh both reached 50.94% validation accuracy, with "
        "ReLU yielding lower validation loss (1.4674 vs. 1.7674) and faster training (21.50 s vs. 28.43 s). Sigmoid "
        "dropped sharply to 32.19% validation accuracy (val loss 1.8864) due to vanishing gradients across three layers.",
    )

    add_section(doc, "9.6 Comprehensive Experiment Comparison Table")
    exp_rows = [
        [r["experiment_id"], r["hidden_layers"], r["neurons"], r["activation"], r["learning_rate"], r["epochs"],
         f"{r['train_accuracy']:.2f}%", f"{r['val_accuracy']:.2f}%", f"{r['val_loss']:.4f}", f"{r['training_time_sec']:.2f}s"]
        for _, r in df_exp.iterrows()
    ]
    add_table(
        doc,
        "Table 9.1: Comprehensive ANN/MLP Hyperparameter Experimentation Results (13 Runs)",
        ["Exp ID", "Layers", "Neurons", "Act.", "LR", "Epochs", "Train Acc", "Val Acc", "Val Loss", "Time"],
        exp_rows,
        col_widths=[0.68, 0.48, 0.85, 0.55, 0.55, 0.52, 0.72, 0.68, 0.68, 0.65],
    )
    add_figure(doc, os.path.join(FIG_DIR, "fig14_hyperparameter_experiments.png"), "Figure 9.1: ANN/MLP Hyperparameter Experimentation Comparison (Validation Set: 320 Images)", 5.1)

    add_section(doc, "9.7 Best Model Selection")
    add_para(
        doc,
        "Based strictly on validation performance, EXP-ARCH4 (3 hidden layers: 512-256-128, ReLU activation, lr=0.001, "
        "20 epochs) achieved the highest validation accuracy (60.94%) and lowest validation loss (1.3565) among all 13 "
        "ANN/MLP runs, and was selected as the final MLP baseline for held-out test comparison against PlantDiseaseCNN.",
    )

    # ==========================================================
    # CHAPTER 10 - RESULTS AND DISCUSSION
    # ==========================================================
    add_chapter(doc, "CHAPTER 10 – RESULTS AND DISCUSSION")
    add_section(doc, "10.1 Experimental Results and Key Findings")
    add_para(
        doc,
        "On the 400-image held-out test set, PlantDiseaseCNN achieved 85.75% test accuracy (343/400 correct) and 85.19% "
        "weighted F1-score, outperforming the best ANN/MLP baseline (EXP-ARCH4: 60.00% test accuracy, 60.12% F1-score) "
        "by +25.75 percentage points while using fewer trainable parameters (1,333,834 vs. 1,740,682).",
    )

    add_section(doc, "10.2 Model Performance and Misclassification Analysis")
    add_para(
        doc,
        "As shown in Figure 8.3 and Table 7.2, Tomato_mosaic_virus (100% recall, 95.24% F1), Tomato_Yellow_Leaf_Curl_Virus "
        "(97.5% recall, 96.30% F1), and healthy (95.0% recall, 97.44% precision, 96.20% F1) are recognized reliably due to "
        "distinctive coloration and leaf curling/mottling patterns. Conversely, Early_blight exhibited the lowest recall "
        "(45.0%, 18/40 correct), with 7 samples misclassified as Spider_mites, 6 as Target_Spot, and 4 as Septoria_leaf_spot. "
        "Possible explanations include shared necrotic brown/yellow spot textures at 128×128 resolution and training on a "
        "200-image/class CPU subset rather than all 18,160 Tomato images.",
    )
    samp_rows = [
        [s["filename"][:24] + "...", s["actual"].replace("Tomato___", ""), s["predicted"].replace("Tomato___", ""), f"{s['confidence']:.2f}%", "Correct" if s["correct"] else "Incorrect"]
        for s in (samples[:4] + samples[-4:])
    ]
    add_table(doc, "Table 10.1: Sample Test Predictions (Correct and Misclassified Cases)", ["Image Filename", "Actual Class", "Predicted Class", "Confidence", "Status"], samp_rows, col_widths=[1.6, 1.5, 1.5, 0.9, 0.9])

    add_section(doc, "10.3 Advantages and Limitations")
    add_para(
        doc,
        "Advantages: Fast CPU inference (~14 ms/image), zero external web framework dependencies, clean probability "
        "visualization, and reproducible MLP-vs-CNN benchmarking. Limitations: (1) Trained on 200 images/class out of "
        "18,160 Tomato images; (2) Supports only 10 Tomato categories; (3) PlantVillage captures single leaves against "
        "uniform studio backgrounds, so field photos with soil, sky, shadows, or overlapping foliage may reduce accuracy; "
        "and (4) High softmax confidence scores indicate statistical similarity to training patterns and do not "
        "guarantee a definitive agronomic diagnosis.",
    )

    # ==========================================================
    # CHAPTER 11 - CONCLUSION AND FUTURE ENHANCEMENTS
    # ==========================================================
    add_chapter(doc, "CHAPTER 11 – CONCLUSION AND FUTURE ENHANCEMENTS")
    add_section(doc, "11.1 Conclusion")
    add_para(
        doc,
        "This mini project successfully designed, implemented, experimented with, and deployed an automated neural "
        "network system for Tomato leaf disease classification using the PlantVillage dataset. Beginning with an audit "
        "of 54,304 PlantVillage images and 18,160 Tomato samples, a clean, balanced subset of 2,000 images across 10 "
        "classes was curated with zero corrupt files and partitioned strictly into training (64%), validation (16%), "
        "and held-out test (20%) sets to eliminate data leakage.",
    )
    add_para(
        doc,
        "Thirteen systematic hyperparameter experiments on an ANN/MLP baseline quantified how learning rate, hidden "
        "layer depth, training epochs, and activation functions govern generalization, showing that ReLU and adequate "
        "network capacity (512-256-128) outperform Sigmoid and shallow overfit networks, reaching 60.00% test accuracy. "
        "In contrast, our five-layer convolutional model (PlantDiseaseCNN) preserved spatial leaf lesion features and "
        "achieved 85.75% test accuracy, 86.53% weighted precision, 85.75% weighted recall, and 85.19% weighted F1-score "
        "on the identical 400 held-out test images. Integrated into a local web application (app.py) and desktop "
        "predictor (predict.py), the system delivers instant disease screening and Top-3 confidence visualization.",
    )

    add_section(doc, "11.2 Future Enhancements")
    for txt in [
        "Train on all 18,160 Tomato images and expand to all 14 crops (38 classes) in PlantVillage using GPU acceleration.",
        "Incorporate real-world field-captured tomato leaf datasets to bridge the lab-to-field domain gap.",
        "Apply transfer learning backbones (MobileNetV2, EfficientNet-B0, ResNet-50) for higher accuracy on Early Blight.",
        "Integrate Explainable AI (Grad-CAM heatmaps) to highlight diseased leaf regions behind each prediction.",
        "Add disease severity estimation, multilingual farmer advisories, and cloud/mobile offline deployment (ONNX/TFLite).",
    ]:
        add_bullet(doc, txt)

    # ==========================================================
    # CHAPTER 12 - REFERENCES
    # ==========================================================
    add_chapter(doc, "CHAPTER 12 – REFERENCES")
    refs = [
        "[1] S. P. Mohanty, D. P. Hughes, and M. Salathé, \"Using Deep Learning for Image-Based Plant Disease Detection,\" Frontiers in Plant Science, vol. 7, Art. no. 1419, Sep. 2016. DOI: 10.3389/fpls.2016.01419.",
        "[2] K. P. Ferentinos, \"Deep learning models for plant disease detection and diagnosis,\" Computers and Electronics in Agriculture, vol. 145, pp. 311–318, Feb. 2018. DOI: 10.1016/j.compag.2018.01.009.",
        "[3] E. C. Too, L. Yujian, S. Njuki, and L. Yingchun, \"A comparative study of fine-tuning deep learning models for plant disease identification,\" Computers and Electronics in Agriculture, vol. 161, pp. 272–279, Jun. 2019. DOI: 10.1016/j.compag.2018.03.032.",
        "[4] D. P. Hughes and M. Salathé, \"An open access repository of images on plant health to enable the development of mobile disease diagnostics,\" arXiv preprint arXiv:1511.08060, Nov. 2015. Available: https://arxiv.org/abs/1511.08060",
        "[5] A. Paszke et al., \"PyTorch: An Imperative Style, High-Performance Deep Learning Library,\" Advances in Neural Information Processing Systems (NeurIPS), vol. 32, pp. 8024–8035, 2019. Available: https://pytorch.org/docs/stable/",
        "[6] F. Pedregosa et al., \"Scikit-learn: Machine Learning in Python,\" Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011. Available: https://scikit-learn.org/stable/",
        "[7] G. Bradski, \"The OpenCV Library,\" Dr. Dobb's Journal of Software Tools, 2000. Available: https://docs.opencv.org/",
        "[8] D. P. Kingma and J. Ba, \"Adam: A Method for Stochastic Optimization,\" in Proc. ICLR, May 2015.",
        "[9] K. He, X. Zhang, S. Ren, and J. Sun, \"Delving Deep into Rectifiers: Surpassing Human-Level Performance on ImageNet Classification,\" in Proc. IEEE ICCV, pp. 1026–1034, 2015.",
        "[10] X. Glorot and Y. Bengio, \"Understanding the difficulty of training deep feedforward neural networks,\" in Proc. AISTATS, pp. 249–256, 2010.",
    ]
    for r in refs:
        add_para(doc, r, align=WD_ALIGN_PARAGRAPH.LEFT)

    # ==========================================================
    # APPENDIX - GITHUB REPOSITORY LINK
    # ==========================================================
    add_chapter(doc, "APPENDIX – GITHUB REPOSITORY LINK", page_break=True)
    add_para(
        doc,
        "Target Repository Name: agrivisionai\n"
        "GitHub Repository URL: https://github.com/Thejas992005/agrivisionai\n"
        "Local Git Branch: main (tracks Python scripts, Jupyter Notebook, saved checkpoints, and complete documentation; bulk PlantVillage dataset excluded via .gitignore).\n"
        "Reference Original Colab Notebook (from README.md): https://colab.research.google.com/drive/1d3mVcoinztULLif3DzTMcbcA7KGha14W?usp=sharing\n\n"
        "Quick Run Commands:\n"
        "1. Launch Web App: python app.py  ->  Open http://127.0.0.1:5000\n"
        "2. Desktop Predictor: python predict.py\n"
        "3. Reproduce Experiments: python Project_Documentation/scripts/run_experiments.py",
        align=WD_ALIGN_PARAGRAPH.LEFT,
    )

    doc.save(DOCX_PATH)
    print("[DONE] Saved Word report to", DOCX_PATH)


def export_pdf_via_word():
    import win32com.client
    from pypdf import PdfReader

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(os.path.abspath(DOCX_PATH))
        doc.Fields.Update()
        for toc in doc.TablesOfContents:
            toc.Update()
        doc.Save()
        doc.ExportAsFixedFormat(
            OutputFileName=os.path.abspath(PDF_PATH),
            ExportFormat=17,
            OpenAfterExport=False,
            OptimizeFor=0,
        )
        doc.Close(False)
    finally:
        word.Quit()

    reader = PdfReader(PDF_PATH)
    print(f"[DONE] Exported PDF to {PDF_PATH} | Total Pages: {len(reader.pages)}")


if __name__ == "__main__":
    build_report()
    export_pdf_via_word()
