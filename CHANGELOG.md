# Changelog

## [1.0.0] - 2026-01-XX

### Added

- **International Support**: Multi-language extraction (PT, EN, DE, FR, ES) with automatic locale detection
- **Unicode Name Recognition**: Support for accented names (João, Günther, François, Inês)
- **Multi-locale Monetary Formats**: European (1.500,50 €), US ($ 1,500.50), Swiss (1'500.00 CHF)
- **German Date Format**: Support for dd.mm.yyyy format
- **Security Improvements**: Environment variables for database credentials
- **Professional Documentation**: Comprehensive README with international features

### Changed

- **Security**: Removed hardcoded passwords from docker-compose files
- **Code Quality**: All comments and documentation translated to English
- **Architecture**: Improved locale-aware data extraction

### Removed

- Portuguese documentation files (COMO_TESTAR.md, GUIA_RAPIDO.md, ARQUITETURA_DADOS.md)
- Temporary test files and notes

### Security

- Database passwords now use environment variables
- Added `.env.example` template
- Improved `.gitignore` to exclude sensitive files
