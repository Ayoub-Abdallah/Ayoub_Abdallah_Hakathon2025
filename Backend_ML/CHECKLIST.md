# 📋 Fake News Detection - Execution Checklist

Use this checklist to ensure you run the project correctly step-by-step.

---

## ✅ Pre-Flight Checklist

- [ ] Python 3.8+ installed (`python3 --version`)
- [ ] Git repository cloned/accessed
- [ ] Terminal/command prompt open in project root
- [ ] `true.csv` file ready
- [ ] `fake.csv` file ready

---

## 🔧 Setup Phase

### 1. Environment Setup
- [ ] Run `./setup.sh` (Linux/Mac) or manually create venv
- [ ] Activate virtual environment: `source venv/bin/activate`
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Download NLTK data (script handles this, or run manually)

### 2. Dataset Preparation
- [ ] Copy `true.csv` to `dataset/` folder
- [ ] Copy `fake.csv` to `dataset/` folder
- [ ] Verify CSV format (has text/title column)
- [ ] Check file encoding (should be UTF-8)

---

## 📓 Notebook Execution Phase

### Notebook 01: Exploratory Data Analysis
- [ ] Launch Jupyter: `jupyter notebook`
- [ ] Open `notebooks/01_eda.ipynb`
- [ ] Run all cells (Runtime > Run All or Shift+Enter through each)
- [ ] **Verify outputs**:
  - [ ] `dataset/merged.csv` created
  - [ ] Class distribution printed
  - [ ] 6+ plots generated in `artifacts/plots/`
- [ ] **Check for errors** - fix any missing columns/data issues
- [ ] **Review**: Dataset shape, imbalance ratio, text statistics

**Estimated time**: 5-10 minutes

---

### Notebook 02: SWOT & Imbalance Mitigation
- [ ] Open `notebooks/02_eda_swot_imbalance.ipynb`
- [ ] Run all cells
- [ ] **Verify outputs**:
  - [ ] SWOT table displayed
  - [ ] Imbalance ratio calculated
  - [ ] Resampled datasets created (SMOTE, ADASYN, etc.)
  - [ ] Before/after plots generated
- [ ] **Review**: Chosen mitigation strategy and rationale

**Estimated time**: 3-5 minutes

---

### Notebook 03: Preprocessing & Features
- [ ] Open `notebooks/03_preprocessing_and_features.ipynb`
- [ ] Run all cells
- [ ] **Verify outputs**:
  - [ ] Text cleaning applied
  - [ ] TF-IDF vectorizer created
  - [ ] Feature matrix shape printed
  - [ ] `artifacts/tfidf_vectorizer*.pkl` saved
  - [ ] `artifacts/feature_scaler*.pkl` saved
- [ ] **Review**: Feature dimensions, vocabulary size

**Estimated time**: 3-5 minutes

---

### Notebook 04: Model Training ⚡ (Most Important)
- [ ] Open `notebooks/04_classical_models_training.ipynb`
- [ ] Run all cells
- [ ] **Verify outputs**:
  - [ ] Models training (this takes longest)
  - [ ] Hyperparameter search results printed
  - [ ] Best parameters displayed
  - [ ] Validation scores reported
  - [ ] `artifacts/logistic_regression_best*.pkl` saved
  - [ ] `artifacts/linear_svc_best*.pkl` saved
  - [ ] `artifacts/best_model*.pkl` saved
  - [ ] Learning curves plotted
- [ ] **Check**: Validation accuracy, F1 score
- [ ] **If <95% accuracy**: Note reasons and document next steps

**Estimated time**: 10-20 minutes (depends on dataset size)

---

### Notebook 05: Evaluation & Explainability
- [ ] Open `notebooks/05_model_evaluation_and_explainability.ipynb`
- [ ] Run all cells
- [ ] **Verify outputs**:
  - [ ] Test set metrics printed
  - [ ] Confusion matrix displayed
  - [ ] ROC curve plotted
  - [ ] PR curve plotted
  - [ ] SHAP summary plot generated
  - [ ] LIME explanations saved (HTML files)
- [ ] **Review**: Test accuracy, false positive/negative rates

**Estimated time**: 5-10 minutes

---

### Notebook 06: Deployment & Reporting
- [ ] Open `notebooks/06_model_deployment_and_report.ipynb`
- [ ] Run all cells
- [ ] **Verify outputs**:
  - [ ] Inference demo works on sample texts
  - [ ] `reports/results.md` generated
  - [ ] `reports/methodology.md` created
- [ ] **Review**: Final metrics summary

**Estimated time**: 2-3 minutes

---

## 🌐 Web Application Phase

### Launch Streamlit App
- [ ] Ensure notebooks 1-4 completed successfully
- [ ] Models saved to `artifacts/`
- [ ] Run: `streamlit run app/app.py`
- [ ] Browser opens automatically (or go to http://localhost:8501)
- [ ] **Test the app**:
  - [ ] Enter sample text
  - [ ] Get prediction
  - [ ] View confidence score
  - [ ] Check top features display
  - [ ] Try Arabizi/Arabic sample (if applicable)

**Estimated time**: 2 minutes

---

## 📊 Results Verification

### Check Artifacts Directory
- [ ] `artifacts/plots/` contains 15+ PNG files
- [ ] `artifacts/explanations/` contains SHAP/LIME outputs
- [ ] `artifacts/*.pkl` contains 3+ model files
- [ ] `dataset/merged.csv` exists

### Check Reports Directory
- [ ] `reports/results.md` exists and has metrics
- [ ] `reports/methodology.md` exists

### Performance Checklist
- [ ] Accuracy reported (target: >95%)
- [ ] F1 score reported (target: >0.93)
- [ ] AUC-ROC reported (target: >0.97)
- [ ] Confusion matrix analyzed
- [ ] SHAP feature importance reviewed

---

## 🐛 Troubleshooting Checklist

If you encounter errors:

### Common Issues
- [ ] **Import errors**: Activate venv, reinstall requirements
- [ ] **File not found**: Run previous notebooks first
- [ ] **Memory errors**: Reduce `max_features` in TF-IDF
- [ ] **Slow training**: Use smaller dataset sample for testing
- [ ] **SHAP errors**: Update to shap==0.41.0
- [ ] **Low accuracy**: 
  - [ ] Check data quality
  - [ ] Verify text column name
  - [ ] Try different class balancing
  - [ ] Increase max_features

### Debugging Steps
1. [ ] Check Python version (3.8+)
2. [ ] Verify all dependencies installed
3. [ ] Check dataset format and encoding
4. [ ] Review error messages carefully
5. [ ] Consult README.md troubleshooting section

---

## 📝 Documentation Checklist

Before submission/presentation:

- [ ] All notebooks executed without errors
- [ ] All plots saved and reviewed
- [ ] README.md reviewed
- [ ] PROJECT_SUMMARY.md reviewed
- [ ] Metrics documented in `reports/results.md`
- [ ] Methodology explained
- [ ] Known limitations documented
- [ ] Future work outlined

---

## 🎯 Final Pre-Presentation Checklist

- [ ] Run all notebooks top-to-bottom (fresh kernel)
- [ ] Verify all artifacts generated
- [ ] Test web app with live examples
- [ ] Prepare explanation of:
  - [ ] Dataset characteristics
  - [ ] Chosen mitigation strategy
  - [ ] Model selection rationale
  - [ ] Performance results
  - [ ] Key findings from SHAP/LIME
- [ ] Screenshots of:
  - [ ] Key visualizations
  - [ ] Web app interface
  - [ ] Performance metrics
- [ ] Backup trained models (in case of demo failure)

---

## ⏱️ Total Time Estimate

- **Setup**: 10 minutes
- **Data preparation**: 5 minutes
- **Notebook execution**: 30-45 minutes
- **App testing**: 5 minutes
- **Review & documentation**: 10 minutes

**Total**: ~60-75 minutes for first complete run

---

## ✅ Success Criteria

You're ready when:

✓ All 6 notebooks run without errors  
✓ Merged dataset created  
✓ Models trained and saved  
✓ Performance metrics documented  
✓ Web app launches and works  
✓ Visualizations generated and saved  
✓ SHAP/LIME explanations available  

---

**Good luck! 🚀**

*If any step fails, refer to QUICKSTART.md or README.md for detailed troubleshooting.*
