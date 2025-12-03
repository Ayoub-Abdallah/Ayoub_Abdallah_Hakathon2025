# Quick Start Guide - Fake News Detection

## 🚀 Getting Started in 5 Minutes

### Step 1: Setup Environment

```bash
# Run the setup script
./setup.sh

# Or manually:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 2: Prepare Data

Place your datasets in the `dataset/` folder:
- `dataset/true.csv` - credible news articles
- `dataset/fake.csv` - fake news articles

**Expected CSV format:**
- Columns: `title`, `text`, `subject`, `date` (at minimum: one text column)

### Step 3: Run the Pipeline

#### Option A: Interactive Notebooks (Recommended for first-time)

```bash
jupyter notebook
```

Then run notebooks in order:
1. `01_eda.ipynb` - Explore the data
2. `02_eda_swot_imbalance.ipynb` - Handle imbalance
3. `03_preprocessing_and_features.ipynb` - Extract features
4. `04_classical_models_training.ipynb` - Train models
5. `05_model_evaluation_and_explainability.ipynb` - Evaluate
6. `06_model_deployment_and_report.ipynb` - Deploy

#### Option B: Python Scripts (Quick)

```python
# Quick training script
from src.utils.dataset_loader import load_split_merge, stratified_split
from src.models.classical_models import *
from src.io.artifacts import save_model

# Load data
df = load_split_merge('dataset/')
train_df, val_df, test_df = stratified_split(df)

# Train model
model = create_logistic_regression_model(class_weight='balanced')
pipeline = build_tfidf_pipeline(model)
pipeline.fit(train_df['text'], train_df['label'])

# Save
save_model(pipeline, 'best_model', 'artifacts/')
```

#### Option C: Web Application (Interactive Demo)

```bash
# After training models (run notebooks 1-4 first)
streamlit run app/app.py
```

---

## 📊 Expected Outputs

After running all notebooks, you should have:

### Artifacts
- `artifacts/merged.csv` - Combined dataset
- `artifacts/*.pkl` - Trained models
- `artifacts/plots/*.png` - 15+ visualizations
- `artifacts/explanations/*.html` - SHAP/LIME outputs

### Reports
- `reports/results.md` - Performance summary
- `reports/methodology.md` - Technical documentation

---

## 🎯 Key Performance Goals

| Metric | Target | How to Achieve |
|--------|--------|----------------|
| Accuracy | >95% | Hyperparameter tuning, feature engineering |
| F1 Score | >0.93 | Class balancing, SMOTE/ADASYN |
| AUC-ROC | >0.97 | Probability calibration, ensemble methods |

**If targets not met**, try:
1. Increase `max_features` in TF-IDF (try 10,000+)
2. Add more linguistic features (POS tags, readability)
3. Use ensemble methods (VotingClassifier)
4. Collect more training data

---

## 🛠️ Troubleshooting

### Issue: `ModuleNotFoundError`
```bash
# Ensure you're in the virtual environment
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: `FileNotFoundError: merged.csv`
```bash
# Run notebook 01_eda.ipynb first to create merged.csv
jupyter notebook notebooks/01_eda.ipynb
```

### Issue: Low accuracy (<90%)
1. Check for data leakage (test set contamination)
2. Verify text column is being used correctly
3. Examine confusion matrix for class-specific issues
4. Try different class balancing strategies

### Issue: SHAP/LIME errors
```bash
# Install specific versions
pip install shap==0.41.0 lime==0.2.0.1
```

---

## 📈 Performance Optimization

### Speed Up Training
```python
# Use Linear models instead of kernelized
from sklearn.svm import LinearSVC  # instead of SVC

# Reduce features
vectorizer = TfidfVectorizer(max_features=3000)  # instead of 10000

# Use RandomizedSearchCV instead of GridSearchCV
```

### Improve Accuracy
```python
# Ensemble multiple models
from sklearn.ensemble import VotingClassifier

ensemble = VotingClassifier([
    ('lr', best_lr),
    ('svm', best_svm)
], voting='soft')
```

---

## 📚 Additional Resources

- **Documentation**: See `README.md` for full details
- **Notebooks**: Each has detailed markdown explanations
- **Source Code**: Well-commented modules in `src/`

---

## 🆘 Need Help?

1. Check `README.md` for detailed instructions
2. Review notebook markdown cells for explanations
3. Examine error messages carefully
4. Verify dataset format matches expectations

---

**Happy Detecting! 🔍**
