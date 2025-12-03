"""Arabic/Darija/Arabizi preprocessing utilities"""
import re
from typing import Optional


# Arabizi to Arabic transliteration mapping (basic)
ARABIZI_TO_ARABIC = {
    '2': 'ء',
    '3': 'ع',
    '5': 'خ',
    '6': 'ط',
    '7': 'ح',
    '8': 'ق',
    '9': 'ص',
    'a': 'ا',
    'b': 'ب',
    't': 'ت',
    'th': 'ث',
    'j': 'ج',
    'kh': 'خ',
    'd': 'د',
    'dh': 'ذ',
    'r': 'ر',
    'z': 'ز',
    's': 'س',
    'sh': 'ش',
    'gh': 'غ',
    'f': 'ف',
    'k': 'ك',
    'l': 'ل',
    'm': 'م',
    'n': 'ن',
    'h': 'ه',
    'w': 'و',
    'y': 'ي',
}


def is_arabizi(text: str, threshold: float = 0.3) -> bool:
    """
    Detect if text is likely Arabizi (Arabic written in Latin script with numbers).
    
    Args:
        text: Input text
        threshold: Minimum ratio of digit characters to consider as Arabizi
        
    Returns:
        True if likely Arabizi, False otherwise
    """
    if not isinstance(text, str) or not text:
        return False
    
    # Count digits that are common in Arabizi (2, 3, 5, 6, 7, 8, 9)
    arabizi_digits = '2356789'
    digit_count = sum(1 for char in text if char in arabizi_digits)
    
    # Also check for latin characters
    latin_count = sum(1 for char in text if char.isalpha() and ord(char) < 128)
    
    total_chars = len(text.replace(' ', ''))
    
    if total_chars == 0:
        return False
    
    # If text has arabizi digits and latin characters, likely Arabizi
    digit_ratio = digit_count / total_chars
    
    return digit_ratio >= threshold and latin_count > 0


def transliterate_arabizi_to_arabic(text: str) -> str:
    """
    Convert Arabizi text to Arabic script (basic transliteration).
    
    NOTE: This is a placeholder implementation. For production use,
    consider using a library like 'pyarabic' or a dedicated transliteration service.
    
    Args:
        text: Arabizi text
        
    Returns:
        Transliterated Arabic text
    """
    if not isinstance(text, str):
        return str(text)
    
    result = text.lower()
    
    # Replace two-character sequences first
    for arabizi, arabic in sorted(ARABIZI_TO_ARABIC.items(), key=lambda x: len(x[0]), reverse=True):
        result = result.replace(arabizi, arabic)
    
    return result


def normalize_arabic(text: str) -> str:
    """
    Normalize Arabic text (remove diacritics, normalize letter forms).
    
    Args:
        text: Arabic text
        
    Returns:
        Normalized Arabic text
    """
    if not isinstance(text, str):
        return str(text)
    
    # Remove Arabic diacritics (tashkeel)
    arabic_diacritics = re.compile(r'[\u064B-\u065F\u0670]')
    text = arabic_diacritics.sub('', text)
    
    # Normalize Alef variants
    text = re.sub(r'[إأآا]', 'ا', text)
    
    # Normalize Teh Marbuta
    text = re.sub(r'ة', 'ه', text)
    
    # Normalize Yeh variants
    text = re.sub(r'[يى]', 'ي', text)
    
    return text


def remove_arabic_tatweel(text: str) -> str:
    """
    Remove Arabic tatweel (elongation character).
    
    Args:
        text: Arabic text
        
    Returns:
        Text without tatweel
    """
    if not isinstance(text, str):
        return str(text)
    
    return text.replace('ـ', '')


def clean_arabic_text(
    text: str,
    normalize: bool = True,
    remove_tatweel: bool = True,
    remove_diacritics: bool = True
) -> str:
    """
    Clean and normalize Arabic text.
    
    Args:
        text: Input Arabic text
        normalize: Apply normalization
        remove_tatweel: Remove elongation character
        remove_diacritics: Remove diacritics (handled in normalize_arabic)
        
    Returns:
        Cleaned Arabic text
    """
    if not isinstance(text, str):
        return str(text)
    
    if remove_tatweel:
        text = remove_arabic_tatweel(text)
    
    if normalize:
        text = normalize_arabic(text)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text


def preprocess_multilingual(text: str, auto_detect: bool = True) -> str:
    """
    Preprocess text with automatic language detection and appropriate cleaning.
    
    This is a placeholder that can be extended with real translation services.
    For production: integrate Google Translate API, DeepL, or similar.
    
    Args:
        text: Input text (English, Arabic, Darija, or Arabizi)
        auto_detect: Automatically detect and handle Arabizi
        
    Returns:
        Preprocessed text
    """
    if not isinstance(text, str):
        return str(text)
    
    # Auto-detect Arabizi and transliterate
    if auto_detect and is_arabizi(text):
        # Transliterate to Arabic
        text = transliterate_arabizi_to_arabic(text)
        # Clean Arabic
        text = clean_arabic_text(text)
        
        # TODO: Add translation to English here for training
        # For now, we return the Arabic text
        # In production: text = translate_to_english(text)
        
    # Check if text contains Arabic characters
    elif any('\u0600' <= char <= '\u06FF' for char in text):
        # Clean Arabic text
        text = clean_arabic_text(text)
        
        # TODO: Add translation to English here for training
        # For now, we return the Arabic text
        # In production: text = translate_to_english(text)
    
    return text


if __name__ == "__main__":
    # Test Arabizi detection and transliteration
    test_texts = [
        "marhaba 3la kolkom",  # Arabizi
        "This is English text",  # English
        "مرحبا بكم",  # Arabic
        "ki dayr a sa7bi",  # Darija in Arabizi
    ]
    
    for text in test_texts:
        print(f"Original: {text}")
        print(f"Is Arabizi: {is_arabizi(text)}")
        print(f"Preprocessed: {preprocess_multilingual(text)}")
        print()
