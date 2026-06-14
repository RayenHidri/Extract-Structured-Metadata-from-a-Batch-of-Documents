# Contributing to Document Metadata Extraction System

Contributions are welcome! Here are some ways you can help:

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone <your-fork-url>`
3. Create a virtual environment: `python -m venv venv`
4. Activate it: `source venv/bin/activate` (or `venv\Scripts\activate` on Windows)
5. Install dependencies: `pip install -r requirements.txt`

## Development

### Running Tests
```bash
pytest test_main.py -v              # Run all tests
pytest test_main.py --cov=main      # With coverage
pytest test_extraction.py           # Run basic validation tests
```

### Code Style
- Follow PEP 8 conventions
- Add docstrings to new functions
- Keep comments clear and minimal

### Adding Features

If you want to add new metadata fields:

1. Update the `DocumentMetadata` class in `main.py`
2. Update the prompt template in `extract_metadata_from_documents()`
3. Add corresponding unit tests in `test_main.py`
4. Update `README.md` with the new field

## Reporting Issues

Include:
- Python version
- Steps to reproduce
- Error messages/logs
- Sample documents if relevant

## Pull Requests

- Make focused changes (one feature per PR)
- Add tests for new functionality
- Update documentation
- Reference any related issues

Thank you for contributing!
