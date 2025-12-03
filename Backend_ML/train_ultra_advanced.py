"""
ULTRA-ADVANCED TRAINING PIPELINE FOR 95%+ ACCURACY
Combines: Arabic preprocessing + XGBoost + LightGBM + Advanced features
"""

import pandas as pd
import numpy as np
import pickle
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier, VotingClassifier, StackingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix
from imblearn.over_sampling import SMOTE, BorderlineSMOTE
from scipy.sparse import hstack
import sys
sys.path.append('.')

from src.utils.dataset_loader import load_afnd_dataset
from src.preprocessing.arabic_cleaner import get_standard_cleaner

try:
    from xgboost import XGBClassifier
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    print("Warning: XGBoost not available")

try:
    from lightgbm import LGBMClassifier
    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False
    print("Warning: LightGBM not available")

RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)

print("="*80)
print("ULTRA-ADVANCED ARABIC FAKE NEWS DETECTION - TARGET: 95% ACCURACY")
print("="*80)

# Step 1: Load and Clean Dataset
print("\n[1/7] Loading AFND Dataset with Arabic Preprocessing...")
df = load_afnd_dataset(
    source_json_path='AFND/source.json',
    exclude_undecided=True,
    shuffle=True,
    random_state=RANDOM_STATE
)

# Clean Arabic text
print("Cleaning Arabic text...")
cleaner = get_standard_cleaner()
df['text_cleaned'] = cleaner.clean_batch(df['text'].tolist())

# Remove empty texts after cleaning
df = df[df['text_cleaned'].str.len() > 10].copy()

X = df['text_cleaned'].values
y = df['label'].values

print(f"Total samples after cleaning: {len(X):,}")
print(f"Credible: {sum(y==1):,}")
print(f"Not Credible: {sum(y==0):,}")

# Step 2: Enhanced train/test split
print("\n[2/7] Splitting dataset...")
X_temp, X_test, y_temp, y_test = train_test_split(
    X, y, test_size=0.15, random_state=RANDOM_STATE, stratify=y
)
X_train, X_val, y_train, y_val = train_test_split(
    X_temp, y_temp, test_size=0.176, random_state=RANDOM_STATE, stratify=y_temp
)

print(f"Train: {len(X_train):,} | Val: {len(X_val):,} | Test: {len(X_test):,}")

# Step 3: Multi-level Feature Engineering
print("\n[3/7] Extracting advanced multi-level features...")

# Feature Set 1: Word TF-IDF (unigrams to 4-grams)
print("  - Word n-grams (1-4)...")
word_vectorizer = TfidfVectorizer(
    max_features=15000,
    ngram_range=(1, 4),
    sublinear_tf=True,
    min_df=2,
    max_df=0.95,
    analyzer='word'
)

# Feature Set 2: Character TF-IDF (for Arabic morphology)
print("  - Character n-grams (3-6)...")
char_vectorizer = TfidfVectorizer(
    max_features=8000,
    ngram_range=(3, 6),
    sublinear_tf=True,
    analyzer='char',
    min_df=2
)

# Extract features
X_train_word = word_vectorizer.fit_transform(X_train)
X_val_word = word_vectorizer.transform(X_val)
X_test_word = word_vectorizer.transform(X_test)

X_train_char = char_vectorizer.fit_transform(X_train)
X_val_char = char_vectorizer.transform(X_val)
X_test_char = char_vectorizer.transform(X_test)

# Feature Set 3: Statistical features
print("  - Statistical text features...")

def extract_text_features(texts):
    """Extract statistical features from text"""
    features = []
    for text in texts:
        words = text.split()
        features.append([
            len(text),                          # Character count
            len(words),                         # Word count
            len(set(words)) / max(len(words), 1),  # Unique word ratio
            text.count('!'),                    # Exclamation marks
            text.count('?'),                    # Question marks
            text.count('.'),                    # Periods
            sum(c.isdigit() for c in text),    # Digit count
            sum(c.isupper() for c in text) / max(len(text), 1),  # Uppercase ratio
            np.mean([len(w) for w in words]) if words else 0,  # Avg word length
            len(text) / max(len(words), 1),    # Avg sentence length
        ])
    return np.array(features)

X_train_stat = extract_text_features(X_train)
X_val_stat = extract_text_features(X_val)
X_test_stat = extract_text_features(X_test)

# Combine all features
print("  - Combining feature sets...")
X_train_combined = hstack([X_train_word, X_train_char, X_train_stat])
X_val_combined = hstack([X_val_word, X_val_char, X_val_stat])
X_test_combined = hstack([X_test_word, X_test_char, X_test_stat])

print(f"Total feature dimensions: {X_train_combined.shape[1]:,}")

# Step 4: Advanced SMOTE with BorderlineSMOTE
print("\n[4/7] Applying BorderlineSMOTE (focuses on decision boundary)...")
try:
    smote = BorderlineSMOTE(random_state=RANDOM_STATE, k_neighbors=5)
    X_train_resampled, y_train_resampled = smote.fit_resample(X_train_combined, y_train)
    print(f"After BorderlineSMOTE: {X_train_resampled.shape[0]:,} samples")
except Exception as e:
    print(f"BorderlineSMOTE failed, using regular SMOTE: {e}")
    smote = SMOTE(random_state=RANDOM_STATE, k_neighbors=5)
    X_train_resampled, y_train_resampled = smote.fit_resample(X_train_combined, y_train)
    print(f"After SMOTE: {X_train_resampled.shape[0]:,} samples")

# Step 5: Train Diverse Model Zoo
print("\n[5/7] Training ultra-advanced model ensemble...")

models = {}

# Classical models with tuned parameters
print("  → Logistic Regression (optimized)...")
models['Logistic Regression'] = LogisticRegression(
    max_iter=2000,
    C=0.8,
    class_weight='balanced',
    solver='saga',
    penalty='l2',
    random_state=RANDOM_STATE,
    n_jobs=-1
)

print("  → Linear SVM (optimized)...")
models['Linear SVM'] = LinearSVC(
    max_iter=2000,
    C=0.3,
    class_weight='balanced',
    loss='hinge',
    random_state=RANDOM_STATE
)

print("  → Random Forest (deep)...")
models['Random Forest'] = RandomForestClassifier(
    n_estimators=200,
    max_depth=80,
    min_samples_split=3,
    min_samples_leaf=1,
    class_weight='balanced',
    random_state=RANDOM_STATE,
    n_jobs=-1
)

# Gradient Boosting models
if XGBOOST_AVAILABLE:
    print("  → XGBoost (powerful)...")
    models['XGBoost'] = XGBClassifier(
        n_estimators=300,
        max_depth=8,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        gamma=1,
        reg_alpha=0.1,
        reg_lambda=1,
        random_state=RANDOM_STATE,
        n_jobs=-1,
        eval_metric='logloss'
    )

if LIGHTGBM_AVAILABLE:
    print("  → LightGBM (fast & accurate)...")
    models['LightGBM'] = LGBMClassifier(
        n_estimators=300,
        max_depth=8,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=0.1,
        reg_lambda=1,
        random_state=RANDOM_STATE,
        n_jobs=-1,
        verbose=-1
    )

# Train all models and track performance
results = {}
trained_models = {}
best_f1 = 0
best_model = None

for name, model in models.items():
    print(f"\n  Training {name}...")
    model.fit(X_train_resampled, y_train_resampled)
    
    y_val_pred = model.predict(X_val_combined)
    acc = accuracy_score(y_val, y_val_pred)
    f1 = f1_score(y_val, y_val_pred, average='weighted')
    
    results[name] = {'accuracy': acc, 'f1_score': f1}
    trained_models[name] = model
    
    print(f"    Validation Accuracy: {acc:.4f} | F1: {f1:.4f}")
    
    if f1 > best_f1:
        best_f1 = f1
        best_model = (name, model)

# Step 6: Create Super Ensemble
print("\n[6/7] Building SUPER ENSEMBLE (Stacking + Voting)...")

# Voting Ensemble
ensemble_models = [(name, model) for name, model in trained_models.items()]

voting_ensemble = VotingClassifier(
    estimators=ensemble_models,
    voting='soft',
    n_jobs=-1
)

print("  Training Voting Ensemble...")
voting_ensemble.fit(X_train_resampled, y_train_resampled)
y_val_pred = voting_ensemble.predict(X_val_combined)
voting_acc = accuracy_score(y_val, y_val_pred)
voting_f1 = f1_score(y_val, y_val_pred, average='weighted')

results['Voting Ensemble'] = {'accuracy': voting_acc, 'f1_score': voting_f1}
print(f"  Voting Ensemble - Validation Accuracy: {voting_acc:.4f} | F1: {voting_f1:.4f}")

if voting_f1 > best_f1:
    best_f1 = voting_f1
    best_model = ('Voting Ensemble', voting_ensemble)

# Stacking Ensemble (if we have enough models)
if len(trained_models) >= 3:
    try:
        print("  Training Stacking Ensemble...")
        stacking_ensemble = StackingClassifier(
            estimators=ensemble_models,
            final_estimator=LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
            cv=3,
            n_jobs=-1
        )
        stacking_ensemble.fit(X_train_resampled, y_train_resampled)
        y_val_pred = stacking_ensemble.predict(X_val_combined)
        stacking_acc = accuracy_score(y_val, y_val_pred)
        stacking_f1 = f1_score(y_val, y_val_pred, average='weighted')
        
        results['Stacking Ensemble'] = {'accuracy': stacking_acc, 'f1_score': stacking_f1}
        print(f"  Stacking Ensemble - Validation Accuracy: {stacking_acc:.4f} | F1: {stacking_f1:.4f}")
        
        if stacking_f1 > best_f1:
            best_f1 = stacking_f1
            best_model = ('Stacking Ensemble', stacking_ensemble)
    except Exception as e:
        print(f"  Stacking failed: {e}")

# Step 7: Final Evaluation on Test Set
print("\n" + "="*80)
print(f"BEST MODEL: {best_model[0]} (Val F1: {best_f1:.4f})")
print("="*80)

y_test_pred = best_model[1].predict(X_test_combined)
y_test_proba = best_model[1].predict_proba(X_test_combined) if hasattr(best_model[1], 'predict_proba') else None

test_acc = accuracy_score(y_test, y_test_pred)
test_f1 = f1_score(y_test, y_test_pred, average='weighted')

print(f"\n🎯 FINAL TEST SET PERFORMANCE:")
print(f"  Accuracy: {test_acc:.4f} ({test_acc*100:.2f}%)")
print(f"  F1-Score: {test_f1:.4f}")

print("\n📊 Detailed Classification Report:")
print(classification_report(y_test, y_test_pred, 
                          target_names=['Not Credible (Fake)', 'Credible (Real)'],
                          digits=4))

# Confusion Matrix
cm = confusion_matrix(y_test, y_test_pred)
print("Confusion Matrix:")
print(f"                  Predicted")
print(f"                  Fake      Real")
print(f"Actual Fake     {cm[0][0]:6d}    {cm[0][1]:6d}   (Missed: {cm[0][1]})")
print(f"Actual Real     {cm[1][0]:6d}    {cm[1][1]:6d}   (False alarm: {cm[1][0]})")

# Save everything
print("\n" + "="*80)
print("SAVING ULTRA-ADVANCED MODELS & ARTIFACTS")
print("="*80)

artifacts_dir = Path('artifacts')

# Save best model
with open(artifacts_dir / 'ultra_model.pkl', 'wb') as f:
    pickle.dump(best_model[1], f)

# Save vectorizers
with open(artifacts_dir / 'word_vectorizer.pkl', 'wb') as f:
    pickle.dump(word_vectorizer, f)

with open(artifacts_dir / 'char_vectorizer.pkl', 'wb') as f:
    pickle.dump(char_vectorizer, f)

# Save cleaner
with open(artifacts_dir / 'arabic_cleaner.pkl', 'wb') as f:
    pickle.dump(cleaner, f)

# Save results
results_df = pd.DataFrame({
    'Model': list(results.keys()),
    'Validation_Accuracy': [r['accuracy'] for r in results.values()],
    'Validation_F1': [r['f1_score'] for r in results.values()]
}).sort_values('Validation_F1', ascending=False)

results_df.to_csv(artifacts_dir / 'ultra_results.csv', index=False)

print(f"\n✅ Saved:")
print(f"  - ultra_model.pkl ({best_model[0]})")
print(f"  - word_vectorizer.pkl (15K features)")
print(f"  - char_vectorizer.pkl (8K features)")
print(f"  - arabic_cleaner.pkl")
print(f"  - ultra_results.csv")

print("\n📈 All Model Results (sorted by F1):")
print(results_df.to_string(index=False))

print("\n" + "="*80)
if test_acc >= 0.95:
    print("🎉 TARGET ACHIEVED! 95%+ ACCURACY REACHED!")
elif test_acc >= 0.90:
    print(f"✨ GREAT PROGRESS! {test_acc*100:.2f}% - Close to 95% target")
else:
    print(f"📊 Current: {test_acc*100:.2f}% - Next step: AraBERT fine-tuning for 95%+")
print("="*80)
