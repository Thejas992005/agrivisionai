import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DOC_DIR = os.path.join(ROOT_DIR, "Project_Documentation")
OUT_PDF = os.path.join(DOC_DIR, "Viva_Questions_and_Answers.pdf")

QA_LIST = [
    ("1. What is an Artificial Neural Network (ANN) and a Multilayer Perceptron (MLP)?",
     "An ANN is a computational model inspired by biological neurons where weighted inputs are summed with a bias and passed through a non-linear activation function. An MLP is a feedforward ANN with an input layer, one or more fully connected hidden layers, and an output layer trained via backpropagation. In our project, we implemented TomatoMLP (3072 -> 512 -> 256 -> 128 -> 10) as an ANN/MLP baseline."),
    ("2. Describe the neural network architectures used in this project.",
     "We evaluated two architectures on the same 10-class Tomato dataset: (a) an ANN/MLP baseline (TomatoMLP: 3,072 flattened RGB inputs, hidden layers 512-256-128 with BatchNorm1d, ReLU, Dropout 0.3, and 10 outputs; 1,740,682 trainable parameters) and (b) our primary model PlantDiseaseCNN (5 Conv2d layers across 3 blocks with 32, 64, 64, 128, and 128 filters, BatchNorm2d, MaxPool2d, Dropout2d 0.25, AdaptiveAvgPool2d(4x4), Linear 2048->512, Dropout 0.5, and Linear 512->10; 1,333,834 trainable parameters)."),
    ("3. Why did PlantDiseaseCNN (85.75%) outperform the MLP baseline (60.00%)?",
     "Flattening an image into a 1D vector for an MLP destroys 2D spatial relationships between neighboring pixels and makes the model sensitive to shifts. Convolutional layers use weight-sharing 3x3 kernels to extract local spatial patterns such as lesions, spots, and leaf edges with fewer parameters (1.33M vs 1.74M) and stronger generalization."),
    ("4. Which activation functions were used and why?",
     "Hidden layers use ReLU (f(x) = max(0, x)) because it avoids vanishing gradients for positive activations and computes quickly. The output layer uses Softmax at inference time to convert raw logits into class probabilities summing to 1.0. In Chapter 7, we also experimented with Tanh and Sigmoid."),
    ("5. Why did Sigmoid perform poorly (32.19% val accuracy) compared to ReLU (50.94%)?",
     "Sigmoid squashes inputs into (0, 1) with a maximum derivative of 0.25. Across multiple hidden layers, multiplying gradients <= 0.25 causes severe vanishing gradients, slowing weight updates in earlier layers."),
    ("6. What weight initialization techniques were used?",
     "For ReLU layers, we applied He (Kaiming) Normal initialization (kaiming_normal_), which scales variance by 2/n_in to account for ReLU zeroing negative values. For Tanh/Sigmoid/output layers, we used Xavier (Glorot) Uniform initialization (xavier_uniform_), with biases initialized to zero."),
    ("7. Explain forward propagation in your model.",
     "In forward propagation, an input tensor X (normalized RGB image) passes sequentially through linear/convolutional transformations z = W*x + b, batch normalization, activation functions a = f(z), and pooling/dropout layers until producing 10 output logits corresponding to the 10 Tomato classes."),
    ("8. Explain backpropagation and how weights are updated.",
     "After the forward pass computes Cross-Entropy Loss L, backpropagation applies the chain rule from the output layer backward to compute partial derivatives dL/dW and dL/db for every layer. The optimizer then updates weights in the opposite direction of the gradient to minimize loss."),
    ("9. Which loss function was used and what is its formula?",
     "We used PyTorch CrossEntropyLoss (combining LogSoftmax and Negative Log-Likelihood), defined for multi-class classification as L = -sum_{c=1}^{C} y_c * log(p_c), where p_c is the Softmax probability of class c and y_c is 1 for the true class."),
    ("10. Which optimizer and learning rate were used?",
     "We used the Adam (Adaptive Moment Estimation) optimizer with a primary learning rate of 0.001 (1e-3). Adam maintains adaptive per-parameter first and second moment estimates of gradients, providing faster and more stable convergence than plain SGD."),
    ("11. What happened during the Learning Rate experiment (0.01 vs 0.001 vs 0.0001)?",
     "On the 128-64 MLP, lr=0.01 reached 50.00% val accuracy (val loss 2.0313), lr=0.001 reached 50.31% (val loss 1.6010), and lr=0.0001 achieved 54.37% (val loss 1.3893) because smaller steps reduced overfitting to the 1,280 training samples."),
    ("12. What did the Hidden Layers and Neurons experiment demonstrate?",
     "With LR=0.001 and 20 epochs, a 1-layer MLP (64 neurons) severely overfit (97.11% train vs 42.50% val). Expanding capacity to 2 layers (128-64 -> 50.31%), 3 layers (256-128-64 -> 50.94%), and 512-256-128 (60.94% val accuracy, 1.3565 val loss) improved feature representation."),
    ("13. What did the Epochs experiment (10 vs 20 vs 30) reveal?",
     "At 10 epochs, the 256-128-64 MLP underfit (42.81% val accuracy). At 20 epochs, val accuracy peaked at 50.94% (val loss 1.4674). By 30 epochs, training accuracy hit 95.00% while val accuracy dropped to 34.69% (val loss 3.3903), demonstrating classic overfitting."),
    ("14. How did you preprocess the dataset images?",
     "Images are read with OpenCV (cv2.imread), verified non-corrupt, converted from BGR to RGB, resized to 128x128 (CNN) or 32x32 (MLP), normalized from [0, 255] to [0.0, 1.0] float32, and transposed to NCHW tensor format for PyTorch."),
    ("15. How were class labels encoded?",
     "String directory labels (e.g., Tomato___Early_blight) were mapped to integers 0 through 9 using scikit-learn LabelEncoder, saved to outputs/label_encoder.pkl so inference maps predicted indices back to human-readable disease names."),
    ("16. How did you split the dataset and prevent data leakage?",
     "From the 2,000 balanced Tomato images (200 per class), 20% (400 images, 40/class) were held out via stratified split (random_state=42) strictly for final testing. The remaining 1,600 images were split 80/20 into 1,280 training (64%) and 320 validation (16%) images for hyperparameter tuning."),
    ("17. What data cleaning checks were performed?",
     "All 2,000 subset images were verified for readability via cv2.imread (0 corrupted), uniform dimensions (all 2,000 were 256x256x3), valid file extensions (.jpg/.jpeg), and MD5 hash uniqueness (0 exact duplicates)."),
    ("18. What is overfitting and how was it mitigated in PlantDiseaseCNN?",
     "Overfitting occurs when a model memorizes training examples instead of generalizing to unseen images. We mitigated it using Batch Normalization (2D and 1D), Dropout2d (0.25) in conv blocks, Dropout (0.5) in the dense layer, and random horizontal flip augmentation during training."),
    ("19. Define Accuracy, Precision, Recall, and F1-Score.",
     "Accuracy = (TP+TN)/Total. Precision = TP/(TP+FP) measures how many predicted positives are truly positive. Recall = TP/(TP+FN) measures how many actual diseased leaves are detected. F1-Score = 2*(Precision*Recall)/(Precision+Recall) is their harmonic mean."),
    ("20. What were the final test metrics of PlantDiseaseCNN on the 400 held-out images?",
     "Test Accuracy = 85.75% (343/400 correct), Weighted Precision = 86.53%, Weighted Recall = 85.75%, Weighted F1-Score = 85.19%."),
    ("21. Which Tomato classes performed best and worst?",
     "Best: Tomato_mosaic_virus (F1 = 0.9524, 100% recall), Tomato_Yellow_Leaf_Curl_Virus (F1 = 0.9630), and healthy (F1 = 0.9620, 97.44% precision). Worst: Early_blight (45% recall, F1 = 0.5902), often confused with Spider_mites (7 cases) and Target_Spot (6 cases)."),
    ("22. Why is a Confusion Matrix useful beyond overall accuracy?",
     "Overall accuracy hides per-class weaknesses. The 10x10 confusion matrix reveals exact misclassification pairs—such as Early blight being confused with visually similar foliar spot/mite classes—guiding targeted data augmentation or class balancing."),
    ("23. How does the web application (app.py) work end-to-end?",
     "app.py runs a Python ThreadingHTTPServer on 127.0.0.1:5000. The HTML/JS frontend lets users drag-and-drop or browse an image, converts it to Base64, and sends a POST /predict JSON request. The backend decodes the image via OpenCV, resizes to 128x128, normalizes, runs PlantDiseaseCNN, and returns the disease label, confidence %, Healthy/Diseased status, and Top-3 probabilities."),
    ("24. How did you preserve model compatibility between FastTomatoCNN and PlantDiseaseCNN in app.py?",
     "app.py inspects the saved checkpoint keys in plant_disease_cnn.pth at startup: if 'features.13.weight' is present, it instantiates the 5-block PlantDiseaseCNN (128x128); otherwise it loads FastTomatoCNN (64x64)."),
    ("25. What are the main limitations of the current system?",
     "(1) Trained on 200 images/class (2,000 of 18,160 Tomato images) due to CPU constraints; (2) PlantVillage uses uniform laboratory backgrounds, so real-world field photos with cluttered backgrounds or shadows may reduce accuracy; (3) Supports only 10 Tomato classes; (4) High confidence does not substitute for expert agronomic diagnosis."),
    ("26. What future enhancements would you propose?",
     "Training on all 18,160 Tomato images (and all 38 PlantVillage classes) with GPU acceleration, applying transfer learning (MobileNetV2/EfficientNet), adding Grad-CAM visual explanations to highlight infected leaf regions, and deploying as a mobile/cloud app for farmers."),
]


def build_pdf():
    doc = SimpleDocTemplate(
        OUT_PDF,
        pagesize=A4,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.8 * inch,
        bottomMargin=0.8 * inch,
    )
    styles = getSampleStyleSheet()
    title_st = ParagraphStyle(
        "TitleSt",
        parent=styles["Title"],
        fontName="Times-Bold",
        fontSize=16,
        spaceAfter=6,
        textColor=colors.HexColor("#14532d"),
    )
    sub_st = ParagraphStyle(
        "SubSt",
        parent=styles["Normal"],
        fontName="Times-Roman",
        fontSize=11,
        alignment=1,
        spaceAfter=16,
        textColor=colors.HexColor("#334155"),
    )
    q_st = ParagraphStyle(
        "QSt",
        parent=styles["Normal"],
        fontName="Times-Bold",
        fontSize=11.5,
        leading=15,
        spaceBefore=8,
        spaceAfter=3,
        textColor=colors.HexColor("#0f172a"),
    )
    a_st = ParagraphStyle(
        "ASt",
        parent=styles["Normal"],
        fontName="Times-Roman",
        fontSize=11,
        leading=15,
        spaceAfter=8,
        alignment=4,
    )

    story = [
        Paragraph("VIVA QUESTIONS AND ANSWERS", title_st),
        Paragraph(
            "AIC205A – Machine Learning-II | Plant Disease Detection and Classification Using Neural Networks<br/>"
            "Ramaiah University of Applied Sciences – Dept. of CSE (B.Tech. AI &amp; ML)",
            sub_st,
        ),
    ]
    for q, a in QA_LIST:
        story.append(Paragraph(q, q_st))
        story.append(Paragraph(a, a_st))

    doc.build(story)
    print("[DONE] Viva PDF created at", OUT_PDF)


if __name__ == "__main__":
    build_pdf()
