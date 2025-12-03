"""English text cleaning and preprocessing utilities"""
import re
import string
from typing import Optional


# Contraction mapping for expansion
CONTRACTIONS = {
    "ain't": "is not",
    "aren't": "are not",
    "can't": "cannot",
    "can't've": "cannot have",
    "could've": "could have",
    "couldn't": "could not",
    "didn't": "did not",
    "doesn't": "does not",
    "don't": "do not",
    "hadn't": "had not",
    "hasn't": "has not",
    "haven't": "have not",
    "he'd": "he would",
    "he'll": "he will",
    "he's": "he is",
    "how'd": "how did",
    "how'll": "how will",
    "how's": "how is",
    "i'd": "i would",
    "i'll": "i will",
    "i'm": "i am",
    "i've": "i have",
    "isn't": "is not",
    "it'd": "it would",
    "it'll": "it will",
    "it's": "it is",
    "let's": "let us",
    "mustn't": "must not",
    "shan't": "shall not",
    "she'd": "she would",
    "she'll": "she will",
    "she's": "she is",
    "should've": "should have",
    "shouldn't": "should not",
    "that's": "that is",
    "there's": "there is",
    "they'd": "they would",
    "they'll": "they will",
    "they're": "they are",
    "they've": "they have",
    "wasn't": "was not",
    "we'd": "we would",
    "we'll": "we will",
    "we're": "we are",
    "we've": "we have",
    "weren't": "were not",
    "what'll": "what will",
    "what're": "what are",
    "what's": "what is",
    "what've": "what have",
    "where'd": "where did",
    "where's": "where is",
    "who'll": "who will",
    "who's": "who is",
    "won't": "will not",
    "wouldn't": "would not",
    "you'd": "you would",
    "you'll": "you will",
    "you're": "you are",
    "you've": "you have",
}


def remove_html(text: str) -> str:
    """
    Remove HTML tags from text.
    
    Args:
        text: Input text
        
    Returns:
        Text with HTML tags removed
    """
    if not isinstance(text, str):
        return str(text)
    
    # Remove HTML tags
    html_pattern = re.compile(r'<.*?>')
    text = html_pattern.sub(r'', text)
    
    return text


def remove_urls(text: str) -> str:
    """
    Remove URLs from text.
    
    Args:
        text: Input text
        
    Returns:
        Text with URLs removed
    """
    if not isinstance(text, str):
        return str(text)
    
    # Remove URLs starting with http/https
    url_pattern = re.compile(r'https?://\S+|www\.\S+')
    text = url_pattern.sub(r'', text)
    
    return text


def normalize_whitespace(text: str) -> str:
    """
    Normalize whitespace (remove extra spaces, tabs, newlines).
    
    Args:
        text: Input text
        
    Returns:
        Text with normalized whitespace
    """
    if not isinstance(text, str):
        return str(text)
    
    # Replace multiple whitespace with single space
    text = re.sub(r'\s+', ' ', text)
    
    # Trim leading/trailing whitespace
    text = text.strip()
    
    return text


def expand_contractions(text: str, contraction_map: Optional[dict] = None) -> str:
    """
    Expand contractions (e.g., "can't" -> "cannot").
    
    Args:
        text: Input text
        contraction_map: Optional custom contraction mapping
        
    Returns:
        Text with contractions expanded
    """
    if not isinstance(text, str):
        return str(text)
    
    if contraction_map is None:
        contraction_map = CONTRACTIONS
    
    # Create pattern from contractions
    contractions_pattern = re.compile(
        '({})'.format('|'.join(contraction_map.keys())),
        flags=re.IGNORECASE | re.DOTALL
    )
    
    def expand_match(contraction):
        match = contraction.group(0)
        first_char = match[0]
        expanded = contraction_map.get(match.lower(), match)
        
        # Preserve capitalization
        if first_char.isupper():
            expanded = expanded.capitalize()
        
        return expanded
    
    text = contractions_pattern.sub(expand_match, text)
    return text


def remove_special_chars(text: str, keep_punctuation: bool = True) -> str:
    """
    Remove or normalize special characters.
    
    Args:
        text: Input text
        keep_punctuation: If True, keep standard punctuation
        
    Returns:
        Text with special characters handled
    """
    if not isinstance(text, str):
        return str(text)
    
    if keep_punctuation:
        # Remove non-ASCII and special characters but keep basic punctuation
        text = re.sub(r'[^\w\s' + re.escape(string.punctuation) + ']', '', text)
    else:
        # Remove all non-alphanumeric except spaces
        text = re.sub(r'[^\w\s]', '', text)
    
    return text


def basic_text_lowercase(text: str) -> str:
    """
    Convert text to lowercase.
    
    Args:
        text: Input text
        
    Returns:
        Lowercase text
    """
    if not isinstance(text, str):
        return str(text)
    
    return text.lower()


def clean_text(
    text: str,
    remove_html_tags: bool = True,
    remove_url: bool = True,
    expand_contract: bool = True,
    lowercase: bool = True,
    normalize_ws: bool = True,
    remove_special: bool = False
) -> str:
    """
    Apply all cleaning steps in pipeline.
    
    Args:
        text: Input text
        remove_html_tags: Remove HTML tags
        remove_url: Remove URLs
        expand_contract: Expand contractions
        lowercase: Convert to lowercase
        normalize_ws: Normalize whitespace
        remove_special: Remove special characters
        
    Returns:
        Cleaned text
    """
    if not isinstance(text, str):
        text = str(text)
    
    # Apply cleaning steps in order
    if remove_html_tags:
        text = remove_html(text)
    
    if remove_url:
        text = remove_urls(text)
    
    if expand_contract:
        text = expand_contractions(text)
    
    if remove_special:
        text = remove_special_chars(text, keep_punctuation=True)
    
    if lowercase:
        text = basic_text_lowercase(text)
    
    if normalize_ws:
        text = normalize_whitespace(text)
    
    return text


if __name__ == "__main__":
    # Test the cleaning functions
    sample_text = """
    <p>Hello! This is a <b>test</b> article.</p>
    You can't believe this! Check out https://example.com for more info.
    We're testing    multiple   spaces and
    newlines.
    """
    
    print("Original:")
    print(sample_text)
    print("\nCleaned:")
    print(clean_text(sample_text))
