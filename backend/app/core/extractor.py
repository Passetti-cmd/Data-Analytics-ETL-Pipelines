"""
International regex-based extraction engine for dates, monetary values, and names.
Supports multiple languages: Portuguese (PT), English (EN), German (DE), French (FR), Spanish (ES).
"""

import re
from typing import Dict, List, Optional, Any
from datetime import datetime

from app.core.locale_config import (
    get_locale_config,
    detect_locale_from_text,
    LocaleConfig
)
from app.core.data_formatter import DataFormatter


class DataExtractor:
    """
    Professional international data extraction engine using regex patterns.
    Extracts dates, monetary values, and names from raw text files.
    Supports multiple languages with locale-aware formatting.
    """
    
    def __init__(self, locale: Optional[str] = None) -> None:
        """
        Initialize the extractor with locale-specific patterns.
        
        Args:
            locale: Optional locale code (pt, en, de, fr, es). If None, auto-detects.
        """
        self.locale = locale
        self.locale_config: Optional[LocaleConfig] = None
        
        # Universal patterns (work for all locales)
        self.universal_date_patterns = [
            r'\b(\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z?)?)\b',  # ISO 8601
        ]
        
        # Universal name patterns (service names, APIs)
        self.universal_name_patterns = [
            r'\b([A-Z][a-zA-Z]+(?:-[A-Z][a-zA-Z]+)+)\b',  # Service names, APIs (e.g., "Auth-API")
            r'\b([A-Z]{2,}\s+[A-Z][a-z]+)\b',  # Acronym + word (e.g., "AWS Lambda")
            r'\b([A-Z][a-z]+\s+[A-Z][a-z]+)\b',  # Two-word capitalized (e.g., "Status Code")
        ]
        
        # Compile universal patterns
        self.universal_date_regex = re.compile('|'.join(self.universal_date_patterns), re.IGNORECASE)
        self.universal_name_regex = re.compile('|'.join(self.universal_name_patterns))
    
    def _get_locale_config(self, text: str) -> LocaleConfig:
        """Get locale configuration, auto-detecting if needed."""
        if self.locale_config is None:
            if self.locale:
                detected_locale = self.locale
            else:
                detected_locale = detect_locale_from_text(text)
            
            self.locale_config = get_locale_config(detected_locale)
        
        return self.locale_config
    
    def _get_locale_date_patterns(self, locale_config: LocaleConfig) -> List[str]:
        """Get date patterns for a specific locale."""
        # Universal patterns work for all
        patterns = self.universal_date_patterns.copy()
        
        # GLOBAL DATE PATTERNS - Accept all formats
        # This ensures we catch dates regardless of locale detection
        global_patterns = [
            r'\b(\d{1,2}[./-]\d{1,2}[./-]\d{2,4})\b',  # 12/01/2026, 12.01.2026, 12-01-2026 (ALL formats)
            r'\b(\d{4}[./-]\d{1,2}[./-]\d{1,2})\b',   # 2026-01-12, 2026.01.12, 2026/01/12
            r'\b(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4})\b',  # English months
            r'\b(\d{1,2}\s+(?:Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)[a-z]*\s+\d{2,4})\b',  # German months
            r'\b(\d{1,2}\s+(?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)[a-z]*\s+\d{2,4})\b',  # French months
            r'\b(\d{1,2}\s+(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)[a-z]*\s+\d{2,4})\b',  # Spanish months
            r'\b(\d{1,2}\s+(?:janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)[a-z]*\s+\d{2,4})\b',  # Portuguese months
        ]
        
        patterns.extend(global_patterns)
        
        return patterns
    
    def _get_locale_monetary_patterns(self, locale_config: LocaleConfig) -> List[str]:
        """Get monetary patterns for a specific locale - GLOBAL VERSATILE PATTERNS."""
        patterns = []
        
        # GLOBAL PATTERNS - Capture all formats regardless of locale
        
        # European format: 1.500,50 or 3.400,50 (dot=thousands, comma=decimal)
        number_pattern_eu = r'(\d{1,3}(?:\.\d{3})*,\d+|\d+,\d+|\d+(?:\.\d{3})*)'
        
        # US format: 1,500.50 (comma=thousands, dot=decimal)
        number_pattern_us = r'(\d{1,3}(?:,\d{3})*\.\d+|\d+\.\d+|\d+(?:,\d{3})*)'
        
        # Swiss format: 1'500.00 (apostrophe=thousands, dot=decimal)
        number_pattern_ch = r'(\d{1,3}(?:\'\d{3})*\.\d+|\d+\.\d+|\d+(?:\'\d{3})*)'
        
        # Simple numbers (no separators)
        number_pattern_simple = r'(\d+\.\d+|\d+,\d+|\d+)'
        
        # Currency symbols BEFORE number
        patterns.extend([
            rf'R\$\s*{number_pattern_eu}',  # R$ 1.500,50
            rf'R\$\s*{number_pattern_simple}',  # R$ 1500
            rf'(?<!R)\$\s*{number_pattern_us}',  # $ 1,500.50
            rf'(?<!R)\$\s*{number_pattern_simple}',  # $ 1500
            rf'€\s*{number_pattern_eu}',  # € 1.500,50
            rf'€\s*{number_pattern_simple}',  # € 1500
            rf'£\s*{number_pattern_us}',  # £ 1,500.50
            rf'£\s*{number_pattern_simple}',  # £ 1500
        ])
        
        # Currency symbols AFTER number (common in German/European)
        patterns.extend([
            rf'{number_pattern_eu}\s*€',  # 3.400,50 €
            rf'{number_pattern_eu}\s*EUR',  # 3.400,50 EUR
            rf'{number_pattern_us}\s*\$',  # 1,500.50 $
            rf'{number_pattern_us}\s*USD',  # 1,500.50 USD
            rf'{number_pattern_ch}\s*CHF',  # 1'500.00 CHF
            rf'{number_pattern_simple}\s*€',  # 1500 €
            rf'{number_pattern_simple}\s*\$',  # 1500 $
        ])
        
        # Currency words
        patterns.extend([
            rf'{number_pattern_eu}\s+(?:euros|euro|reais|real)',  # 1.500,50 euros
            rf'{number_pattern_us}\s+(?:dollars|dollar|pounds|pound)',  # 1,500.50 dollars
            rf'{number_pattern_ch}\s+CHF',  # 1'500.00 CHF
        ])
        
        # Special patterns with currency in middle or specific formats
        patterns.extend([
            rf'Betrag:\s*{number_pattern_eu}\s*€',  # Betrag: 4.800,00 €
            rf'Amount:\s*{number_pattern_us}\s*\$',  # Amount: $ 2,500.80
            rf'Valor:\s*R\$\s*{number_pattern_eu}',  # Valor: R$ 1.250,50
            rf'Fee:\s*{number_pattern_ch}\s*CHF',  # Fee: 1'500.00 CHF
            rf'Cost:\s*£\s*{number_pattern_us}',  # Cost: £ 850.25
        ])
        
        return patterns
    
    def extract_dates(self, text: str) -> List[str]:
        """
        Extract date patterns from text using locale-aware patterns.
        
        Args:
            text: Raw text content to extract from
            
        Returns:
            List of found date strings
        """
        locale_config = self._get_locale_config(text)
        date_patterns = self._get_locale_date_patterns(locale_config)
        date_regex = re.compile('|'.join(date_patterns), re.IGNORECASE)
        
        dates: List[str] = []
        matches = date_regex.finditer(text)
        
        for match in matches:
            date_str = None
            if match.groups():
                for group in match.groups():
                    if group:
                        date_str = group
                        break
            else:
                date_str = match.group(0)
            
            if date_str and date_str not in dates:
                dates.append(date_str)
        
        return dates
    
    def extract_monetary_values(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract monetary values from text using locale-aware formatting.
        Uses pandas for data normalization and formatting.
        
        Args:
            text: Raw text content to extract from
            
        Returns:
            List of dictionaries with formatted monetary values
        """
        locale_config = self._get_locale_config(text)
        monetary_patterns = self._get_locale_monetary_patterns(locale_config)
        
        raw_monetary_values: List[Dict[str, str]] = []
        seen_matches = set()
        seen_values = set()  # Track unique value+currency combinations
        
        for pattern in monetary_patterns:
            try:
                regex = re.compile(pattern, re.IGNORECASE)
                matches = regex.finditer(text)
                
                for match in matches:
                    full_match = match.group(0)
                    
                    if full_match in seen_matches:
                        continue
                    seen_matches.add(full_match)
                    
                    # Get the first non-empty group (value)
                    value_str = None
                    if match.groups():
                        for group in match.groups():
                            if group:
                                value_str = group
                                break
                    
                    if not value_str:
                        continue
                    
                    # Determine currency
                    currency = locale_config.currency_code
                    if 'R$' in full_match:
                        currency = 'BRL'
                    elif '€' in full_match or 'EUR' in full_match.upper():
                        currency = 'EUR'
                    elif '£' in full_match:
                        currency = 'GBP'
                    elif '$' in full_match and 'R$' not in full_match:
                        currency = 'USD'
                    elif 'CHF' in full_match:
                        currency = 'CHF'
                    elif any(word in full_match.lower() for word in ['reais', 'real']):
                        currency = 'BRL'
                    elif any(word in full_match.lower() for word in ['euros', 'euro']):
                        currency = 'EUR'
                    elif any(word in full_match.lower() for word in ['pounds', 'pound']):
                        currency = 'GBP'
                    elif any(word in full_match.lower() for word in ['dollars', 'dollar']):
                        currency = 'USD'
                    
                    # Deduplicate by value+currency combination
                    value_key = f"{value_str}|{currency}"
                    if value_key not in seen_values:
                        seen_values.add(value_key)
                        raw_monetary_values.append({
                            'value': value_str,
                            'currency': currency,
                            'raw_match': full_match
                        })
            except re.error:
                # Skip invalid regex patterns
                continue
        
        # Use pandas formatter to normalize and format values
        formatted_values = DataFormatter.format_monetary_values(raw_monetary_values, locale_config)
        
        return formatted_values
    
    def extract_names(self, text: str) -> List[str]:
        """
        Extract potential names from text, supporting Unicode characters (Umlauts).
        
        Args:
            text: Raw text content to extract from
            
        Returns:
            List of potential name strings
        """
        locale_config = self._get_locale_config(text)
        
        # Combine universal and locale-specific patterns
        all_patterns = self.universal_name_patterns.copy()
        all_patterns.extend(locale_config.name_patterns)
        
        # Add comprehensive Unicode support for names (ä, ö, ü, ß, à, é, ç, etc.)
        # Using \w with Unicode flag to match all word characters including accented ones
        unicode_patterns = [
            # Full names with accents/Umlauts - using \w for Unicode word characters
            r'\b([A-Z\w][a-z\w]+(?:\s+[A-Z\w][a-z\w]+)+)\b',
            # Compound names with hyphens (Hans-Ulrich, O'Connor)
            r'\b([A-Z\w][a-z\w]+(?:-[A-Z\w][a-z\w]+)+)\b',
            # Names with apostrophes (O'Connor, D'Angelo)
            r"\b([A-Z\w][a-z\w]+(?:'[A-Z\w][a-z\w]+)+)\b",
            # Single capitalized word with accents (for titles like "Dr.", "Prof.")
            r'\b(?:Dr|Mr|Mrs|Ms|Prof|Sr|Sra)\.\s+([A-Z\w][a-z\w]+(?:\s+[A-Z\w][a-z\w]+)*)\b',
        ]
        all_patterns.extend(unicode_patterns)
        
        name_regex = re.compile('|'.join(all_patterns), re.UNICODE)
        names: List[str] = []
        matches = name_regex.finditer(text)
        
        for match in matches:
            name_str = None
            if match.groups():
                for group in match.groups():
                    if group:
                        name_str = group
                        break
            else:
                name_str = match.group(0)
            
            if name_str:
                name_str = ' '.join(name_str.split())
                
                if name_str and name_str not in names:
                    false_positives = [
                        'January', 'February', 'March', 'April', 'May', 'June',
                        'July', 'August', 'September', 'October', 'November', 'December',
                        'Januar', 'Februar', 'März', 'April', 'Mai', 'Juni',
                        'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember',
                        'MB Region', 'GB Region', 'KB Region'
                    ]
                    
                    words = name_str.split()
                    if len(words) == 1 and len(name_str) <= 2:
                        continue
                    
                    # Enhanced filtering
                    false_positives = [
                        # English months
                        'January', 'February', 'March', 'April', 'May', 'June',
                        'July', 'August', 'September', 'October', 'November', 'December',
                        # German months
                        'Januar', 'Februar', 'März', 'April', 'Mai', 'Juni',
                        'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember',
                        # Technical terms
                        'MB Region', 'GB Region', 'KB Region', 'Memory', 'Status Code',
                        'Build ID', 'Request Id', 'Localize-API', 'AWS Lambda',
                        # Common false positives
                        'START GLOBAL', 'LOG SESSION', 'triggered successfully',
                        'System läuft', 'Keine Fehler', 'Equipamento enviado',
                        'Payment received', 'Infrastructure update'
                    ]
                    
                    words = name_str.split()
                    
                    # Filter criteria
                    if len(words) == 1 and len(name_str) <= 2:
                        continue
                    
                    # Skip if contains numbers (likely not a name)
                    if any(char.isdigit() for char in name_str):
                        continue
                    
                    # Skip if all words are too short
                    if all(len(word) <= 2 for word in words):
                        continue
                    
                    # Skip if contains common technical terms
                    if any(term.lower() in name_str.lower() for term in false_positives):
                        continue
                    
                    # Must have at least one word with 3+ characters
                    if not any(len(word) >= 3 for word in words):
                        continue
                    
                    # Skip single words that are too short
                    if len(words) == 1 and len(name_str) < 4:
                        continue
                    
                    # Skip if contains common verbs/technical terms (multi-language)
                    skip_words = ['test', 'values', 'system', 'triggered', 'successfully', 
                                 'payment', 'received', 'via', 'bank', 'transfer', 
                                 'infrastructure', 'update', 'data', 'center']
                    if any(skip.lower() in name_str.lower() for skip in skip_words):
                        continue
                    
                    # Skip if starts with lowercase (likely not a name)
                    if name_str and name_str[0].islower():
                        continue
                    
                    # Final validation
                    if len(name_str) > 2 and len(name_str) < 100:
                        names.append(name_str)
        
        return names
    
    def extract_all(self, text: str, locale: Optional[str] = None) -> Dict[str, Any]:
        """
        Extract all data types from text in a single pass.
        Uses pandas for data formatting and normalization.
        
        Args:
            text: Raw text content to extract from
            locale: Optional locale override (pt, en, de, fr, es)
            
        Returns:
            Dictionary containing all extracted data with detected locale and statistics
        """
        # Override locale if provided
        if locale:
            self.locale = locale
            self.locale_config = None  # Reset to force reload
        
        locale_config = self._get_locale_config(text)
        detected_locale = self.locale or detect_locale_from_text(text)
        
        dates = self.extract_dates(text)
        monetary_values = self.extract_monetary_values(text)
        names = self.extract_names(text)
        
        # Create pandas DataFrames for analysis
        dates_df = DataFormatter.create_dates_dataframe(dates)
        monetary_df = DataFormatter.create_monetary_dataframe(monetary_values)
        names_df = DataFormatter.create_names_dataframe(names)
        
        # Calculate statistics using pandas
        currency_stats = DataFormatter.get_currency_statistics(monetary_values)
        
        return {
            'dates': dates,
            'monetary_values': monetary_values,
            'names': names,
            'extraction_timestamp': datetime.utcnow().isoformat(),
            'detected_locale': detected_locale,
            'locale_language': locale_config.language,
            'total_matches': {
                'dates': len(dates),
                'monetary_values': len(monetary_values),
                'names': len(names)
            },
            'statistics': {
                'currency_distribution': currency_stats,
                'valid_dates': int(dates_df['is_valid'].sum()) if not dates_df.empty else 0,
                'total_monetary_value': float(monetary_df['numeric_value'].sum()) if not monetary_df.empty and 'numeric_value' in monetary_df.columns else 0.0,
                'average_name_length': float(names_df['length'].mean()) if not names_df.empty else 0.0
            }
        }
