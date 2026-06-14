# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2025-06-14

### Added
- Initial project setup with document metadata extraction system
- Support for extracting title, author, publication date, keywords, and document type
- Pydantic validation for extracted metadata
- JSON and CSV export formats
- Comprehensive unit test suite (16 tests)
- Basic validation tests for core functionality
- Support for Groq LLM backend (Mixtral 8x7B model)
- Full test coverage with pytest and pytest-mock

### Features
- Batch processing of multiple documents
- Error handling and graceful failure recovery
- Progress reporting during extraction
- Schema validation with detailed error messages
- Environment variable configuration support
- Type hints throughout codebase

### Documentation
- Complete README with getting started guide
- Inline code documentation and docstrings
- Contributing guidelines
- Example usage with sample documents
