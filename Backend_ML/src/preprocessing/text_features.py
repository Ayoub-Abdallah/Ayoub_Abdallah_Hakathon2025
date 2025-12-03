"""Text feature extraction utilities"""
import pandas as pd
import numpy as np
from typing import Union, List
import string


def compute_char_count(text: str) -> int:
    """Count total characters in text."""
    return len(str(text))


def compute_word_count(text: str) -> int:
    """Count total words in text."""
    return len(str(text).split())


def compute_avg_word_length(text: str) -> float:
    """Compute average word length."""
    words = str(text).split()
    if not words:
        return 0.0
    return sum(len(word) for word in words) / len(words)


def compute_punctuation_count(text: str) -> int:
    """Count punctuation characters."""
    return sum(1 for char in str(text) if char in string.punctuation)


def compute_uppercase_ratio(text: str) -> float:
    """Compute ratio of uppercase letters."""
    text_str = str(text)
    if not text_str:
        return 0.0
    uppercase_count = sum(1 for char in text_str if char.isupper())
    return uppercase_count / len(text_str)


def compute_digit_count(text: str) -> int:
    """Count digit characters."""
    return sum(1 for char in str(text) if char.isdigit())


def compute_stopword_ratio(text: str, stopwords: List[str] = None) -> float:
    """
    Compute ratio of stopwords to total words.
    
    Args:
        text: Input text
        stopwords: List of stopwords (if None, uses basic English stopwords)
        
    Returns:
        Ratio of stopwords
    """
    if stopwords is None:
        # Basic English stopwords
        stopwords = {
            'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
            'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
            'to', 'was', 'will', 'with', 'this', 'but', 'they', 'have', 'had',
            'what', 'when', 'where', 'who', 'which', 'why', 'how'
        }
    
    words = str(text).lower().split()
    if not words:
        return 0.0
    
    stopword_count = sum(1 for word in words if word in stopwords)
    return stopword_count / len(words)


def compute_exclamation_count(text: str) -> int:
    """Count exclamation marks."""
    return str(text).count('!')


def compute_question_count(text: str) -> int:
    """Count question marks."""
    return str(text).count('?')


def compute_sentiment(text: str) -> float:
    """
    Compute sentiment polarity using VADER.
    Returns a value between -1 (negative) and 1 (positive).
    
    Note: Requires vaderSentiment package. Returns 0.0 if not available.
    """
    try:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        analyzer = SentimentIntensityAnalyzer()
        scores = analyzer.polarity_scores(str(text))
        return scores['compound']
    except ImportError:
        # Return neutral if VADER not available
        return 0.0


def extract_text_features(
    texts: Union[pd.Series, List[str], str],
    include_sentiment: bool = True
) -> pd.DataFrame:
    """
    Extract handcrafted features from text.
    
    Args:
        texts: Text data (Series, list, or single string)
        include_sentiment: Whether to include sentiment analysis
        
    Returns:
        DataFrame with extracted features
    """
    # Convert to Series if needed
    if isinstance(texts, str):
        texts = pd.Series([texts])
    elif isinstance(texts, list):
        texts = pd.Series(texts)
    
    features = pd.DataFrame()
    
    # Basic counts
    features['char_count'] = texts.apply(compute_char_count)
    features['word_count'] = texts.apply(compute_word_count)
    features['avg_word_len'] = texts.apply(compute_avg_word_length)
    
    # Punctuation and special characters
    features['punct_count'] = texts.apply(compute_punctuation_count)
    features['uppercase_ratio'] = texts.apply(compute_uppercase_ratio)
    features['digit_count'] = texts.apply(compute_digit_count)
    
    # Stopwords
    features['stopword_ratio'] = texts.apply(compute_stopword_ratio)
    
    # Special punctuation
    features['exclamation_count'] = texts.apply(compute_exclamation_count)
    features['question_count'] = texts.apply(compute_question_count)
    
    # Sentiment (optional)
    if include_sentiment:
        features['sentiment'] = texts.apply(compute_sentiment)
    
    return features


def extract_features_from_dataframe(
    df: pd.DataFrame,
    text_column: str = 'text',
    include_sentiment: bool = True
) -> pd.DataFrame:
    """
    Extract features from a DataFrame text column.
    
    Args:
        df: Input DataFrame
        text_column: Name of the text column
        include_sentiment: Whether to include sentiment
        
    Returns:
        DataFrame with original data + extracted features
    """
    features = extract_text_features(df[text_column], include_sentiment)
    
    # Combine with original dataframe
    result = pd.concat([df.reset_index(drop=True), features], axis=1)
    
    return result


if __name__ == "__main__":
    # Test feature extraction
    sample_texts = [
        "This is a SHORT article!",
        "This is a much longer article with many more words and complex sentence structures. It contains various punctuation marks!!! And questions?",
        "BREAKING NEWS: Something IMPORTANT happened today!!!"
    ]
    
    features = extract_text_features(sample_texts)
    print(features)
