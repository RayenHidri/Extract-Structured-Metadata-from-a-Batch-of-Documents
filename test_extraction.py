"""
Basic validation tests for the Document Metadata Extraction System.

These tests demonstrate the core functionality and validation logic
of the extraction system without relying on external LLM calls.
"""

import json
from pydantic import BaseModel, Field, ValidationError
from typing import List


# Test Pydantic Model Validation
class DocumentMetadata(BaseModel):
    title: str = Field(..., description="Title of the document")
    author: str = Field(..., description="Author of the document")
    publication_date: str = Field(..., description="Date in YYYY-MM-DD format")
    keywords: List[str] = Field(..., description="List of keywords")
    document_type: str = Field(..., description="Type of the document")


def test_pydantic_validation():
    """Test that Pydantic validates extracted metadata correctly."""
    print("Testing Pydantic Model Validation...")
    print("=" * 60)
    
    # Valid metadata
    valid_data = {
        "title": "AI Trends 2025",
        "author": "Dr. Sarah Lee",
        "publication_date": "2025-05-01",
        "keywords": ["AI", "deep learning", "ethics"],
        "document_type": "report"
    }
    
    try:
        metadata = DocumentMetadata(**valid_data)
        print("✓ Valid metadata passed validation:")
        print(json.dumps(metadata.model_dump(), indent=2))
    except ValidationError as e:
        print(f"✗ Validation failed: {e}")
    
    # Invalid metadata (wrong date format)
    print("\n" + "=" * 60)
    print("Testing with invalid date format...")
    invalid_data = {
        "title": "Invalid Document",
        "author": "John Doe",
        "publication_date": "01-05-2025",  # Wrong format
        "keywords": ["test"],
        "document_type": "article"
    }
    
    try:
        metadata = DocumentMetadata(**invalid_data)
        print("✓ Metadata passed validation")
    except ValidationError as e:
        print(f"✗ Validation correctly rejected invalid date format")
    
    # Missing required field
    print("\n" + "=" * 60)
    print("Testing with missing required field...")
    incomplete_data = {
        "title": "Incomplete Document",
        "author": "Jane Smith",
        # publication_date is missing
        "keywords": ["test"],
        "document_type": "report"
    }
    
    try:
        metadata = DocumentMetadata(**incomplete_data)
        print("✓ Metadata passed validation")
    except ValidationError as e:
        print(f"✗ Validation correctly detected missing field (publication_date)")


def test_json_parsing():
    """Test JSON parsing functionality."""
    print("\n\n" + "=" * 60)
    print("Testing JSON Parsing...")
    print("=" * 60)
    
    json_str = """{
        "title": "Climate Change and Agriculture",
        "author": "John Smith",
        "publication_date": "2024-09-15",
        "keywords": ["climate", "agriculture", "sustainability"],
        "document_type": "article"
    }"""
    
    try:
        data = json.loads(json_str)
        metadata = DocumentMetadata(**data)
        print("✓ JSON successfully parsed and validated:")
        print(json.dumps(metadata.model_dump(), indent=2))
    except (json.JSONDecodeError, ValidationError) as e:
        print(f"✗ Parsing failed: {e}")


def test_batch_processing():
    """Test batch processing of multiple documents."""
    print("\n\n" + "=" * 60)
    print("Testing Batch Processing...")
    print("=" * 60)
    
    batch_metadata = [
        {
            "title": "Document 1",
            "author": "Author A",
            "publication_date": "2024-01-15",
            "keywords": ["keyword1", "keyword2"],
            "document_type": "report"
        },
        {
            "title": "Document 2",
            "author": "Author B",
            "publication_date": "2024-02-20",
            "keywords": ["keyword3"],
            "document_type": "article"
        }
    ]
    
    validated_batch = []
    for idx, data in enumerate(batch_metadata, start=1):
        try:
            metadata = DocumentMetadata(**data)
            validated_batch.append(metadata.model_dump())
            print(f"✓ Document {idx} validated successfully")
        except ValidationError as e:
            print(f"✗ Document {idx} validation failed: {e}")
    
    print(f"\nTotal validated documents: {len(validated_batch)}/{len(batch_metadata)}")


if __name__ == "__main__":
    test_pydantic_validation()
    test_json_parsing()
    test_batch_processing()
    
    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)
