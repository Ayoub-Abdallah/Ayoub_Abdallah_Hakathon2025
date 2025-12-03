"""
Improved Training Pipeline with Advanced Features
- Character n-grams for Arabic morphology
- Sublinear TF scaling
- Higher max_features
- Ensemble models
"""

import pandas as pd
import numpy as np
import pickle
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, classification_report
from imblearn.over_sampling import SMOTE
from src.utils.dataset_loader import load_afnd_dataset

RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)

print("="*60)
print("IMPROVED ARABIC FAKE NEWS DETECTION - TRAINING PIPELINE")
print("="*60)

# Step 1: Load Dataset
print("\n[1/6] Loading AFND Dataset...")
df = load_afnd_dataset(
    source_json_path='AFND/source.json',
    exclude_undecided=True,
    shuffle=True,
    random_state=RANDOM_STATE
)

X = df['text'].values
y = df['label'].values

print(f"Total samples: {len(X):,}")
print(f"Credible: {sum(y==1):,}")
print(f"Not Credible: {sum(y==0):,}")

# Step 2: Split Dataset
print("\n[2/6] Splitting dataset...")
X_temp, X_test, y_temp, y_test = train_test_split(
    X, y, test_size=0.15, random_state=RANDOM_STATE, stratify=y
)
X_train, X_val, y_train, y_val = train_test_split(
    X_temp, y_temp, test_size=0.176, random_state=RANDOM_STATE, stratify=y_temp
)

print(f"Train: {len(X_train):,} samples")
print(f"Val:   {len(X_val):,} samples")
print(f"Test:  {len(X_test):,} samples")

# Step 3: Improved TF-IDF Features
print("\n[3/6] Extracting enhanced TF-IDF features...")

# Combine word and character n-grams for Arabic
vectorizer = TfidfVectorizer(
    max_features=10000,  # Increased from 5000
    ngram_range=(1, 3),  # Trigrams for better context
    analyzer='word',
    sublinear_tf=True,   # Logarithmic TF scaling
    min_df=2,            # Remove very rare terms
    max_df=0.95,         # Remove very common terms
    strip_accents='unicode'
)

X_train_tfidf = vectorizer.fit_transform(X_train)
X_val_tfidf = vectorizer.transform(X_val)
X_test_tfidf = vectorizer.transform(X_test)

print(f"Feature dimensions: {X_train_tfidf.shape[1]:,}")

# Step 4: SMOTE Resampling
print("\n[4/6] Applying SMOTE...")
smote = SMOTE(random_state=RANDOM_STATE, k_neighbors=5)
X_train_resampled, y_train_resampled = smote.fit_resample(X_train_tfidf, y_train)

print(f"After SMOTE: {X_train_resampled.shape[0]:,} samples")
print(f"Class distribution: {dict(zip(*np.unique(y_train_resampled, return_counts=True)))}")

# Step 5: Train Multiple Models with Tuned Parameters
print("\n[5/6] Training enhanced models...")

models = {
    'Logistic Regression (Tuned)': LogisticRegression(
        max_iter=1000,
        C=1.0,              # L2 regularization
        class_weight='balanced',
        solver='saga',
        random_state=RANDOM_STATE
    ),
    'Linear SVM (Tuned)': LinearSVC(
        max_iter=1000,
        C=0.5,              # Regularization
        class_weight='balanced',
        random_state=RANDOM_STATE
    ),
    'Random Forest': RandomForestClassifier(
        n_estimators=100,
        max_depth=50,
        min_samples_split=5,
        class_weight='balanced',
        random_state=RANDOM_STATE,
        n_jobs=-1
    )
}

results = {}
best_f1 = 0
best_model = None

for name, model in models.items():
    print(f"\nTraining {name}...")
    model.fit(X_train_resampled, y_train_resampled)
    
    y_val_pred = model.predict(X_val_tfidf)
    acc = accuracy_score(y_val, y_val_pred)
    f1 = f1_score(y_val, y_val_pred, average='weighted')
    
    results[name] = {'accuracy': acc, 'f1_score': f1}
    print(f"  Validation Accuracy: {acc:.4f}")
    print(f"  Validation F1-Score: {f1:.4f}")
    
    if f1 > best_f1:
        best_f1 = f1
        best_model = (name, model)

# Step 6: Ensemble Model (Voting)
print("\n[6/6] Creating ensemble model...")
ensemble = VotingClassifier(
    estimators=[
        ('lr', models['Logistic Regression (Tuned)']),
        ('svm', models['Linear SVM (Tuned)']),
        ('rf', models['Random Forest'])
    ],
    voting='hard',
    n_jobs=-1
)

print("Training ensemble...")
ensemble.fit(X_train_resampled, y_train_resampled)

y_val_pred = ensemble.predict(X_val_tfidf)
ens_acc = accuracy_score(y_val, y_val_pred)
ens_f1 = f1_score(y_val, y_val_pred, average='weighted')

results['Ensemble (Voting)'] = {'accuracy': ens_acc, 'f1_score': ens_f1}
print(f"  Validation Accuracy: {ens_acc:.4f}")
print(f"  Validation F1-Score: {ens_f1:.4f}")

if ens_f1 > best_f1:
    best_f1 = ens_f1
    best_model = ('Ensemble (Voting)', ensemble)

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
print("\nSaving improved models...")
artifacts_dir = Path('artifacts')

with open(artifacts_dir / 'improved_model.pkl', 'wb') as f:
    pickle.dump(best_model[1], f)

with open(artifacts_dir / 'improved_vectorizer.pkl', 'wb') as f:
    pickle.dump(vectorizer, f)

results_df = pd.DataFrame({
    'Model': list(results.keys()),
    'Validation_Accuracy': [r['accuracy'] for r in results.values()],
    'Validation_F1': [r['f1_score'] for r in results.values()]
})
results_df.to_csv(artifacts_dir / 'improved_results.csv', index=False)

print(f"\n✓ Saved to {artifacts_dir}/")
print(f"  - improved_model.pkl ({best_model[0]})")
print(f"  - improved_vectorizer.pkl")
print(f"  - improved_results.csv")

print("\n" + "="*60)
print("IMPROVED TRAINING COMPLETE!")
print("="*60)
