"""
Data formatting and normalization using pandas.
Handles locale-aware number formatting, currency conversion, and data cleaning.
"""

import pandas as pd
import re
from typing import Dict, List, Optional, Any
from decimal import Decimal, InvalidOperation

from app.core.locale_config import LocaleConfig


class DataFormatter:
    """
    Format and normalize extracted data using pandas.
    Handles locale-specific number formatting and currency conversion.
    """
    
    @staticmethod
    def normalize_monetary_value(value_str: str, locale_config: LocaleConfig) -> Dict[str, Any]:
        """
        Normalize monetary value string to standardized format.
        Handles European (1.500,50), US (1,500.50), and Swiss (1'500.00) formats.
        
        Args:
            value_str: Raw value string (e.g., "1.500,50" or "1,500.50")
            locale_config: Locale configuration
            
        Returns:
            Dictionary with normalized value and metadata
        """
        try:
            # Remove currency symbols and clean
            cleaned = value_str.strip()
            
            # Detect format by separators
            has_comma = ',' in cleaned
            has_dot = '.' in cleaned
            has_apostrophe = "'" in cleaned
            
            # Swiss format: 1'500.00
            if has_apostrophe and has_dot:
                cleaned = cleaned.replace("'", "")
                numeric_value = float(cleaned)
                formatted = f"{numeric_value:,.2f}".replace(",", "'")
            
            # European format: 1.500,50 or 3.400,00
            elif has_comma and has_dot:
                # Count dots - if more than one, dots are thousands separators
                dot_count = cleaned.count(".")
                comma_pos = cleaned.rfind(",")
                dot_pos = cleaned.rfind(".")
                
                # If comma comes after last dot, comma is decimal separator
                if comma_pos > dot_pos:
                    # Format: 1.500,50 or 3.400,00
                    # Remove all dots (thousands), keep comma (decimal)
                    cleaned = cleaned.replace(".", "")
                    cleaned = cleaned.replace(",", ".")
                else:
                    # Format: 1,500.50 (US format with comma)
                    cleaned = cleaned.replace(",", "")
                
                numeric_value = float(cleaned)
                # Format back: 1500.50 -> "1.500,50"
                parts = f"{numeric_value:.2f}".split(".")
                integer_part = parts[0]
                decimal_part = parts[1] if len(parts) > 1 else "00"
                # Add thousands separator
                integer_formatted = f"{int(integer_part):,}".replace(",", ".")
                formatted = f"{integer_formatted},{decimal_part}"
            
            # US format: 1,500.50
            elif has_dot and not has_comma:
                cleaned = cleaned.replace(",", "")
                numeric_value = float(cleaned)
                formatted = f"{numeric_value:,.2f}"
            
            # Simple number
            else:
                # Try to parse as is
                cleaned = cleaned.replace(",", ".").replace("'", "")
                numeric_value = float(cleaned)
                formatted = f"{numeric_value:,.2f}"
            
            return {
                "original": value_str,
                "normalized": formatted,
                "numeric": numeric_value,
                "is_valid": True
            }
        except (ValueError, InvalidOperation, AttributeError):
            return {
                "original": value_str,
                "normalized": value_str,
                "numeric": None,
                "is_valid": False
            }
    
    @staticmethod
    def format_monetary_values(monetary_values: List[Dict[str, str]], locale_config: LocaleConfig) -> List[Dict[str, Any]]:
        """
        Format and normalize list of monetary values using pandas.
        
        Args:
            monetary_values: List of raw monetary value dictionaries
            locale_config: Locale configuration
            
        Returns:
            List of formatted monetary value dictionaries
        """
        if not monetary_values:
            return []
        
        # Convert to DataFrame for easier manipulation
        df = pd.DataFrame(monetary_values)
        
        # Normalize values
        formatted_values = []
        for _, row in df.iterrows():
            value_str = row.get('value', '')
            currency = row.get('currency', locale_config.currency_code)
            raw_match = row.get('raw_match', '')
            
            # Normalize the value
            normalized = DataFormatter.normalize_monetary_value(value_str, locale_config)
            
            formatted_value = {
                'value': normalized['normalized'],
                'original_value': normalized['original'],
                'numeric_value': normalized['numeric'],
                'currency': currency,
                'raw_match': raw_match,
                'is_valid': normalized['is_valid']
            }
            
            formatted_values.append(formatted_value)
        
        return formatted_values
    
    @staticmethod
    def create_summary_dataframe(extraction_result: Dict[str, Any]) -> pd.DataFrame:
        """
        Create a pandas DataFrame summary of extraction results.
        
        Args:
            extraction_result: Complete extraction result dictionary
            
        Returns:
            DataFrame with summary statistics
        """
        summary_data = {
            'Category': ['Dates', 'Monetary Values', 'Names', 'Total'],
            'Count': [
                extraction_result.get('total_matches', {}).get('dates', 0),
                extraction_result.get('total_matches', {}).get('monetary_values', 0),
                extraction_result.get('total_matches', {}).get('names', 0),
                sum(extraction_result.get('total_matches', {}).values())
            ]
        }
        
        return pd.DataFrame(summary_data)
    
    @staticmethod
    def create_monetary_dataframe(monetary_values: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Create DataFrame from monetary values for analysis.
        
        Args:
            monetary_values: List of formatted monetary value dictionaries
            
        Returns:
            DataFrame with monetary values
        """
        if not monetary_values:
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame(monetary_values)
        
        # Add calculated columns
        if 'numeric_value' in df.columns:
            df['numeric_value'] = pd.to_numeric(df['numeric_value'], errors='coerce')
            
            # Group by currency for statistics
            if 'currency' in df.columns:
                currency_stats = df.groupby('currency')['numeric_value'].agg(['sum', 'mean', 'count'])
                df['currency_total'] = df.groupby('currency')['numeric_value'].transform('sum')
        
        return df
    
    @staticmethod
    def create_dates_dataframe(dates: List[str]) -> pd.DataFrame:
        """
        Create DataFrame from dates for analysis.
        
        Args:
            dates: List of date strings
            
        Returns:
            DataFrame with parsed dates
        """
        if not dates:
            return pd.DataFrame(columns=['date_string', 'parsed_date'])
        
        df = pd.DataFrame({'date_string': dates})
        
        # Try to parse dates
        df['parsed_date'] = pd.to_datetime(df['date_string'], errors='coerce')
        df['is_valid'] = df['parsed_date'].notna()
        
        # Extract date components
        if df['parsed_date'].notna().any():
            df['year'] = df['parsed_date'].dt.year
            df['month'] = df['parsed_date'].dt.month
            df['day'] = df['parsed_date'].dt.day
            df['day_of_week'] = df['parsed_date'].dt.day_name()
        
        return df
    
    @staticmethod
    def create_names_dataframe(names: List[str]) -> pd.DataFrame:
        """
        Create DataFrame from names for analysis.
        
        Args:
            names: List of name strings
            
        Returns:
            DataFrame with name analysis
        """
        if not names:
            return pd.DataFrame(columns=['name', 'word_count', 'length'])
        
        df = pd.DataFrame({'name': names})
        df['word_count'] = df['name'].str.split().str.len()
        df['length'] = df['name'].str.len()
        df['has_special_chars'] = df['name'].str.contains(r'[^\w\s]', regex=True, na=False)
        
        return df
    
    @staticmethod
    def get_currency_statistics(monetary_values: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate statistics for monetary values by currency.
        
        Args:
            monetary_values: List of formatted monetary value dictionaries
            
        Returns:
            Dictionary with currency statistics
        """
        if not monetary_values:
            return {}
        
        df = DataFormatter.create_monetary_dataframe(monetary_values)
        
        if df.empty or 'currency' not in df.columns or 'numeric_value' not in df.columns:
            return {}
        
        stats_dict = df.groupby('currency')['numeric_value'].agg(['sum', 'mean', 'count', 'min', 'max'])
        stats = {}
        for currency, row in stats_dict.iterrows():
            stats[currency] = {
                'total': float(row['sum']) if pd.notna(row['sum']) else 0.0,
                'average': float(row['mean']) if pd.notna(row['mean']) else 0.0,
                'count': int(row['count']),
                'min': float(row['min']) if pd.notna(row['min']) else 0.0,
                'max': float(row['max']) if pd.notna(row['max']) else 0.0
            }
        
        return stats

