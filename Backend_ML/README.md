# Fake News Detection System
## Professional ML Pipeline for Credibility Classification

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.0+-orange.svg)](https://scikit-learn.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Notebooks](#notebooks)
- [Methodology](#methodology)
- [Results](#results)
- [Web Application](#web-application)
- [Contributing](#contributing)

---

## 🎯 Overview

This project implements a **professional-grade fake news detection system** using classical machine learning techniques. Built for the National Hackathon (December 2025), it demonstrates best practices in:

- Comprehensive Exploratory Data Analysis (EDA)
- Class imbalance mitigation strategies
- Hyperparameter optimization
- Model explainability (SHAP/LIME)
- Production-ready deployment pipeline

### Key Technologies

- **Models**: Logistic Regression, SVM (Linear & RBF), SGDClassifier
- **Features**: TF-IDF + handcrafted linguistic features
- **Evaluation**: ROC/PR curves, confusion matrices, cross-validation
- **Explainability**: SHAP feature importance, LIME local explanations

---

## ✨ Features

✅ **Complete ML Pipeline**: From raw data to deployment  
✅ **Class Imbalance Handling**: SMOTE, ADASYN, class weighting  
✅ **Hyperparameter Tuning**: GridSearch & RandomizedSearch with stratified CV  
✅ **Rich Visualizations**: 15+ publication-quality plots  
✅ **Model Explainability**: SHAP/LIME for interpretable predictions  
✅ **Multi-language Support**: English, Arabic, Darija, Arabizi preprocessing  
✅ **Web Interface**: Interactive Streamlit app for inference

---

## 📁 Project Structure

```
inner_peace/
├── notebooks/                    # Jupyter notebooks (step-by-step pipeline)
│   ├── 01_eda.ipynb             # Exploratory Data Analysis
│   ├── 02_eda_swot_imbalance.ipynb  # SWOT & imbalance mitigation
│   ├── 03_preprocessing_and_features.ipynb  # Feature engineering
│   ├── 04_classical_models_training.ipynb   # Model training & tuning
│   ├── 05_model_evaluation_and_explainability.ipynb  # Evaluation
│   └── 06_model_deployment_and_report.ipynb  # Deployment demo
│
├── src/                          # Source code modules
│   ├── utils/
│   │   └── dataset_loader.py    # Data loading & splitting
│   ├── preprocessing/
│   │   ├── english_cleaner.py   # Text cleaning
│   │   ├── text_features.py     # Feature extraction
│   │   └── arabizi_transliterator.py  # Arabic/Arabizi handling
│   ├── models/
│   │   ├── classical_models.py  # Model definitions & pipelines
│   │   └── sgd_training.py      # SGD with epoch tracking
│   ├── eval/
│   │   └── metrics.py           # Evaluation metrics & plots
│   └── io/
│       └── artifacts.py         # Model persistence utilities
│
├── dataset/                      # Data directory
│   ├── true.csv                 # True news dataset (place here)
│   ├── fake.csv                 # Fake news dataset (place here)
│   └── merged.csv               # Generated merged dataset
│
├── artifacts/                    # Saved models & results
│   ├── plots/                   # All generated visualizations
│   ├── explanations/            # SHAP/LIME artifacts
│   └── *.pkl                    # Trained models, vectorizers, scalers
│
├── reports/                      # Auto-generated reports
│   ├── results.md               # Performance summary
│   └── methodology.md           # Project methodology
│
├── app/                          # Web application
│   └── app.py                   # Streamlit interface
│
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

---

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup Steps

1. **Clone or navigate to the project directory**:
   ```bash
   cd /home/ayoub/Hakathon_Dec2025/inner_peace
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\\Scripts\\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Download NLTK data** (for text processing):
   ```python
   python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt')"
   ```

5. **Prepare dataset**:
   - Place `true.csv` and `fake.csv` in the `dataset/` directory
   - Files should contain columns: `title`, `text`, `subject`, `date` (adjust based on your data)

---

## 🏁 Quick Start

### Option 1: Run All Notebooks Sequentially

Execute notebooks in order:

```bash
jupyter notebook notebooks/01_eda.ipynb
# Then proceed with 02, 03, 04, 05, 06...
```

### Option 2: Use Python Scripts

```python
# Load and merge datasets
from src.utils.dataset_loader import load_split_merge, stratified_split

df = load_split_merge(dataset_dir='dataset/')
train_df, val_df, test_df = stratified_split(df)

# Train a model
from src.models.classical_models import create_logistic_regression_model, build_tfidf_pipeline

model = create_logistic_regression_model(C=1.0, class_weight='balanced')
pipeline = build_tfidf_pipeline(model)
pipeline.fit(train_df['text'], train_df['label'])

# Evaluate
from src.eval.metrics import compute_metrics

y_pred = pipeline.predict(test_df['text'])
y_proba = pipeline.predict_proba(test_df['text'])[:, 1]
metrics = compute_metrics(test_df['label'], y_pred, y_proba)
print(metrics)
```

### Option 3: Launch Web App

```bash
streamlit run app/app.py
```

---

## 📓 Notebooks

### 1. **01_eda.ipynb** - Exploratory Data Analysis
- Load and merge `true.csv` + `fake.csv`
- Class distribution analysis
- Text length statistics (chars, words)
- N-gram frequency analysis (uni/bigrams)
- Word clouds visualization
- Statistical hypothesis testing

**Outputs**: `merged.csv`, 6+ visualization plots

---

### 2. **02_eda_swot_imbalance.ipynb** - SWOT & Imbalance Mitigation
- SWOT analysis of dataset
- Quantify class imbalance impact
- Implement mitigation strategies:
  - Class weights
  - RandomOverSampler
  - SMOTE
  - ADASYN
  - Text augmentation (back-translation placeholder)
- Compare strategies experimentally

**Outputs**: SWOT tables, resampled datasets

---

### 3. **03_preprocessing_and_features.ipynb** - Feature Engineering
- Text cleaning pipeline (HTML removal, URL removal, contractions)
- TF-IDF vectorization (unigrams + bigrams)
- Handcrafted features:
  - char_count, word_count, avg_word_len
  - punctuation_count, uppercase_ratio, digit_count
  - stopword_ratio, sentiment (VADER)
  - exclamation/question counts
- Save vectorizer and scaler

**Outputs**: `tfidf_vectorizer.pkl`, `feature_scaler.pkl`

---

### 4. **04_classical_models_training.ipynb** - Model Training
- Split data: 70% train / 15% val / 15% test (stratified)
- Train models:
  - **Logistic Regression**: L1/L2 regularization
  - **Linear SVM**: Hinge loss with class weighting
  - **RBF SVM**: Kernel trick with probability calibration
  - **SGDClassifier**: Epoch-wise loss tracking
- Hyperparameter tuning (GridSearch/RandomizedSearch)
- Learning curves (train/val score vs training size)
- Learning rate experiments (SGD)
- **Goal**: Achieve >95% accuracy (or document limitations)

**Outputs**: Trained models (`.pkl`), hyperparameter search results, learning curve plots

---

### 5. **05_model_evaluation_and_explainability.ipynb** - Evaluation
- Test set evaluation
- Confusion matrices (heatmaps)
- ROC & Precision-Recall curves
- Per-class precision/recall/F1
- Model comparison table
- **SHAP explanations**: Feature importance
- **LIME explanations**: Sample predictions (6+ examples)

**Outputs**: ROC/PR curves, confusion matrices, SHAP/LIME plots

---

### 6. **06_model_deployment_and_report.ipynb** - Deployment & Reporting
- Load best model for inference
- Demo on new examples (English + Arabic/Arabizi)
- Auto-generate `reports/results.md`
- Create `reports/methodology.md`
- Export final metrics to CSV

**Outputs**: `results.md`, `methodology.md`, demo predictions

---

## 🔬 Methodology

### Data Preparation
1. Merge `true.csv` (label=0) and `fake.csv` (label=1)
2. Stratified split: 70/15/15 (train/val/test)
3. Handle class imbalance (SMOTE, class weights, etc.)

### Feature Engineering
- **TF-IDF**: Unigrams + bigrams, max_features=5000
- **Linguistic Features**: 11 handcrafted metrics
- **Scaling**: StandardScaler for numerical features

### Model Training
- **Algorithms**: Logistic Regression, Linear SVM, RBF SVM, SGDClassifier
- **Optimization**: GridSearchCV with StratifiedKFold (5-fold)
- **Metrics**: F1-score, accuracy, precision, recall, AUC-ROC

### Evaluation
- Confusion matrix analysis
- ROC & PR curves
- Cross-validation scores
- SHAP/LIME for explainability

---

## 📊 Results

*(Results will be populated after running notebooks)*

| Model | Accuracy | Precision | Recall | F1 | AUC-ROC |
|-------|----------|-----------|--------|-------|---------|
| Logistic Regression | TBD | TBD | TBD | TBD | TBD |
| Linear SVM | TBD | TBD | TBD | TBD | TBD |
| RBF SVM | TBD | TBD | TBD | TBD | TBD |
| SGD (Logistic) | TBD | TBD | TBD | TBD | TBD |

**Best Model**: TBD after hyperparameter tuning

### Key Findings

- Class imbalance ratio: TBD
- Most important features (SHAP): TBD
- Optimal hyperparameters: TBD

---

## 🌐 Web Application

Launch the Streamlit app for interactive predictions:

```bash
streamlit run app/app.py
```

**Features**:
- Text input box for articles
- Auto-detection of Arabizi (transliteration)
- Prediction with confidence score
- Top influential features (SHAP)
- RTL support for Arabic text

---

## 📈 Performance Optimization Tips

1. **If accuracy < 95%**:
   - Increase `max_features` in TF-IDF (try 10,000+)
   - Add more handcrafted features (readability scores, POS tags)
   - Try ensemble methods (VotingClassifier, StackingClassifier)
   - Collect more training data
   - Use deep learning (BERT, RoBERTa) if resources allow

2. **Reduce training time**:
   - Use `LinearSVC` instead of `SVC` for large datasets
   - Reduce `max_features` or use `HashingVectorizer`
   - Use `RandomizedSearchCV` instead of `GridSearchCV`

3. **Handle Arabic/Darija better**:
   - Integrate real translation API (Google Translate, DeepL)
   - Use Arabic-specific NLP libraries (`camel-tools`, `pyarabic`)
   - Train separate models for Arabic vs. English

---

## 🤝 Contributing

This project was developed for the National Hackathon (December 2025). To extend or improve:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 👥 Authors

- **Senior Data Scientist** - Initial work and architecture
- **Hackathon Team** - December 2025

---

## 🙏 Acknowledgments

- Hackathon organizers for the challenge
- Scikit-learn community for excellent ML tools
- SHAP/LIME projects for interpretability frameworks

---

## 📧 Contact

For questions or issues, please open an issue in the repository or contact the team.

---

**Happy Fake News Detecting! 🔍📰**
