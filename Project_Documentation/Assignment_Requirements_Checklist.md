# AIC205A Machine Learning-II — Assignment Requirements Compliance Checklist

**Project Title:** Plant Disease Detection and Classification Using Neural Networks (Tomato Leaf Disease Detector)  
**Report File:** `Project_Documentation/Plant_Disease_Classification_Report.pdf` (48 Pages)  
**Presentation File:** `Project_Documentation/Plant_Disease_Classification_Presentation.pptx` (15 Slides)  

| University Requirement | Report Chapter | Page Number | Supporting Evidence | Completion Status |
| :--- | :--- | :--- | :--- | :--- |
| Cover Page, Certificate, Declaration, Acknowledgement, Abstract, TOC | Front Matter | Pages 1–10 | Academic cover page, blank signature certificate template, declaration, ~170-word acknowledgement, ~270-word abstract, Word TOC, List of Figures, List of Tables, List of Abbreviations | Complete (Student Name / Reg. No. placeholders retained) |
| Problem statement and objectives | Chapter 1 | Pages 11–13 | Section 1.2 (Problem Statement), Section 1.4 (7 measurable objectives), scope & applications | Complete |
| Literature survey (2–3 relevant references) | Chapter 2 & Chapter 12 | Pages 14–16, 45 | Section 2.2 (Mohanty et al. 2016, Ferentinos 2018, Too et al. 2019 with verified DOIs), Table 2.1, IEEE references | Complete |
| Dataset description and source | Chapter 3 | Pages 17–18 | Section 3.1 (PlantVillage Hughes & Salathé 2015), Table 3.1 (Attributes), Table 3.2 (54,304 full / 18,160 Tomato / 2,000 subset counts), Figures 3.1–3.2 | Complete |
| Data preprocessing steps (cleaning, encoding, normalization, split) | Chapter 3 | Pages 18–20 | Sections 3.5–3.10 (0 corrupt/duplicate checks, RGB resize, `/ 255.0`, `LabelEncoder` Table 3.3, 64/16/20 stratified split Table 3.4, Figures 3.3–3.4) | Complete |
| System design, architecture & UML workflows | Chapter 4 | Pages 21–23 | Hardware/Software tables (Tables 4.1–4.2), System Architecture (Fig 4.1), Methodology Flowchart (Fig 4.2), Use Case & Activity Diagrams (Fig 4.3) | Complete |
| MLP/ANN architecture diagram & comparison | Chapter 5 | Pages 24–26 | Section 5.2 (`TomatoMLP` 512-256-128, Fig 5.1, Table 5.1) & Section 5.3 (`PlantDiseaseCNN`, Fig 5.2, Table 5.2) | Complete |
| Activation functions, weight initialization, loss, LR, backpropagation | Chapter 5 | Pages 26–28 | Sections 5.5–5.11 (`ReLU`/`Tanh`/`Sigmoid`/`Softmax`, Fig 5.3; He Normal / Xavier; Cross-Entropy; Backprop Fig 5.4; Adam `lr=0.001`; Table 5.3) | Complete |
| Python implementation & working web/CLI application | Chapter 6 & Appendix A | Pages 29–34, 46 | Listings 6.1–6.5 (`run_experiments.py`, `app.py`, `predict.py`), Pseudocode (Listing 6.6), 5 real Selenium screenshots (Figs 6.1–6.5) | Complete |
| Parameter experimentation (LR, hidden neurons/layers, epochs, activation) | Chapter 7 | Pages 35–37 | Sections 7.1–7.7, 13 controlled MLP experiments on Validation set (Table 7.1, Figure 7.1), `experiment_results.csv`, Best config (`EXP-ARCH4`) | Complete |
| Training & validation loss and accuracy graphs | Chapter 8 | Page 39 | Figure 8.3 (CNN 15-epoch curves), Figure 8.4 (MLP Loss curve), Figure 8.5 (MLP Accuracy curve) | Complete |
| Performance metrics (Accuracy, Precision, Recall, F1) | Chapter 8 | Pages 38, 40 | CNN: 85.75% Acc, 86.53% Prec, 85.75% Rec, 85.19% F1 (Table 8.1); MLP: 60.00% Acc (Table 8.2); Comparison (Table 8.3, Fig 8.6) | Complete |
| Confusion matrix | Chapter 8 | Page 39 | Annotated 10×10 Confusion Matrices for CNN (Fig 8.1) and MLP (Fig 8.2) + CSV exports | Complete |
| Testing, verification & sample predictions | Chapter 8 & Chapter 9 | Pages 40–42 | Sample predictions (Table 8.4, Fig 8.7) and 9 functional test cases (Table 9.1: 7 executed Passed, 2 error/empty UI cases marked Not Tested) | Complete |
| Results, analysis, misclassification & limitations | Chapter 10 | Page 43 | Sections 10.1–10.6 (CNN vs MLP gap, Early Blight overlap with Spider Mites/Target Spot, lab-to-field limitations) | Complete |
| Conclusion & future enhancements | Chapter 11 | Page 44 | Section 11.1 (Conclusion) and Section 11.2 (Full dataset, transfer learning, Grad-CAM, mobile deployment) | Complete |
| GitHub or Google Colab link | Appendix B | Page 41 | GitHub repo `https://github.com/Thejas992005/agrivisionai` (branch `main`) + original Colab link | Complete |
| Working demonstration & Viva preparation | Appendix C, D & Viva PDF | Pages 47–48 | User manual (`Project_Demo_Guide.md`), `Viva_Questions_and_Answers.pdf` (26 Q&As) | Complete |
| PowerPoint Presentation (12–15 slides) | Separate Deliverable | 15 Slides | `Plant_Disease_Classification_Presentation.pptx` covering Title to Conclusion with verified plots & screenshots | Complete |
