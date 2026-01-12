# 🌍 International Support - Multi-Language Data Extraction

## Overview

The Intelligence Log Extractor now supports **multiple languages and locales** with automatic language detection and locale-aware data formatting using **pandas** for robust data processing.

## Supported Languages

- 🇧🇷 **Portuguese (PT)** - Brazil/Portugal
- 🇺🇸 **English (EN)** - US/UK
- 🇩🇪 **German (DE)** - Germany/Austria/Switzerland
- 🇫🇷 **French (FR)** - France/Belgium/Switzerland
- 🇪🇸 **Spanish (ES)** - Spain/Latin America

## Key Features

### 1. Automatic Language Detection

The system automatically detects the language of input text using `langdetect`:

```python
# Auto-detects: "de" (German)
text = "Auftrag #DE-110: Betrag 3.400,50 € | Datum: 14.01.2026"
result = extractor.extract_all(text)
# result['detected_locale'] = "de"
# result['locale_language'] = "German"
```

### 2. Locale-Aware Date Formats

| Locale | Format Examples |
|--------|----------------|
| **DE** | `14.01.2026`, `12. Januar 2026` |
| **EN** | `01/12/2026`, `January 12, 2026`, `2026-01-12` |
| **PT** | `15/01/2026`, `12-01-2026` |
| **FR** | `12/01/2026`, `12 janvier 2026` |
| **ES** | `12/01/2026`, `12 de enero de 2026` |

### 3. Locale-Aware Monetary Values

#### European Format (DE, PT, FR, ES)
- **Thousands separator**: `.` (dot)
- **Decimal separator**: `,` (comma)
- **Example**: `3.400,50 €` = 3,400.50 EUR

#### US Format (EN)
- **Thousands separator**: `,` (comma)
- **Decimal separator**: `.` (dot)
- **Example**: `$1,500.50` = 1,500.50 USD

### 4. Unicode Support for Names

Supports special characters and Umlauts:
- **German**: `Günther Müller`, `Jürgen Süßmann`
- **French**: `François Dubois`, `José García`
- **Portuguese**: `João Silva`, `María García`

## Pandas Integration

### Data Normalization

Pandas is used for:
- **Value formatting**: Converts `"3.400,50"` → `"3.400,50"` (normalized)
- **Type conversion**: String to numeric for calculations
- **Data cleaning**: Removes invalid values
- **Statistics**: Calculates totals, averages, distributions

### Example Output

```json
{
  "monetary_values": [
    {
      "value": "3.400,50",
      "original_value": "3.400,50",
      "numeric_value": 3400.50,
      "currency": "EUR",
      "raw_match": "3.400,50 €",
      "is_valid": true
    }
  ],
  "statistics": {
    "currency_distribution": {
      "EUR": {
        "total": 3400.50,
        "average": 3400.50,
        "count": 1
      }
    },
    "total_monetary_value": 3400.50,
    "valid_dates": 1,
    "average_name_length": 14.5
  }
}
```

## API Usage

### Automatic Detection

```bash
POST /api/v1/extract
Content-Type: application/x-www-form-urlencoded

text=Auftrag #DE-110: Betrag 3.400,50 € | Datum: 14.01.2026 | Mitarbeiter: Günther Müller
```

**Response:**
```json
{
  "detected_locale": "de",
  "locale_language": "German",
  "dates": ["14.01.2026"],
  "monetary_values": [{
    "value": "3.400,50",
    "currency": "EUR",
    "numeric_value": 3400.50
  }],
  "names": ["Günther Müller"]
}
```

### Manual Locale Override

```bash
POST /api/v1/extract
Content-Type: application/x-www-form-urlencoded

text=Order #UK-772: Amount £ 1,250.75
locale=de
```

## Test Data

Use the provided test file: `test_international_data.txt`

```
[UK_UNIT] Order #UK-772: Amount £ 1,250.75 | Date: 12/01/2026 | Staff: Sarah Jenkins
[DE_UNIT] Auftrag #DE-110: Betrag 3.400,50 € | Datum: 14.01.2026 | Mitarbeiter: Günther Müller
[US_UNIT] Refund #US-001: Amount $ 500.00 | Date: 2026-01-15 | Manager: Michael O'Connor
[PT_UNIT] Pedido #PT-123: Valor R$ 2.500,00 | Data: 15/01/2026 | Cliente: João Silva
```

## Benefits of Pandas Integration

1. **Robust Parsing**: Handles edge cases and invalid data gracefully
2. **Type Safety**: Automatic conversion to appropriate types
3. **Statistics**: Built-in aggregation and analysis
4. **Performance**: Optimized C-based operations
5. **Data Quality**: Validation and cleaning built-in

## Production Ready

✅ **Error Handling**: Invalid values are marked but don't break extraction  
✅ **Performance**: Pandas operations are optimized  
✅ **Scalability**: Handles large datasets efficiently  
✅ **Maintainability**: Clean separation of concerns  

---

**This makes the project truly international and production-ready!** 🚀

