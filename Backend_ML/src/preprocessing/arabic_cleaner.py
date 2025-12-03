"""
Arabic Text Preprocessing and Cleaning Module
Designed to improve fake news detection by normalizing Arabic text
"""

import re
import string
from typing import List, Optional

try:
    import pyarabic.araby as araby
    PYARABIC_AVAILABLE = True
except ImportError:
    PYARABIC_AVAILABLE = False
    print("Warning: pyarabic not installed. Using basic preprocessing.")


class ArabicCleaner:
    """
    Advanced Arabic text cleaner for fake news detection
    """
    
    def __init__(
        self,
        remove_diacritics: bool = True,
        remove_tatweel: bool = True,
        normalize_alef: bool = True,
        normalize_teh: bool = True,
        remove_non_arabic: bool = False,
        remove_urls: bool = True,
        remove_mentions: bool = True,
        remove_hashtags: bool = False,
        remove_numbers: bool = False,
        remove_punctuation: bool = False,
        remove_english: bool = False,
        lowercase_english: bool = True
    ):
        """
        Initialize Arabic cleaner with configuration
        
        Args:
            remove_diacritics: Remove Arabic diacritical marks (tashkeel)
            remove_tatweel: Remove elongation character (tatweel)
            normalize_alef: Normalize all Alef variants to simple Alef
            normalize_teh: Normalize Teh Marbuta
            remove_non_arabic: Remove all non-Arabic characters
            remove_urls: Remove URLs
            remove_mentions: Remove @ mentions
            remove_hashtags: Remove # hashtags
            remove_numbers: Remove digits
            remove_punctuation: Remove punctuation marks
            remove_english: Remove English characters
            lowercase_english: Lowercase English text
        """
        self.remove_diacritics = remove_diacritics
        self.remove_tatweel = remove_tatweel
        self.normalize_alef = normalize_alef
        self.normalize_teh = normalize_teh
        self.remove_non_arabic = remove_non_arabic
        self.remove_urls = remove_urls
        self.remove_mentions = remove_mentions
        self.remove_hashtags = remove_hashtags
        self.remove_numbers = remove_numbers
        self.remove_punctuation = remove_punctuation
        self.remove_english = remove_english
        self.lowercase_english = lowercase_english
        
        # Arabic stopwords (common words that don't add meaning)
        self.arabic_stopwords = {
            'في', 'من', 'على', 'إلى', 'هذا', 'هذه', 'ذلك', 'التي', 'الذي',
            'أن', 'أو', 'كان', 'لم', 'لن', 'إن', 'كل', 'قد', 'لا', 'ما',
            'هو', 'هي', 'أنا', 'نحن', 'أنت', 'أنتم', 'هم', 'هن', 'عن', 'مع',
            'إذا', 'كما', 'بعد', 'قبل', 'عند', 'منذ', 'حتى', 'ثم', 'أم', 'بل',
            'لكن', 'لكن', 'فقط', 'أيضا', 'كذلك', 'هنا', 'هناك', 'حيث', 'أين',
            'متى', 'كيف', 'لماذا', 'ماذا', 'من', 'أي', 'بعض', 'كثير', 'قليل'
        }
    
    def clean(self, text: str, remove_stopwords: bool = False) -> str:
        """
        Clean Arabic text with all configured preprocessing steps
        
        Args:
            text: Input Arabic text
            remove_stopwords: Whether to remove Arabic stopwords
            
        Returns:
            Cleaned text
        """
        if not text or not isinstance(text, str):
            return ""
        
        # Remove URLs
        if self.remove_urls:
            text = self._remove_urls(text)
        
        # Remove mentions and hashtags
        if self.remove_mentions:
            text = re.sub(r'@\w+', '', text)
        if self.remove_hashtags:
            text = re.sub(r'#\w+', '', text)
        
        # Use pyarabic if available
        if PYARABIC_AVAILABLE:
            # Remove diacritics (tashkeel)
            if self.remove_diacritics:
                text = araby.strip_tashkeel(text)
            
            # Remove tatweel (elongation)
            if self.remove_tatweel:
                text = araby.strip_tatweel(text)
        else:
            # Fallback: manual diacritic removal
            if self.remove_diacritics:
                arabic_diacritics = re.compile(r'[\u0617-\u061A\u064B-\u0652]')
                text = re.sub(arabic_diacritics, '', text)
            
            # Remove tatweel
            if self.remove_tatweel:
                text = re.sub(r'ـ', '', text)
        
        # Normalize Alef variants
        if self.normalize_alef:
            text = self._normalize_alef(text)
        
        # Normalize Teh Marbuta
        if self.normalize_teh:
            text = re.sub(r'[ةه]', 'ه', text)
        
        # Remove numbers
        if self.remove_numbers:
            # Remove both Arabic and English digits
            text = re.sub(r'[0-9\u0660-\u0669]', '', text)
        
        # Handle English text
        if self.remove_english:
            text = re.sub(r'[a-zA-Z]+', '', text)
        elif self.lowercase_english:
            text = text.lower()
        
        # Remove punctuation
        if self.remove_punctuation:
            # Arabic punctuation
            arabic_punct = r'[،؛؟«»]'
            text = re.sub(arabic_punct, '', text)
            # English punctuation
            text = text.translate(str.maketrans('', '', string.punctuation))
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove stopwords
        if remove_stopwords:
            words = text.split()
            text = ' '.join([w for w in words if w not in self.arabic_stopwords])
        
        # Remove non-Arabic if specified
        if self.remove_non_arabic:
            # Keep only Arabic letters and spaces
            text = re.sub(r'[^\u0600-\u06FF\s]', '', text)
        
        return text
    
    def _remove_urls(self, text: str) -> str:
        """Remove URLs from text"""
        # HTTP/HTTPS URLs
        text = re.sub(r'https?://\S+', '', text)
        # www URLs
        text = re.sub(r'www\.\S+', '', text)
        # URLs without protocol
        text = re.sub(r'\S+\.(com|net|org|edu|gov|io)\S*', '', text)
        return text
    
    def _normalize_alef(self, text: str) -> str:
        """
        Normalize different forms of Alef to a single form
        Alef variants: أ إ آ ا
        """
        # Normalize all Alef variants to simple Alef (ا)
        alef_variants = r'[أإآ]'
        text = re.sub(alef_variants, 'ا', text)
        return text
    
    def clean_batch(self, texts: List[str], remove_stopwords: bool = False) -> List[str]:
        """
        Clean a batch of texts
        
        Args:
            texts: List of texts to clean
            remove_stopwords: Whether to remove stopwords
            
        Returns:
            List of cleaned texts
        """
        return [self.clean(text, remove_stopwords) for text in texts]


# Preset configurations for different use cases

def get_light_cleaner() -> ArabicCleaner:
    """
    Light cleaning: Only essential normalization
    Good for preserving writing style (important for fake news detection)
    """
    return ArabicCleaner(
        remove_diacritics=True,
        remove_tatweel=True,
        normalize_alef=True,
        normalize_teh=False,
        remove_urls=True,
        remove_mentions=True,
        remove_hashtags=False,
        remove_numbers=False,
        remove_punctuation=False,
        remove_english=False,
        lowercase_english=True
    )


def get_standard_cleaner() -> ArabicCleaner:
    """
    Standard cleaning: Balanced preprocessing
    Recommended for most fake news detection tasks
    """
    return ArabicCleaner(
        remove_diacritics=True,
        remove_tatweel=True,
        normalize_alef=True,
        normalize_teh=True,
        remove_urls=True,
        remove_mentions=True,
        remove_hashtags=True,
        remove_numbers=False,
        remove_punctuation=False,
        remove_english=False,
        lowercase_english=True
    )


def get_aggressive_cleaner() -> ArabicCleaner:
    """
    Aggressive cleaning: Maximum normalization
    May lose some signal but reduces noise
    """
    return ArabicCleaner(
        remove_diacritics=True,
        remove_tatweel=True,
        normalize_alef=True,
        normalize_teh=True,
        remove_urls=True,
        remove_mentions=True,
        remove_hashtags=True,
        remove_numbers=True,
        remove_punctuation=True,
        remove_english=True,
        lowercase_english=True
    )


# Example usage
if __name__ == "__main__":
    # Test the cleaner
    cleaner = get_standard_cleaner()
    
    test_texts = [
        "هَذَا مِثَالٌ لِنَصٍّ عَرَبِيٍّ مَعَ تَشْكِيلٍ",
        "نصـــــــــــــــوص مطوّلة بالتطويل",
        "أإآا جميع أشكال الألف",
        "Check out this link: https://example.com",
        "مقال @username عن #موضوع_مهم"
    ]
    
    print("Arabic Text Cleaning Examples:\n")
    for text in test_texts:
        cleaned = cleaner.clean(text)
        print(f"Original: {text}")
        print(f"Cleaned:  {cleaned}\n")
