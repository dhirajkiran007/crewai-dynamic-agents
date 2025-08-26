"""
File and Path Utility Functions

Common file operations, path handling, and directory management utilities
used across the CrewAI dynamic agent creation system.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional


def ensure_directory_exists(directory_path: Path) -> Path:
    """
    Ensure a directory exists, create if it doesn't.
    
    Args:
        directory_path: Path to the directory
        
    Returns:
        Path: The directory path
    """
    directory_path.mkdir(parents=True, exist_ok=True)
    return directory_path


def save_json_file(data: Dict[str, Any], file_path: Path) -> bool:
    """
    Save data to a JSON file with error handling.
    
    Args:
        data: Dictionary to save as JSON
        file_path: Path where to save the file
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        ensure_directory_exists(file_path.parent)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving JSON to {file_path}: {e}")
        return False


def load_json_file(file_path: Path) -> Optional[Dict[str, Any]]:
    """
    Load data from a JSON file with error handling.
    
    Args:
        file_path: Path to the JSON file
        
    Returns:
        Dict or None: Loaded data or None if error
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading JSON from {file_path}: {e}")
        return None


def get_file_extension(file_path: str) -> str:
    """Get file extension from file path."""
    return Path(file_path).suffix.lower()


def is_supported_document(file_path: str) -> bool:
    """Check if file type is supported for document processing."""
    supported_extensions = {'.pdf', '.txt', '.md', '.docx'}
    return get_file_extension(file_path) in supported_extensions


def get_safe_filename(filename: str) -> str:
    """
    Convert a string to a safe filename by removing/replacing invalid characters.
    
    Args:
        filename: Original filename
        
    Returns:
        str: Safe filename
    """
    import re
    # Remove invalid characters
    safe = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove multiple underscores
    safe = re.sub(r'_+', '_', safe)
    # Remove leading/trailing underscores and spaces
    return safe.strip('_ ')
