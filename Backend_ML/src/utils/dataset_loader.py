"""Dataset loading utilities for AFND (Arabic Fake News Detection) Dataset"""
import os
import json
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from typing import Tuple, Optional, Dict


def load_afnd_dataset(
    source_json_path: str = 'AFND/source.json',
    dataset_dir: str = 'AFND/Dataset',
    label_mapping: Optional[Dict[str, int]] = None,
    exclude_undecided: bool = True,
    shuffle: bool = True,
    random_state: int = 42
) -> pd.DataFrame:
    """
    Load AFND (Arabic Fake News Detection) dataset.
    
    Args:
        source_json_path: Path to source.json file containing labels
        dataset_dir: Directory containing source_N folders with articles
        label_mapping: Custom label mapping (default: credible=1, not credible=0, undecided=-1)
        exclude_undecided: Whether to exclude 'undecided' labeled articles
        shuffle: Whether to shuffle the dataset
        random_state: Random seed for reproducibility
        
    Returns:
        DataFrame with columns: text, title, published_date, label, source
    """
    # Default label mapping
    if label_mapping is None:
        label_mapping = {
            'credible': 0,          # 0 = credible/real
            'not credible': 1,      # 1 = not credible/fake
            'undecided': -1  # Will be filtered if exclude_undecided=True
        }
    
    # Load source labels from source.json
    with open(source_json_path, 'r', encoding='utf-8') as f:
        source_data = json.load(f)
    
    source_labels = source_data.get('root', {})
    print(f"Loaded {len(source_labels)} news sources from {source_json_path}")
    
    # Collect all articles
    articles_list = []
    sources_processed = 0
    sources_empty = 0
    
    for source_id, credibility in source_labels.items():
        # Path to source articles
        source_articles_path = Path(dataset_dir) / source_id / 'scraped_articles.json'
        
        if not source_articles_path.exists():
            sources_empty += 1
            continue
            
        try:
            # Load articles from this source
            with open(source_articles_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if not content:  # Skip empty files
                    sources_empty += 1
                    continue
                    
                # Parse JSON - articles are in array under 'articles' key
                data = json.loads(content)
                articles = data.get('articles', [])
                
                if not articles:
                    sources_empty += 1
                    continue
                
                # Process each article
                for article in articles:
                    articles_list.append({
                        'text': article.get('text', ''),
                        'title': article.get('title', ''),
                        'published_date': article.get('published date', ''),
                        'label': label_mapping.get(credibility, -1),
                        'source': source_id,
                        'credibility': credibility  # Keep original label for reference
                    })
                
                sources_processed += 1
                
        except (json.JSONDecodeError, Exception) as e:
            print(f"Warning: Could not load {source_articles_path}: {e}")
            sources_empty += 1
            continue
    
    print(f"Processed {sources_processed} sources with articles")
    print(f"Skipped {sources_empty} empty or invalid sources")
    
    # Create DataFrame
    df = pd.DataFrame(articles_list)
    
    if df.empty:
        raise ValueError("No articles loaded! Check dataset paths.")
    
    print(f"Total articles loaded: {len(df)}")
    
    # Remove empty texts
    initial_count = len(df)
    df = df[df['text'].str.strip() != ''].copy()
    removed = initial_count - len(df)
    if removed > 0:
        print(f"Removed {removed} articles with empty text")
    
    # Filter undecided if requested
    if exclude_undecided:
        initial_count = len(df)
        df = df[df['label'] != -1].copy()
        removed = initial_count - len(df)
        if removed > 0:
            print(f"Excluded {removed} 'undecided' articles")
    
    # Show label distribution
    print(f"\nLabel distribution:")
    print(df['credibility'].value_counts())
    print(f"\nNumeric labels:")
    print(df['label'].value_counts().sort_index())
    
    # Shuffle if requested
    if shuffle:
        df = df.sample(frac=1, random_state=random_state).reset_index(drop=True)
        print(f"Dataset shuffled with random_state={random_state}")
    
    return df


def load_split_merge(
    source_json_path: str = 'AFND/source.json', 
    dataset_dir: str = 'AFND/Dataset',
    test_size: float = 0.2,
    val_size: float = 0.1,
    exclude_undecided: bool = True,
    random_state: int = 42,
    save_merged: bool = False,
    output_dir: str = 'dataset/'
) -> Tuple[pd.DataFrame, ...]:
    """
    Load AFND dataset and split into train/val/test sets.
    
    Args:
        source_json_path: Path to source.json file
        dataset_dir: Directory containing source_N folders
        test_size: Proportion for test set (default 0.2)
        val_size: Proportion for validation set (default 0.1)
        exclude_undecided: Whether to exclude 'undecided' labeled articles
        random_state: Random seed for reproducibility
        save_merged: Whether to save merged dataset to CSV
        output_dir: Directory to save merged dataset
        
    Returns:
        Tuple of (train_df, val_df, test_df)
    """
    # Load full dataset
    df = load_afnd_dataset(
        source_json_path=source_json_path,
        dataset_dir=dataset_dir,
        exclude_undecided=exclude_undecided,
        shuffle=True,
        random_state=random_state
    )
    
    # Save merged dataset if requested
    if save_merged:
        os.makedirs(output_dir, exist_ok=True)
        merged_path = os.path.join(output_dir, 'merged_afnd.csv')
        df.to_csv(merged_path, index=False, encoding='utf-8')
        print(f"\nSaved merged dataset to: {merged_path}")
    
    # Perform stratified split
    train_df, val_df, test_df = stratified_split(
        df,
        train_size=1.0 - test_size - val_size,
        val_size=val_size,
        test_size=test_size,
        random_state=random_state
    )
    
    return train_df, val_df, test_df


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
        train_size: Proportion for training set
        val_size: Proportion for validation set
        test_size: Proportion for test set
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
    
    print(f"\nDataset split complete:")
    print(f"  Train: {len(train_df)} samples ({len(train_df)/len(df)*100:.1f}%)")
    print(f"  Val:   {len(val_df)} samples ({len(val_df)/len(df)*100:.1f}%)")
    print(f"  Test:  {len(test_df)} samples ({len(test_df)/len(df)*100:.1f}%)")
    
    print(f"\nLabel distribution:")
    print(f"  Train: {dict(train_df['label'].value_counts().sort_index())}")
    print(f"  Val:   {dict(val_df['label'].value_counts().sort_index())}")
    print(f"  Test:  {dict(test_df['label'].value_counts().sort_index())}")
    
    return train_df, val_df, test_df


def load_merged_dataset(merged_path: str = 'dataset/merged_afnd.csv') -> pd.DataFrame:
    """
    Load pre-merged AFND dataset from CSV
    
    Args:
        merged_path: Path to merged CSV file
        
    Returns:
        Merged DataFrame
    """
    if not os.path.exists(merged_path):
        raise FileNotFoundError(
            f"Merged dataset not found: {merged_path}\n"
            f"Please run load_split_merge() first with save_merged=True"
        )
    
    df = pd.read_csv(merged_path, encoding='utf-8')
    print(f"Loaded merged dataset: {len(df)} samples")
    print(f"Label distribution: {dict(df['label'].value_counts().sort_index())}")
    
    return df


if __name__ == "__main__":
    # Example usage
    print("Loading AFND Dataset...")
    train_df, val_df, test_df = load_split_merge(
        source_json_path='AFND/source.json',
        dataset_dir='AFND/Dataset',
        exclude_undecided=True,
        save_merged=True
    )
    
    print("\nSample articles:")
    print(train_df[['title', 'label', 'source']].head())
