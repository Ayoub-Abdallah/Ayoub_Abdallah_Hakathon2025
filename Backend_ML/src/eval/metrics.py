"""Metrics computation and evaluation utilities"""
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report, roc_auc_score,
    roc_curve, precision_recall_curve, average_precision_score
)
from typing import Dict, Tuple, Optional, Any
import matplotlib.pyplot as plt
import seaborn as sns


def compute_metrics(
    y_true,
    y_pred,
    y_proba: Optional[np.ndarray] = None,
    average: str = 'binary'
) -> Dict[str, float]:
    """
    Compute comprehensive classification metrics.
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        y_proba: Predicted probabilities (optional, for AUC)
        average: Averaging method for multi-class
        
    Returns:
        Dictionary of metrics
    """
    metrics = {
        'accuracy': accuracy_score(y_true, y_pred),
        'precision': precision_score(y_true, y_pred, average=average, zero_division=0),
        'recall': recall_score(y_true, y_pred, average=average, zero_division=0),
        'f1': f1_score(y_true, y_pred, average=average, zero_division=0),
    }
    
    # Add AUC if probabilities provided
    if y_proba is not None:
        try:
            if len(y_proba.shape) == 2 and y_proba.shape[1] == 2:
                # Binary classification with proba for both classes
                metrics['auc_roc'] = roc_auc_score(y_true, y_proba[:, 1])
                metrics['auc_pr'] = average_precision_score(y_true, y_proba[:, 1])
            else:
                # Single column probabilities
                metrics['auc_roc'] = roc_auc_score(y_true, y_proba)
                metrics['auc_pr'] = average_precision_score(y_true, y_proba)
        except Exception as e:
            print(f"Warning: Could not compute AUC metrics: {e}")
    
    return metrics


def print_metrics(metrics: Dict[str, float], model_name: str = "Model") -> None:
    """
    Pretty print metrics.
    
    Args:
        metrics: Dictionary of metrics
        model_name: Name of the model
    """
    print(f"\n{'='*60}")
    print(f"{model_name} Performance Metrics")
    print(f"{'='*60}")
    
    for metric_name, value in metrics.items():
        print(f"{metric_name:20s}: {value:.4f}")
    
    print(f"{'='*60}\n")


def save_metrics_to_csv(
    metrics_dict: Dict[str, Dict[str, float]],
    filepath: str,
    sort_by: str = 'f1'
) -> pd.DataFrame:
    """
    Save metrics from multiple models to CSV.
    
    Args:
        metrics_dict: Dictionary mapping model_name -> metrics_dict
        filepath: Output CSV filepath
        sort_by: Metric to sort by
        
    Returns:
        DataFrame of metrics
    """
    df = pd.DataFrame(metrics_dict).T
    
    # Sort by specified metric if it exists
    if sort_by in df.columns:
        df = df.sort_values(by=sort_by, ascending=False)
    
    df.to_csv(filepath)
    print(f"Metrics saved to: {filepath}")
    
    return df


def plot_confusion_matrix(
    y_true,
    y_pred,
    labels: Optional[list] = None,
    normalize: bool = False,
    title: str = 'Confusion Matrix',
    cmap: str = 'Blues',
    save_path: Optional[str] = None,
    figsize: Tuple[int, int] = (8, 6)
) -> plt.Figure:
    """
    Plot confusion matrix heatmap.
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        labels: Class labels
        normalize: Normalize values
        title: Plot title
        cmap: Color map
        save_path: Path to save figure
        figsize: Figure size
        
    Returns:
        Matplotlib figure
    """
    cm = confusion_matrix(y_true, y_pred)
    
    if normalize:
        cm = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]
        fmt = '.2f'
    else:
        fmt = 'd'
    
    if labels is None:
        labels = ['True', 'Fake']
    
    fig, ax = plt.subplots(figsize=figsize)
    sns.heatmap(cm, annot=True, fmt=fmt, cmap=cmap, 
                xticklabels=labels, yticklabels=labels,
                cbar_kws={'label': 'Count' if not normalize else 'Proportion'})
    
    ax.set_xlabel('Predicted Label', fontsize=12)
    ax.set_ylabel('True Label', fontsize=12)
    ax.set_title(title, fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Confusion matrix saved to: {save_path}")
    
    return fig


def plot_roc_curve(
    y_true,
    y_proba,
    model_name: str = 'Model',
    save_path: Optional[str] = None,
    figsize: Tuple[int, int] = (8, 6)
) -> plt.Figure:
    """
    Plot ROC curve.
    
    Args:
        y_true: True labels
        y_proba: Predicted probabilities
        model_name: Name for legend
        save_path: Path to save figure
        figsize: Figure size
        
    Returns:
        Matplotlib figure
    """
    fpr, tpr, thresholds = roc_curve(y_true, y_proba)
    auc = roc_auc_score(y_true, y_proba)
    
    fig, ax = plt.subplots(figsize=figsize)
    
    ax.plot(fpr, tpr, label=f'{model_name} (AUC = {auc:.3f})', linewidth=2)
    ax.plot([0, 1], [0, 1], 'k--', label='Random Classifier', linewidth=1)
    
    ax.set_xlabel('False Positive Rate', fontsize=12)
    ax.set_ylabel('True Positive Rate', fontsize=12)
    ax.set_title('ROC Curve', fontsize=14, fontweight='bold')
    ax.legend(loc='lower right', fontsize=10)
    ax.grid(alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"ROC curve saved to: {save_path}")
    
    return fig


def plot_precision_recall_curve(
    y_true,
    y_proba,
    model_name: str = 'Model',
    save_path: Optional[str] = None,
    figsize: Tuple[int, int] = (8, 6)
) -> plt.Figure:
    """
    Plot Precision-Recall curve.
    
    Args:
        y_true: True labels
        y_proba: Predicted probabilities
        model_name: Name for legend
        save_path: Path to save figure
        figsize: Figure size
        
    Returns:
        Matplotlib figure
    """
    precision, recall, thresholds = precision_recall_curve(y_true, y_proba)
    ap = average_precision_score(y_true, y_proba)
    
    fig, ax = plt.subplots(figsize=figsize)
    
    ax.plot(recall, precision, label=f'{model_name} (AP = {ap:.3f})', linewidth=2)
    ax.axhline(y=y_true.sum()/len(y_true), color='k', linestyle='--', 
               label='Baseline', linewidth=1)
    
    ax.set_xlabel('Recall', fontsize=12)
    ax.set_ylabel('Precision', fontsize=12)
    ax.set_title('Precision-Recall Curve', fontsize=14, fontweight='bold')
    ax.legend(loc='lower left', fontsize=10)
    ax.grid(alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"PR curve saved to: {save_path}")
    
    return fig


def plot_multiple_roc_curves(
    results_dict: Dict[str, Tuple],
    save_path: Optional[str] = None,
    figsize: Tuple[int, int] = (10, 7)
) -> plt.Figure:
    """
    Plot ROC curves for multiple models on same plot.
    
    Args:
        results_dict: Dictionary mapping model_name -> (y_true, y_proba)
        save_path: Path to save figure
        figsize: Figure size
        
    Returns:
        Matplotlib figure
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    for model_name, (y_true, y_proba) in results_dict.items():
        fpr, tpr, _ = roc_curve(y_true, y_proba)
        auc = roc_auc_score(y_true, y_proba)
        ax.plot(fpr, tpr, label=f'{model_name} (AUC = {auc:.3f})', linewidth=2)
    
    ax.plot([0, 1], [0, 1], 'k--', label='Random', linewidth=1)
    
    ax.set_xlabel('False Positive Rate', fontsize=12)
    ax.set_ylabel('True Positive Rate', fontsize=12)
    ax.set_title('ROC Curves Comparison', fontsize=14, fontweight='bold')
    ax.legend(loc='lower right', fontsize=10)
    ax.grid(alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Multi-ROC curve saved to: {save_path}")
    
    return fig


def get_classification_report_df(
    y_true,
    y_pred,
    labels: Optional[list] = None
) -> pd.DataFrame:
    """
    Get classification report as DataFrame.
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        labels: Class labels
        
    Returns:
        Classification report as DataFrame
    """
    if labels is None:
        labels = ['true', 'fake']
    
    report_dict = classification_report(y_true, y_pred, 
                                       target_names=labels,
                                       output_dict=True)
    
    df = pd.DataFrame(report_dict).T
    
    return df


if __name__ == "__main__":
    print("Metrics evaluation module ready")
