# Document Metadata Extraction System

A Python application that extracts structured metadata from unstructured documents using LLMs (Large Language Models) and validates the output with Pydantic.

## What This Does

Takes raw documents (text, PDFs, articles, reports) and automatically extracts structured information like:
- Document title
- Author name  
- Publication date
- Relevant keywords
- Document type (article, report, research paper, etc.)

The extracted data is validated and exported as JSON or CSV files for downstream use in analytics, search indexing, or machine learning pipelines.

## Getting Started

### Prerequisites
- Python 3.8+
- A Groq API key (free at https://console.groq.com)

### Installation

1. Clone the repository and navigate to the project directory
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root:
```bash
cp .env.example .env
```

4. Add your Groq API key to `.env`:
```
GROQ_API_KEY=your_key_here
```

### Running the Application

Extract metadata from sample documents:
```bash
python main.py
```

This will:
- Process 5 sample documents
- Extract and validate metadata for each
- Save results to `extracted_metadata.json` and `extracted_metadata.csv`

### Running Tests

Execute the test suite:
```bash
pytest test_main.py -v
```

For coverage report:
```bash
pytest test_main.py --cov=main
```

## How It Works

1. **Document Input**: Start with unstructured text or documents
2. **LLM Extraction**: Use Groq's Mixtral model to intelligently extract metadata fields
3. **Validation**: Pydantic ensures all extracted data matches the expected schema
4. **Output**: Get clean JSON/CSV files ready for use

## Project Files

- `main.py` - Core extraction and export logic
- `sample_documents.py` - Example documents for testing
- `test_main.py` - Comprehensive unit test suite (16 tests)
- `test_extraction.py` - Basic validation tests
- `requirements.txt` - Python dependencies
- `.env.example` - Template for environment variables

## Technology Stack

- **LangChain** - LLM integration and prompt management
- **Groq** - Fast LLM inference (Llama 3.3 70B model)
- **Pydantic** - Data validation and schema definition
- **Pytest** - Unit testing framework

## Why Groq?

- **Fast**: 70x faster inference than traditional LLMs
- **Free**: No cost for API usage
- **Reliable**: Excellent for structured data extraction tasks
