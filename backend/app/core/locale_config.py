"""
Locale configuration for international data extraction.
Supports multiple languages and their specific formatting rules.
"""

from typing import Dict, Any
from dataclasses import dataclass


@dataclass
class LocaleConfig:
    """Configuration for a specific locale."""
    language: str
    decimal_separator: str
    thousands_separator: str
    currency_symbol: str
    currency_code: str
    date_format_examples: list[str]
    name_patterns: list[str]


# Locale configurations
LOCALE_CONFIGS: Dict[str, LocaleConfig] = {
    "pt": LocaleConfig(
        language="Portuguese",
        decimal_separator=",",
        thousands_separator=".",
        currency_symbol="R$",
        currency_code="BRL",
        date_format_examples=["12/01/2026", "12-01-2026", "12 de janeiro de 2026"],
        name_patterns=[
            r'\b([A-Z\u00C0-\u00DF][a-z\u00E0-\u017F]+(?:\s+[A-Z\u00C0-\u00DF][a-z\u00E0-\u017F]+)+)\b',  # Nomes completos
        ]
    ),
    "en": LocaleConfig(
        language="English",
        decimal_separator=".",
        thousands_separator=",",
        currency_symbol="$",
        currency_code="USD",
        date_format_examples=["01/12/2026", "2026-01-12", "January 12, 2026"],
        name_patterns=[
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b',  # Full names
            r'\b(?:Mr|Mrs|Ms|Dr|Prof)\.\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',  # Titles
        ]
    ),
    "de": LocaleConfig(
        language="German",
        decimal_separator=",",
        thousands_separator=".",
        currency_symbol="€",
        currency_code="EUR",
        date_format_examples=["12.01.2026", "12-01-2026", "12. Januar 2026"],
        name_patterns=[
            r'\b([A-Z\u00C0-\u00DF][a-z\u00E0-\u017F]+(?:\s+[A-Z\u00C0-\u00DF][a-z\u00E0-\u017F]+)+)\b',  # Nomes com Umlauts
            r'\b([A-Z\u00C0-\u00DF][a-z\u00E0-\u017F]+(?:-[A-Z\u00C0-\u00DF][a-z\u00E0-\u017F]+)+)\b',  # Nomes compostos
        ]
    ),
    "fr": LocaleConfig(
        language="French",
        decimal_separator=",",
        thousands_separator=" ",
        currency_symbol="€",
        currency_code="EUR",
        date_format_examples=["12/01/2026", "12-01-2026", "12 janvier 2026"],
        name_patterns=[
            r'\b([A-Z\u00C0-\u00DF][a-z\u00E0-\u017F]+(?:\s+[A-Z\u00C0-\u00DF][a-z\u00E0-\u017F]+)+)\b',
        ]
    ),
    "es": LocaleConfig(
        language="Spanish",
        decimal_separator=",",
        thousands_separator=".",
        currency_symbol="€",
        currency_code="EUR",
        date_format_examples=["12/01/2026", "12-01-2026", "12 de enero de 2026"],
        name_patterns=[
            r'\b([A-Z\u00C0-\u00DF][a-z\u00E0-\u017F]+(?:\s+[A-Z\u00C0-\u00DF][a-z\u00E0-\u017F]+)+)\b',
        ]
    ),
}


def get_locale_config(locale: str = "en") -> LocaleConfig:
    """
    Get locale configuration.
    
    Args:
        locale: Locale code (pt, en, de, fr, es)
        
    Returns:
        LocaleConfig object
    """
    return LOCALE_CONFIGS.get(locale, LOCALE_CONFIGS["en"])


def detect_locale_from_text(text: str) -> str:
    """
    Detect locale from text using language detection.
    
    Args:
        text: Text to analyze
        
    Returns:
        Detected locale code
    """
    try:
        from langdetect import detect
        from langdetect.lang_detect_exception import LangDetectException
        
        # Sample text for detection (first 500 chars for performance)
        sample = text[:500] if len(text) > 500 else text
        
        if not sample.strip():
            return "en"  # Default
        
        detected = detect(sample)
        
        # Map detected language to our supported locales
        lang_map = {
            "pt": "pt",
            "en": "en",
            "de": "de",
            "fr": "fr",
            "es": "es",
        }
        
        return lang_map.get(detected, "en")
        
    except (Exception, ImportError):
        # Fallback to English if detection fails
        return "en"

