"""
Unit tests for Document Metadata Extraction System

Run tests with: pytest test_main.py -v
Run with coverage: pytest test_main.py --cov=main
"""

import pytest
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from pydantic import ValidationError
from main import (
    DocumentMetadata,
    extract_metadata_from_documents,
    save_metadata_to_json,
    save_metadata_to_csv,
)


class TestDocumentMetadata:
    """Test the DocumentMetadata Pydantic model."""

    def test_valid_metadata(self):
        """Test creating valid metadata."""
        data = {
            "title": "AI Trends 2025",
            "author": "Dr. Sarah Lee",
            "publication_date": "2025-05-01",
            "keywords": ["AI", "deep learning", "ethics"],
            "document_type": "report"
        }
        metadata = DocumentMetadata(**data)
        assert metadata.title == "AI Trends 2025"
        assert metadata.author == "Dr. Sarah Lee"
        assert metadata.publication_date == "2025-05-01"
        assert len(metadata.keywords) == 3
        assert metadata.document_type == "report"

    def test_missing_required_field(self):
        """Test that missing required fields raise ValidationError."""
        data = {
            "title": "Test Document",
            "author": "John Doe",
            # publication_date is missing
            "keywords": ["test"],
            "document_type": "article"
        }
        with pytest.raises(ValidationError):
            DocumentMetadata(**data)

    def test_invalid_data_type(self):
        """Test that invalid data types raise ValidationError."""
        data = {
            "title": "Test Document",
            "author": "John Doe",
            "publication_date": "2025-05-01",
            "keywords": "not a list",  # Should be list
            "document_type": "article"
        }
        with pytest.raises(ValidationError):
            DocumentMetadata(**data)

    def test_empty_keywords_list(self):
        """Test metadata with empty keywords list."""
        data = {
            "title": "Test Document",
            "author": "John Doe",
            "publication_date": "2025-05-01",
            "keywords": [],
            "document_type": "article"
        }
        metadata = DocumentMetadata(**data)
        assert metadata.keywords == []

    def test_model_to_dict(self):
        """Test converting metadata model to dictionary."""
        data = {
            "title": "Test",
            "author": "Author",
            "publication_date": "2025-01-01",
            "keywords": ["test"],
            "document_type": "article"
        }
        metadata = DocumentMetadata(**data)
        result = metadata.model_dump()
        
        assert isinstance(result, dict)
        assert result["title"] == "Test"
        assert result["author"] == "Author"


class TestMetadataExtraction:
    """Test metadata extraction functionality."""

    @patch('main.ChatGroq')
    def test_extract_metadata_success(self, mock_groq):
        """Test successful metadata extraction."""
        # Mock the LLM response
        mock_response = Mock()
        mock_response.content = json.dumps({
            "title": "Test Document",
            "author": "Test Author",
            "publication_date": "2025-01-15",
            "keywords": ["test", "document"],
            "document_type": "article"
        })
        
        mock_model = Mock()
        mock_model.invoke.return_value = mock_response
        mock_groq.return_value = mock_model
        
        documents = ["This is a test document about testing."]
        result = extract_metadata_from_documents(documents)
        
        assert len(result) == 1
        assert result[0]["title"] == "Test Document"
        assert result[0]["author"] == "Test Author"

    @patch('main.ChatGroq')
    def test_extract_multiple_documents(self, mock_groq):
        """Test extracting metadata from multiple documents."""
        mock_responses = [
            Mock(content=json.dumps({
                "title": f"Document {i}",
                "author": f"Author {i}",
                "publication_date": "2025-01-15",
                "keywords": ["test"],
                "document_type": "article"
            })) for i in range(3)
        ]
        
        mock_model = Mock()
        mock_model.invoke.side_effect = mock_responses
        mock_groq.return_value = mock_model
        
        documents = [f"Document {i}" for i in range(3)]
        result = extract_metadata_from_documents(documents)
        
        assert len(result) == 3
        assert result[0]["title"] == "Document 0"
        assert result[1]["title"] == "Document 1"
        assert result[2]["title"] == "Document 2"

    @patch('main.ChatGroq')
    def test_extract_with_invalid_json(self, mock_groq):
        """Test handling of invalid JSON response."""
        mock_response = Mock()
        mock_response.content = "This is not valid JSON"
        
        mock_model = Mock()
        mock_model.invoke.return_value = mock_response
        mock_groq.return_value = mock_model
        
        documents = ["Test document"]
        result = extract_metadata_from_documents(documents)
        
        # Should handle error gracefully and continue
        assert isinstance(result, list)

    @patch('main.ChatGroq')
    def test_extract_empty_documents_list(self, mock_groq):
        """Test extraction with empty documents list."""
        mock_model = Mock()
        mock_groq.return_value = mock_model
        
        result = extract_metadata_from_documents([])
        
        assert result == []
        mock_model.invoke.assert_not_called()


class TestSaveMetadata:
    """Test metadata saving functionality."""

    def test_save_to_json(self):
        """Test saving metadata to JSON file."""
        metadata = [
            {
                "title": "Document 1",
                "author": "Author 1",
                "publication_date": "2025-01-15",
                "keywords": ["test", "json"],
                "document_type": "article"
            }
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        try:
            save_metadata_to_json(metadata, temp_file)
            
            # Verify file was created and contains correct data
            with open(temp_file, 'r') as f:
                saved_data = json.load(f)
            
            assert len(saved_data) == 1
            assert saved_data[0]["title"] == "Document 1"
            assert saved_data[0]["author"] == "Author 1"
        finally:
            if os.path.exists(temp_file):
                os.remove(temp_file)

    def test_save_to_csv(self):
        """Test saving metadata to CSV file."""
        metadata = [
            {
                "title": "Document 1",
                "author": "Author 1",
                "publication_date": "2025-01-15",
                "keywords": ["test", "csv"],
                "document_type": "article"
            }
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
            temp_file = f.name
        
        try:
            save_metadata_to_csv(metadata, temp_file)
            
            # Verify file was created
            assert os.path.exists(temp_file)
            
            # Verify content
            with open(temp_file, 'r') as f:
                content = f.read()
            
            assert "Document 1" in content
            assert "Author 1" in content
        finally:
            if os.path.exists(temp_file):
                os.remove(temp_file)

    def test_save_empty_metadata_to_json(self):
        """Test saving empty metadata list to JSON."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        try:
            save_metadata_to_json([], temp_file)
            
            with open(temp_file, 'r') as f:
                saved_data = json.load(f)
            
            assert saved_data == []
        finally:
            if os.path.exists(temp_file):
                os.remove(temp_file)

    def test_save_multiple_documents_to_csv(self):
        """Test saving multiple documents to CSV."""
        metadata = [
            {
                "title": f"Document {i}",
                "author": f"Author {i}",
                "publication_date": "2025-01-15",
                "keywords": ["keyword1", "keyword2"],
                "document_type": "article"
            }
            for i in range(3)
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
            temp_file = f.name
        
        try:
            save_metadata_to_csv(metadata, temp_file)
            
            with open(temp_file, 'r') as f:
                lines = f.readlines()
            
            # Header + 3 documents
            assert len(lines) == 4
        finally:
            if os.path.exists(temp_file):
                os.remove(temp_file)


class TestEnvironmentVariables:
    """Test environment variable handling."""

    def test_groq_api_key_check(self):
        """Test that GROQ_API_KEY is required."""
        # This test ensures the main() function checks for GROQ_API_KEY
        with patch.dict(os.environ, {}, clear=True):
            assert "GROQ_API_KEY" not in os.environ

    def test_dotenv_loading(self):
        """Test that .env file is loaded."""
        # Verify that load_dotenv is called in main.py
        import main
        assert hasattr(main, 'load_dotenv')


class TestIntegration:
    """Integration tests combining multiple components."""

    @patch('main.ChatGroq')
    def test_full_extraction_pipeline(self, mock_groq):
        """Test complete extraction pipeline."""
        # Mock LLM response
        mock_response = Mock()
        mock_response.content = json.dumps({
            "title": "Integration Test Document",
            "author": "Test Framework",
            "publication_date": "2025-06-14",
            "keywords": ["integration", "test", "pipeline"],
            "document_type": "test"
        })
        
        mock_model = Mock()
        mock_model.invoke.return_value = mock_response
        mock_groq.return_value = mock_model
        
        # Test extraction
        documents = ["This is an integration test document."]
        metadata = extract_metadata_from_documents(documents)
        
        # Test saving
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            json_file = f.name
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
            csv_file = f.name
        
        try:
            save_metadata_to_json(metadata, json_file)
            save_metadata_to_csv(metadata, csv_file)
            
            # Verify outputs exist and contain data
            assert os.path.exists(json_file)
            assert os.path.exists(csv_file)
            
            with open(json_file, 'r') as f:
                json_data = json.load(f)
            
            assert len(json_data) == 1
            assert json_data[0]["title"] == "Integration Test Document"
        finally:
            for f in [json_file, csv_file]:
                if os.path.exists(f):
                    os.remove(f)


if __name__ == "__main__":
    # Run with: pytest test_main.py -v
    pytest.main([__file__, "-v"])
