"""Artifact saving and loading utilities"""
import os
import joblib
import json
from datetime import datetime
from typing import Any, Dict, Optional


def save_model(
    model: Any,
    name: str,
    artifacts_dir: str = 'artifacts/',
    version: Optional[str] = None,
    metadata: Optional[Dict] = None
) -> str:
    """
    Save a trained model with versioning and metadata.
    
    Args:
        model: Trained model object (sklearn estimator, pipeline, etc.)
        name: Base name for the model (e.g., 'logistic_regression')
        artifacts_dir: Directory to save artifacts
        version: Version string (default: timestamp)
        metadata: Optional dict with model metadata
        
    Returns:
        Path to saved model file
    """
    os.makedirs(artifacts_dir, exist_ok=True)
    
    # Create version string if not provided
    if version is None:
        version = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Construct filename
    filename = f"{name}_v{version}.pkl"
    filepath = os.path.join(artifacts_dir, filename)
    
    # Save model
    joblib.dump(model, filepath)
    print(f"Model saved to: {filepath}")
    
    # Save metadata if provided
    if metadata is not None:
        metadata_filename = f"{name}_v{version}_metadata.json"
        metadata_filepath = os.path.join(artifacts_dir, metadata_filename)
        
        # Add timestamp to metadata
        metadata['saved_at'] = datetime.now().isoformat()
        metadata['model_filename'] = filename
        
        with open(metadata_filepath, 'w') as f:
            json.dump(metadata, f, indent=2)
        print(f"Metadata saved to: {metadata_filepath}")
    
    return filepath


def load_model(
    name: str,
    artifacts_dir: str = 'artifacts/',
    version: Optional[str] = None
) -> Any:
    """
    Load a saved model.
    
    Args:
        name: Base name of the model
        artifacts_dir: Directory containing artifacts
        version: Version string (if None, loads latest)
        
    Returns:
        Loaded model object
    """
    if version is not None:
        # Load specific version
        filename = f"{name}_v{version}.pkl"
        filepath = os.path.join(artifacts_dir, filename)
    else:
        # Find latest version
        import glob
        pattern = os.path.join(artifacts_dir, f"{name}_v*.pkl")
        matching_files = glob.glob(pattern)
        
        if not matching_files:
            raise FileNotFoundError(f"No saved models found for: {name}")
        
        # Sort by modification time (latest first)
        filepath = max(matching_files, key=os.path.getmtime)
        print(f"Loading latest model: {os.path.basename(filepath)}")
    
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Model file not found: {filepath}")
    
    model = joblib.load(filepath)
    print(f"Model loaded from: {filepath}")
    
    return model


def save_vectorizer(
    vectorizer: Any,
    name: str = 'tfidf_vectorizer',
    artifacts_dir: str = 'artifacts/',
    version: Optional[str] = None
) -> str:
    """
    Save a fitted vectorizer (e.g., TfidfVectorizer).
    
    Args:
        vectorizer: Fitted vectorizer object
        name: Name for the vectorizer
        artifacts_dir: Directory to save artifacts
        version: Version string
        
    Returns:
        Path to saved vectorizer file
    """
    return save_model(vectorizer, name, artifacts_dir, version)


def load_vectorizer(
    name: str = 'tfidf_vectorizer',
    artifacts_dir: str = 'artifacts/',
    version: Optional[str] = None
) -> Any:
    """
    Load a saved vectorizer.
    
    Args:
        name: Name of the vectorizer
        artifacts_dir: Directory containing artifacts
        version: Version string
        
    Returns:
        Loaded vectorizer object
    """
    return load_model(name, artifacts_dir, version)


def save_scaler(
    scaler: Any,
    name: str = 'feature_scaler',
    artifacts_dir: str = 'artifacts/',
    version: Optional[str] = None
) -> str:
    """
    Save a fitted scaler (e.g., StandardScaler).
    
    Args:
        scaler: Fitted scaler object
        name: Name for the scaler
        artifacts_dir: Directory to save artifacts
        version: Version string
        
    Returns:
        Path to saved scaler file
    """
    return save_model(scaler, name, artifacts_dir, version)


def load_scaler(
    name: str = 'feature_scaler',
    artifacts_dir: str = 'artifacts/',
    version: Optional[str] = None
) -> Any:
    """
    Load a saved scaler.
    
    Args:
        name: Name of the scaler
        artifacts_dir: Directory containing artifacts
        version: Version string
        
    Returns:
        Loaded scaler object
    """
    return load_model(name, artifacts_dir, version)


def save_results(
    results: Dict,
    filename: str,
    artifacts_dir: str = 'artifacts/'
) -> str:
    """
    Save experiment results to JSON file.
    
    Args:
        results: Dictionary of results
        filename: Output filename (with .json extension)
        artifacts_dir: Directory to save artifacts
        
    Returns:
        Path to saved results file
    """
    os.makedirs(artifacts_dir, exist_ok=True)
    
    filepath = os.path.join(artifacts_dir, filename)
    
    # Convert any non-serializable objects
    def convert_value(v):
        if isinstance(v, (int, float, str, bool, type(None))):
            return v
        elif isinstance(v, dict):
            return {k: convert_value(val) for k, val in v.items()}
        elif isinstance(v, (list, tuple)):
            return [convert_value(val) for val in v]
        else:
            return str(v)
    
    results_clean = convert_value(results)
    
    with open(filepath, 'w') as f:
        json.dump(results_clean, f, indent=2)
    
    print(f"Results saved to: {filepath}")
    return filepath


if __name__ == "__main__":
    # Example usage
    print("Artifacts I/O utilities ready")
