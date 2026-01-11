"""
extractor.py

Extracts structured data from PDF medical reports using spaCy + regex.
"""

import re
from pdfminer.high_level import extract_text
from typing import Dict
import spacy

# -------------------------------
# Regex patterns for fields
# -------------------------------
FIELD_PATTERNS = {
    'Patient ID': r'Patient ID[:\-]?(.*?)\n',
    'Patient Name': r'Patient Name[:\-]?(.*?)\n',
    'Age': r'Age[:\-]?(.*?)\n',
    'Sex': r'Sex[:\-]?(.*?)\n',
    'Referring Doctor': r'Referring Doctor[:\-]?(.*?)\n',
    'Report Date': r'Report Date[:\-]?(.*?)\n',
    'Exam Date': r'Exam Date[:\-]?(.*?)\n',
    'EXAMINATION': r'EXAMINATION[:\-]?(.*?)(?=\n[A-Z]+:)',
    'HISTORY': r'HISTORY[:\-]?(.*?)(?=\n[A-Z]+:)',
    'TECHNIQUE': r'TECHNIQUE[:\-]?(.*?)(?=\n[A-Z]+:)',
    'FINDINGS': r'FINDINGS[:\-]?(.*?)(?=\n[A-Z]+:)',
    'IMPRESSION': r'IMPRESSION[:\-]?(.*?)(?=\n[A-Z]+:|$)'
}

# -------------------------------
# PDF text extraction
# -------------------------------
def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from a PDF."""
    return extract_text(file_path)

# -------------------------------
# Regex extraction
# -------------------------------
def regex_extract_all(text: str) -> Dict[str, str]:
    """Extract fields using regex."""
    data = {}
    for field, pattern in FIELD_PATTERNS.items():
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        data[field] = match.group(1).strip() if match else ""
    return data

# -------------------------------
# NLP-enhanced extraction
# -------------------------------
def nlp_extract(text: str, nlp) -> Dict[str, str]:
    """Extract fields using spaCy NLP + regex."""
    doc = nlp(text)
    data = regex_extract_all(text)

    # Use NLP entities to fill missing fields
    persons = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
    dates = [ent.text for ent in doc.ents if ent.label_ in ("DATE", "TIME")]

    if not data.get('Patient Name') and persons:
        data['Patient Name'] = persons[0]

    if not data.get('Report Date') and dates:
        data['Report Date'] = dates[0]

    if not data.get('Age'):
        m = re.search(r"(\b\d{1,3})\s*(?:y|yr|yrs|years)\b", text, re.IGNORECASE)
        if m:
            data['Age'] = m.group(1) + 'Y'

    if not data.get('Sex'):
        m = re.search(r"\b(Male|Female|M|F)\b", text, re.IGNORECASE)
        if m:
            val = m.group(1)
            data['Sex'] = 'Male' if val.lower().startswith('m') else 'Female'

    # Clean up all values
    for key, val in data.items():
        data[key] = val.strip() if isinstance(val, str) else val

    return data

# -------------------------------
# Main extraction function
# -------------------------------
def extract_fields_from_file(file_path: str, nlp) -> Dict[str, str]:
    """
    Extract all fields from a PDF file.

    Args:
        file_path (str): PDF path
        nlp (spacy.lang.en.English): Loaded spaCy model

    Returns:
        dict: Extracted fields
    """
    text = extract_text_from_pdf(file_path)
    return nlp_extract(text, nlp)
