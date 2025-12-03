"""Classical ML models and pipelines for fake news detection"""
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC, SVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
from sklearn.compose import ColumnTransformer
from scipy.sparse import hstack
import numpy as np
from typing import Dict, Any, Optional, Tuple


def build_tfidf_pipeline(
    model,
    vectorizer_params: Optional[Dict] = None,
    feature_scaler: bool = False
) -> Pipeline:
    """
    Build a pipeline with TF-IDF vectorizer and a classifier.
    
    Args:
        model: Sklearn classifier instance
        vectorizer_params: Parameters for TfidfVectorizer
        feature_scaler: Whether to include StandardScaler
        
    Returns:
        Configured Pipeline object
    """
    if vectorizer_params is None:
        vectorizer_params = {
            'max_features': 5000,
            'ngram_range': (1, 2),
            'min_df': 2,
            'max_df': 0.95,
            'sublinear_tf': True
        }
    
    steps = [
        ('tfidf', TfidfVectorizer(**vectorizer_params)),
    ]
    
    if feature_scaler:
        steps.append(('scaler', StandardScaler(with_mean=False)))  # Sparse-safe scaler
    
    steps.append(('classifier', model))
    
    pipeline = Pipeline(steps)
    
    return pipeline


def get_logistic_regression_params() -> Dict:
    """
    Get hyperparameter grid for Logistic Regression tuning.
    
    Returns:
        Dictionary of hyperparameters
    """
    return {
        'classifier__C': [0.01, 0.1, 1.0, 10.0, 100.0],
        'classifier__penalty': ['l1', 'l2'],
        'classifier__solver': ['saga'],  # saga supports both l1 and l2
        'classifier__class_weight': [None, 'balanced'],
        'classifier__max_iter': [1000],
        'tfidf__max_features': [3000, 5000, 10000],
        'tfidf__ngram_range': [(1, 1), (1, 2)],
    }


def get_linear_svc_params() -> Dict:
    """
    Get hyperparameter grid for Linear SVC tuning.
    
    Returns:
        Dictionary of hyperparameters
    """
    return {
        'classifier__C': [0.01, 0.1, 1.0, 10.0],
        'classifier__penalty': ['l2'],
        'classifier__loss': ['hinge', 'squared_hinge'],
        'classifier__class_weight': [None, 'balanced'],
        'classifier__max_iter': [2000],
        'tfidf__max_features': [3000, 5000, 10000],
        'tfidf__ngram_range': [(1, 1), (1, 2)],
    }


def get_svc_rbf_params() -> Dict:
    """
    Get hyperparameter grid for RBF SVC tuning.
    
    Returns:
        Dictionary of hyperparameters
    """
    return {
        'classifier__C': [0.1, 1.0, 10.0, 100.0],
        'classifier__gamma': ['scale', 'auto', 0.001, 0.01, 0.1],
        'classifier__class_weight': [None, 'balanced'],
        'tfidf__max_features': [1000, 3000, 5000],
        'tfidf__ngram_range': [(1, 1), (1, 2)],
    }


def tune_model_grid_search(
    pipeline: Pipeline,
    param_grid: Dict,
    X_train,
    y_train,
    cv: int = 5,
    scoring: str = 'f1',
    n_jobs: int = -1,
    verbose: int = 1
) -> Tuple[Any, Dict]:
    """
    Perform grid search hyperparameter tuning.
    
    Args:
        pipeline: Sklearn pipeline
        param_grid: Parameter grid for search
        X_train: Training features
        y_train: Training labels
        cv: Number of cross-validation folds
        scoring: Scoring metric
        n_jobs: Number of parallel jobs
        verbose: Verbosity level
        
    Returns:
        Tuple of (best_estimator, cv_results_dict)
    """
    from sklearn.model_selection import StratifiedKFold
    
    cv_splitter = StratifiedKFold(n_splits=cv, shuffle=True, random_state=42)
    
    grid_search = GridSearchCV(
        pipeline,
        param_grid,
        cv=cv_splitter,
        scoring=scoring,
        n_jobs=n_jobs,
        verbose=verbose,
        return_train_score=True
    )
    
    print(f"Starting Grid Search with {len(param_grid)} parameter combinations...")
    grid_search.fit(X_train, y_train)
    
    print(f"Best score: {grid_search.best_score_:.4f}")
    print(f"Best parameters: {grid_search.best_params_}")
    
    results = {
        'best_score': grid_search.best_score_,
        'best_params': grid_search.best_params_,
        'cv_results': grid_search.cv_results_
    }
    
    return grid_search.best_estimator_, results


def tune_model_random_search(
    pipeline: Pipeline,
    param_distributions: Dict,
    X_train,
    y_train,
    n_iter: int = 50,
    cv: int = 5,
    scoring: str = 'f1',
    n_jobs: int = -1,
    verbose: int = 1,
    random_state: int = 42
) -> Tuple[Any, Dict]:
    """
    Perform randomized search hyperparameter tuning.
    
    Args:
        pipeline: Sklearn pipeline
        param_distributions: Parameter distributions for search
        X_train: Training features
        y_train: Training labels
        n_iter: Number of parameter settings sampled
        cv: Number of cross-validation folds
        scoring: Scoring metric
        n_jobs: Number of parallel jobs
        verbose: Verbosity level
        random_state: Random seed
        
    Returns:
        Tuple of (best_estimator, cv_results_dict)
    """
    from sklearn.model_selection import StratifiedKFold
    
    cv_splitter = StratifiedKFold(n_splits=cv, shuffle=True, random_state=random_state)
    
    random_search = RandomizedSearchCV(
        pipeline,
        param_distributions,
        n_iter=n_iter,
        cv=cv_splitter,
        scoring=scoring,
        n_jobs=n_jobs,
        verbose=verbose,
        random_state=random_state,
        return_train_score=True
    )
    
    print(f"Starting Randomized Search with {n_iter} iterations...")
    random_search.fit(X_train, y_train)
    
    print(f"Best score: {random_search.best_score_:.4f}")
    print(f"Best parameters: {random_search.best_params_}")
    
    results = {
        'best_score': random_search.best_score_,
        'best_params': random_search.best_params_,
        'cv_results': random_search.cv_results_
    }
    
    return random_search.best_estimator_, results


def create_logistic_regression_model(
    C: float = 1.0,
    penalty: str = 'l2',
    class_weight: Optional[str] = None,
    random_state: int = 42
) -> LogisticRegression:
    """
    Create a Logistic Regression model with specified parameters.
    
    Args:
        C: Regularization strength
        penalty: Penalty norm ('l1', 'l2')
        class_weight: Class weights ('balanced' or None)
        random_state: Random seed
        
    Returns:
        LogisticRegression instance
    """
    solver = 'saga' if penalty == 'l1' else 'lbfgs'
    
    return LogisticRegression(
        C=C,
        penalty=penalty,
        solver=solver,
        class_weight=class_weight,
        random_state=random_state,
        max_iter=1000,
        n_jobs=-1
    )


def create_linear_svc_model(
    C: float = 1.0,
    class_weight: Optional[str] = None,
    random_state: int = 42
) -> LinearSVC:
    """
    Create a Linear SVC model.
    
    Args:
        C: Regularization parameter
        class_weight: Class weights
        random_state: Random seed
        
    Returns:
        LinearSVC instance
    """
    return LinearSVC(
        C=C,
        class_weight=class_weight,
        random_state=random_state,
        max_iter=2000,
        dual='auto'
    )


def create_svc_rbf_model(
    C: float = 1.0,
    gamma: str = 'scale',
    class_weight: Optional[str] = None,
    random_state: int = 42,
    probability: bool = True
) -> SVC:
    """
    Create an RBF kernel SVC model.
    
    Args:
        C: Regularization parameter
        gamma: Kernel coefficient
        class_weight: Class weights
        random_state: Random seed
        probability: Enable probability estimates
        
    Returns:
        SVC instance
    """
    return SVC(
        C=C,
        kernel='rbf',
        gamma=gamma,
        class_weight=class_weight,
        random_state=random_state,
        probability=probability
    )


if __name__ == "__main__":
    print("Classical models module ready")
