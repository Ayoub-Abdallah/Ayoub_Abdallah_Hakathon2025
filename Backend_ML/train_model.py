"""
Quick training script for Arabic Fake News Detection
Trains classical ML models on AFND dataset
"""

import sys
import os
import pickle
from pathlib import Path

import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.metrics import classification_report, accuracy_score, f1_score
from imblearn.over_sampling import SMOTE

from src.utils.dataset_loader import load_afnd_dataset, stratified_split

# Configuration
RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)

print("="*60)
print("ARABIC FAKE NEWS DETECTION - TRAINING PIPELINE")
print("="*60)

# Step 1: Load Data
print("\n[1/5] Loading AFND Dataset...")
df = load_afnd_dataset(
    source_json_path='AFND/source.json',
    dataset_dir='AFND/Dataset',
    exclude_undecided=True,
    shuffle=True,
    random_state=RANDOM_STATE
)

# Use 'text' column as main feature
TEXT_COLUMN = 'text'
print(f"Using column: {TEXT_COLUMN}")
print(f"Total samples: {len(df):,}")
print(f"Credible: {(df['label']==1).sum():,}")
print(f"Not Credible: {(df['label']==0).sum():,}")

# Step 2: Split Data
print("\n[2/5] Splitting dataset...")
train_df, val_df, test_df = stratified_split(
    df,
    train_size=0.7,
    val_size=0.15,
    test_size=0.15,
    random_state=RANDOM_STATE
)

X_train = train_df[TEXT_COLUMN]
y_train = train_df['label']
X_val = val_df[TEXT_COLUMN]
y_val = val_df['label']
X_test = test_df[TEXT_COLUMN]
y_test = test_df['label']

# Step 3: Feature Extraction
print("\n[3/5] Extracting TF-IDF features...")
vectorizer = TfidfVectorizer(
    max_features=5000,
    ngram_range=(1, 2),
    min_df=5,
    max_df=0.8,
    sublinear_tf=True
)

X_train_tfidf = vectorizer.fit_transform(X_train)
X_val_tfidf = vectorizer.transform(X_val)
X_test_tfidf = vectorizer.transform(X_test)

print(f"TF-IDF shape: {X_train_tfidf.shape}")
print(f"Vocabulary size: {len(vectorizer.vocabulary_):,}")

# Step 4: Handle Class Imbalance with SMOTE
print("\n[4/5] Applying SMOTE for class balance...")
print(f"Before SMOTE - Credible: {(y_train==1).sum():,}, Not Credible: {(y_train==0).sum():,}")

smote = SMOTE(random_state=RANDOM_STATE, k_neighbors=5)
X_train_balanced, y_train_balanced = smote.fit_resample(X_train_tfidf, y_train)

print(f"After SMOTE  - Credible: {(y_train_balanced==1).sum():,}, Not Credible: {(y_train_balanced==0).sum():,}")

# Step 5: Train Models
print("\n[5/5] Training models...")
print("-"*60)

models = {
    'Logistic Regression': LogisticRegression(
        max_iter=1000,
        random_state=RANDOM_STATE,
        n_jobs=-1
    ),
    'Linear SVM': LinearSVC(
        max_iter=1000,
        random_state=RANDOM_STATE
    )
}

results = {}
best_model = None
best_f1 = 0

for name, model in models.items():
    print(f"\nTraining {name}...")
    
    # Train
    model.fit(X_train_balanced, y_train_balanced)
    
    # Predict on validation set
    y_val_pred = model.predict(X_val_tfidf)
    
    # Metrics
    acc = accuracy_score(y_val, y_val_pred)
    f1 = f1_score(y_val, y_val_pred, average='weighted')
    
    results[name] = {
        'accuracy': acc,
        'f1_score': f1,
        'model': model
    }
    
    print(f"  Validation Accuracy: {acc:.4f}")
    print(f"  Validation F1-Score: {f1:.4f}")
    
    # Track best model
    if f1 > best_f1:
        best_f1 = f1
        best_model = (name, model)

# Evaluate best model on test set
print("\n" + "="*60)
print(f"BEST MODEL: {best_model[0]}")
print("="*60)

y_test_pred = best_model[1].predict(X_test_tfidf)
test_acc = accuracy_score(y_test, y_test_pred)
test_f1 = f1_score(y_test, y_test_pred, average='weighted')

print(f"\nTest Set Performance:")
print(f"  Accuracy: {test_acc:.4f}")
print(f"  F1-Score: {test_f1:.4f}")

print("\nDetailed Classification Report:")
print(classification_report(y_test, y_test_pred, 
                          target_names=['Not Credible', 'Credible']))

# Save artifacts
print("\nSaving models and artifacts...")
artifacts_dir = Path('artifacts')
artifacts_dir.mkdir(exist_ok=True)

# Save best model
with open(artifacts_dir / 'best_model.pkl', 'wb') as f:
    pickle.dump(best_model[1], f)

# Save vectorizer
with open(artifacts_dir / 'tfidf_vectorizer.pkl', 'wb') as f:
    pickle.dump(vectorizer, f)

# Save results
results_df = pd.DataFrame({
    'Model': list(results.keys()),
    'Validation_Accuracy': [r['accuracy'] for r in results.values()],
    'Validation_F1': [r['f1_score'] for r in results.values()]
})
results_df.to_csv(artifacts_dir / 'training_results.csv', index=False)

print(f"\n✓ Saved to {artifacts_dir}/")
print(f"  - best_model.pkl ({best_model[0]})")
print(f"  - tfidf_vectorizer.pkl")
print(f"  - training_results.csv")

print("\n" + "="*60)
print("TRAINING COMPLETE!")
print("="*60)
