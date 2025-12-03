"""SGD Classifier training with epoch-wise tracking"""
from sklearn.linear_model import SGDClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import log_loss, accuracy_score, f1_score
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import time


def train_sgd_with_epochs(
    X_train,
    y_train,
    X_val,
    y_val,
    loss: str = 'log_loss',  # 'log_loss' for logistic, 'hinge' for SVM
    penalty: str = 'l2',
    alpha: float = 0.0001,
    learning_rate: str = 'optimal',
    eta0: float = 0.01,
    max_epochs: int = 50,
    class_weight: Optional[str] = None,
    random_state: int = 42,
    verbose: bool = True
) -> Tuple[SGDClassifier, Dict]:
    """
    Train SGDClassifier with partial_fit, tracking metrics per epoch.
    
    Args:
        X_train: Training features
        y_train: Training labels
        X_val: Validation features
        y_val: Validation labels
        loss: Loss function ('log_loss' or 'hinge')
        penalty: Regularization term
        alpha: Regularization strength
        learning_rate: Learning rate schedule
        eta0: Initial learning rate
        max_epochs: Maximum number of epochs
        class_weight: Class weights
        random_state: Random seed
        verbose: Print progress
        
    Returns:
        Tuple of (trained_model, history_dict)
    """
    # Initialize model
    model = SGDClassifier(
        loss=loss,
        penalty=penalty,
        alpha=alpha,
        learning_rate=learning_rate,
        eta0=eta0,
        class_weight=class_weight,
        random_state=random_state,
        max_iter=1,  # We'll control iterations manually
        tol=None,    # Don't stop based on tolerance
        warm_start=False
    )
    
    # Get unique classes
    classes = np.unique(y_train)
    
    # Track metrics
    history = {
        'epoch': [],
        'train_loss': [],
        'train_accuracy': [],
        'train_f1': [],
        'val_loss': [],
        'val_accuracy': [],
        'val_f1': [],
        'time_per_epoch': []
    }
    
    for epoch in range(max_epochs):
        start_time = time.time()
        
        # Shuffle training data
        shuffle_idx = np.random.permutation(len(X_train))
        X_train_shuffled = X_train[shuffle_idx]
        y_train_shuffled = y_train[shuffle_idx]
        
        # Fit on shuffled data
        model.partial_fit(X_train_shuffled, y_train_shuffled, classes=classes)
        
        # Predictions
        y_train_pred = model.predict(X_train)
        y_val_pred = model.predict(X_val)
        
        # Calculate metrics
        train_acc = accuracy_score(y_train, y_train_pred)
        val_acc = accuracy_score(y_val, y_val_pred)
        
        train_f1 = f1_score(y_train, y_train_pred, average='binary')
        val_f1 = f1_score(y_val, y_val_pred, average='binary')
        
        # Calculate loss (if model supports predict_proba)
        if hasattr(model, 'predict_proba'):
            try:
                y_train_proba = model.predict_proba(X_train)
                y_val_proba = model.predict_proba(X_val)
                train_loss = log_loss(y_train, y_train_proba)
                val_loss = log_loss(y_val, y_val_proba)
            except:
                # Fallback: use 0-1 loss
                train_loss = 1 - train_acc
                val_loss = 1 - val_acc
        else:
            # Use 0-1 loss as approximation
            train_loss = 1 - train_acc
            val_loss = 1 - val_acc
        
        epoch_time = time.time() - start_time
        
        # Record metrics
        history['epoch'].append(epoch + 1)
        history['train_loss'].append(train_loss)
        history['train_accuracy'].append(train_acc)
        history['train_f1'].append(train_f1)
        history['val_loss'].append(val_loss)
        history['val_accuracy'].append(val_acc)
        history['val_f1'].append(val_f1)
        history['time_per_epoch'].append(epoch_time)
        
        if verbose and (epoch + 1) % 5 == 0:
            print(f"Epoch {epoch + 1}/{max_epochs} - "
                  f"train_loss: {train_loss:.4f} - train_acc: {train_acc:.4f} - "
                  f"val_loss: {val_loss:.4f} - val_acc: {val_acc:.4f} - "
                  f"time: {epoch_time:.2f}s")
    
    return model, history


def experiment_learning_rates(
    X_train,
    y_train,
    X_val,
    y_val,
    learning_rates: List[float] = None,
    loss: str = 'log_loss',
    max_epochs: int = 30,
    random_state: int = 42
) -> Dict[float, Dict]:
    """
    Run experiments with different learning rates.
    
    Args:
        X_train: Training features
        y_train: Training labels
        X_val: Validation features
        y_val: Validation labels
        learning_rates: List of learning rates to try
        loss: Loss function
        max_epochs: Number of epochs per experiment
        random_state: Random seed
        
    Returns:
        Dictionary mapping learning_rate -> history_dict
    """
    if learning_rates is None:
        learning_rates = [0.0001, 0.001, 0.01, 0.1, 1.0]
    
    results = {}
    
    for lr in learning_rates:
        print(f"\n{'='*60}")
        print(f"Testing learning rate: {lr}")
        print(f"{'='*60}")
        
        model, history = train_sgd_with_epochs(
            X_train, y_train, X_val, y_val,
            loss=loss,
            learning_rate='constant',
            eta0=lr,
            max_epochs=max_epochs,
            random_state=random_state,
            verbose=False
        )
        
        final_val_acc = history['val_accuracy'][-1]
        final_val_f1 = history['val_f1'][-1]
        
        print(f"Final validation accuracy: {final_val_acc:.4f}")
        print(f"Final validation F1: {final_val_f1:.4f}")
        
        results[lr] = {
            'model': model,
            'history': history,
            'final_val_acc': final_val_acc,
            'final_val_f1': final_val_f1
        }
    
    return results


def create_sgd_logistic(
    alpha: float = 0.0001,
    learning_rate: str = 'optimal',
    eta0: float = 0.01,
    class_weight: Optional[str] = None,
    random_state: int = 42,
    max_iter: int = 1000
) -> SGDClassifier:
    """
    Create SGDClassifier configured for logistic regression.
    
    Args:
        alpha: Regularization strength
        learning_rate: Learning rate schedule
        eta0: Initial learning rate
        class_weight: Class weights
        random_state: Random seed
        max_iter: Maximum iterations
        
    Returns:
        SGDClassifier instance
    """
    return SGDClassifier(
        loss='log_loss',
        penalty='l2',
        alpha=alpha,
        learning_rate=learning_rate,
        eta0=eta0,
        class_weight=class_weight,
        random_state=random_state,
        max_iter=max_iter,
        n_jobs=-1
    )


def create_sgd_svm(
    alpha: float = 0.0001,
    learning_rate: str = 'optimal',
    eta0: float = 0.01,
    class_weight: Optional[str] = None,
    random_state: int = 42,
    max_iter: int = 1000
) -> SGDClassifier:
    """
    Create SGDClassifier configured for SVM (hinge loss).
    
    Args:
        alpha: Regularization strength
        learning_rate: Learning rate schedule
        eta0: Initial learning rate
        class_weight: Class weights
        random_state: Random seed
        max_iter: Maximum iterations
        
    Returns:
        SGDClassifier instance
    """
    return SGDClassifier(
        loss='hinge',
        penalty='l2',
        alpha=alpha,
        learning_rate=learning_rate,
        eta0=eta0,
        class_weight=class_weight,
        random_state=random_state,
        max_iter=max_iter,
        n_jobs=-1
    )


if __name__ == "__main__":
    print("SGD training module ready")
