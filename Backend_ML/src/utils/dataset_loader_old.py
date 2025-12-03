"""Dataset loading and splitting utilities for Fake News Detection"""
import os
import pandas as pd
from sklearn.model_selection import train_test_split
from typing import Tuple, Optional


def load_split_merge(
    dataset_dir: str = 'dataset/',
    save_merged: bool = True,
    random_state: int = 42
) -> pd.DataFrame:
    """
    Load true.csv and fake.csv, merge them with label column.
    
    Args:
        dataset_dir: Directory containing true.csv and fake.csv
        save_merged: If True, save merged.csv to dataset_dir
        random_state: Random seed for reproducibility
        
    Returns:
        Merged DataFrame with 'label' column (0=true, 1=fake)
    """
    true_path = os.path.join(dataset_dir, 'true.csv')
    fake_path = os.path.join(dataset_dir, 'fake.csv')
    
    if not os.path.exists(true_path):
        raise FileNotFoundError(f"True news file not found: {true_path}")
    if not os.path.exists(fake_path):
        raise FileNotFoundError(f"Fake news file not found: {fake_path}")
    
    # Load datasets
    df_true = pd.read_csv(true_path)
    df_fake = pd.read_csv(fake_path)
    
    print(f"Loaded {len(df_true)} true news articles")
    print(f"Loaded {len(df_fake)} fake news articles")
    
    # Add label column
    df_true['label'] = 0  # True news = 0
    df_fake['label'] = 1  # Fake news = 1
    
    # Merge datasets
    df_merged = pd.concat([df_true, df_fake], ignore_index=True)
    
    # Shuffle to avoid ordering bias
    df_merged = df_merged.sample(frac=1, random_state=random_state).reset_index(drop=True)
    
    print(f"Total merged articles: {len(df_merged)}")
    print(f"Label distribution:\n{df_merged['label'].value_counts().sort_index()}")
    
    # Save merged dataset
    if save_merged:
        merged_path = os.path.join(dataset_dir, 'merged.csv')
        df_merged.to_csv(merged_path, index=False)
        print(f"Saved merged dataset to: {merged_path}")
    
    return df_merged


def stratified_split(
    df: pd.DataFrame,
    train_size: float = 0.7,
    val_size: float = 0.15,
    test_size: float = 0.15,
    random_state: int = 42
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Split dataset into train/validation/test sets with stratification.
    
    Args:
        df: Input DataFrame with 'label' column
        train_size: Proportion for training set (default 0.7)
        val_size: Proportion for validation set (default 0.15)
        test_size: Proportion for test set (default 0.15)
        random_state: Random seed for reproducibility
        
    Returns:
        Tuple of (train_df, val_df, test_df)
    """
    # Validate proportions
    total = train_size + val_size + test_size
    if abs(total - 1.0) > 1e-5:
        raise ValueError(f"Proportions must sum to 1.0, got {total}")
    
    if 'label' not in df.columns:
        raise ValueError("DataFrame must contain 'label' column for stratification")
    
    # First split: separate test set
    temp_size = train_size + val_size
    train_val_df, test_df = train_test_split(
        df, 
        test_size=test_size,
        stratify=df['label'],
        random_state=random_state
    )
    
    # Second split: separate train and validation
    val_proportion = val_size / temp_size
    train_df, val_df = train_test_split(
        train_val_df,
        test_size=val_proportion,
        stratify=train_val_df['label'],
        random_state=random_state
    )
    
    print(f"Dataset split complete:")
    print(f"  Train: {len(train_df)} samples ({len(train_df)/len(df)*100:.1f}%)")
    print(f"  Val:   {len(val_df)} samples ({len(val_df)/len(df)*100:.1f}%)")
    print(f"  Test:  {len(test_df)} samples ({len(test_df)/len(df)*100:.1f}%)")
    
    print(f"\nLabel distribution:")
    print(f"  Train: {dict(train_df['label'].value_counts().sort_index())}")
    print(f"  Val:   {dict(val_df['label'].value_counts().sort_index())}")
    print(f"  Test:  {dict(test_df['label'].value_counts().sort_index())}")
    
    return train_df, val_df, test_df


def load_merged_dataset(dataset_dir: str = 'dataset/') -> pd.DataFrame:
    """
    Load pre-merged dataset from merged.csv
    
    Args:
        dataset_dir: Directory containing merged.csv
        
    Returns:
        Merged DataFrame
    """
    merged_path = os.path.join(dataset_dir, 'merged.csv')
    
    if not os.path.exists(merged_path):
        raise FileNotFoundError(
            f"Merged dataset not found: {merged_path}\n"
            f"Please run load_split_merge() first to create it."
        )
    
    df = pd.read_csv(merged_path)
    print(f"Loaded merged dataset: {len(df)} samples")
    print(f"Label distribution: {dict(df['label'].value_counts().sort_index())}")
    
    return df


if __name__ == "__main__":
    # Example usage
    df = load_split_merge(dataset_dir='dataset/')
    train_df, val_df, test_df = stratified_split(df)
