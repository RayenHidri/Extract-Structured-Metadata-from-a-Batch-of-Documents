"""
Document Metadata Extraction System

This script extracts structured metadata from unstructured documents using:
- LangChain for LLM interaction
- Pydantic for data validation
- JsonOutputParser for structured output
"""

import os
import json
from typing import List
from datetime import datetime
from dotenv import load_dotenv

from pydantic import BaseModel, Field, ValidationError
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_groq import ChatGroq

from sample_documents import SAMPLE_DOCUMENTS


# Load environment variables
load_dotenv()


class DocumentMetadata(BaseModel):
    """
    Pydantic model for document metadata validation.
    Ensures all extracted fields meet expected types and formats.
    """
    title: str = Field(..., description="Title of the document")
    author: str = Field(..., description="Author of the document")
    publication_date: str = Field(..., description="Date in YYYY-MM-DD format")
    keywords: List[str] = Field(..., description="List of keywords")
    document_type: str = Field(..., description="Type of the document, e.g., report, article, research paper, white paper")


def extract_metadata_from_documents(documents: List[str], model_name: str = "llama-3.3-70b-versatile") -> List[dict]:
    """
    Extract structured metadata from a batch of unstructured documents.
    
    Args:
        documents: List of unstructured document texts
        model_name: Groq model to use (default: llama-3.3-70b-versatile)
    
    Returns:
        List of dictionaries containing extracted and validated metadata
    """
    
    # Initialize the JSON parser for Pydantic model
    parser = JsonOutputParser(pydantic_object=DocumentMetadata)
    
    # Create the prompt template
    prompt = PromptTemplate(
        template="""
Extract the following metadata from the document text:
title, author, publication_date, keywords, and document_type.

Return the result in JSON strictly matching this schema:
{format_instructions}

Document text:
{document_text}
        """,
        input_variables=["document_text"],
        partial_variables={"format_instructions": parser.get_format_instructions()}
    )
    
    # Initialize the LLM with Groq
    model = ChatGroq(model_name=model_name, temperature=0)
    
    # Process documents
    structured_metadata = []
    for idx, doc in enumerate(documents, start=1):
        try:
            print(f"\n{'='*60}")
            print(f"Processing Document {idx}...")
            print(f"{'='*60}")
            
            # Format and invoke the prompt
            prompt_text = prompt.format(document_text=doc)
            response = model.invoke(prompt_text)
            
            # Parse the response using JsonOutputParser
            metadata = parser.parse(response.content)
            
            # Convert to dictionary if it's a Pydantic model, otherwise use directly
            if isinstance(metadata, dict):
                metadata_dict = metadata
            else:
                metadata_dict = metadata.model_dump()
            
            structured_metadata.append(metadata_dict)
            
            print(f"✓ Successfully extracted metadata:")
            print(json.dumps(metadata_dict, indent=2))
            
        except ValidationError as e:
            print(f"✗ Validation error for Document {idx}:")
            print(f"  {e}")
        except Exception as e:
            print(f"✗ Error processing Document {idx}: {str(e)}")
    
    return structured_metadata


def save_metadata_to_json(metadata: List[dict], output_file: str = "extracted_metadata.json"):
    """
    Save extracted metadata to a JSON file.
    
    Args:
        metadata: List of metadata dictionaries
        output_file: Output filename
    """
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        print(f"\n✓ Metadata saved to '{output_file}'")
    except Exception as e:
        print(f"✗ Error saving metadata: {str(e)}")


def save_metadata_to_csv(metadata: List[dict], output_file: str = "extracted_metadata.csv"):
    """
    Save extracted metadata to a CSV file.
    
    Args:
        metadata: List of metadata dictionaries
        output_file: Output filename
    """
    try:
        import csv
        
        if not metadata:
            print("No metadata to save")
            return
        
        # Get all unique keys
        keys = set()
        for item in metadata:
            keys.update(item.keys())
        keys = sorted(list(keys))
        
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            
            for item in metadata:
                # Convert lists to comma-separated strings for CSV
                row = {}
                for key in keys:
                    value = item.get(key, '')
                    if isinstance(value, list):
                        value = ', '.join(value)
                    row[key] = value
                writer.writerow(row)
        
        print(f"✓ Metadata saved to '{output_file}'")
    except Exception as e:
        print(f"✗ Error saving to CSV: {str(e)}")


def print_summary(metadata: List[dict]):
    """Print a summary of extracted metadata."""
    print(f"\n{'='*60}")
    print(f"EXTRACTION SUMMARY")
    print(f"{'='*60}")
    print(f"Total documents processed: {len(metadata)}")
    print(f"\nExtracted metadata by document:")
    
    for idx, data in enumerate(metadata, start=1):
        print(f"\nDocument {idx}:")
        for key, value in data.items():
            if isinstance(value, list):
                print(f"  • {key}: {', '.join(value)}")
            else:
                print(f"  • {key}: {value}")


def main():
    """Main execution function."""
    print("Starting Document Metadata Extraction System...")
    
    # Check if Groq API key is set
    if not os.getenv("GROQ_API_KEY"):
        print("ERROR: GROQ_API_KEY environment variable is not set.")
        print("Please set your API key in a .env file or as an environment variable.")
        return
    
    # Extract metadata from sample documents
    print(f"\nProcessing {len(SAMPLE_DOCUMENTS)} documents...")
    structured_metadata = extract_metadata_from_documents(SAMPLE_DOCUMENTS)
    
    # Print summary
    print_summary(structured_metadata)
    
    # Save to JSON
    save_metadata_to_json(structured_metadata, "extracted_metadata.json")
    
    # Save to CSV
    save_metadata_to_csv(structured_metadata, "extracted_metadata.csv")
    
    print(f"\n{'='*60}")
    print("✓ Processing complete!")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
