"""
String Processing Utilities

Common string manipulation functions used across the system,
particularly for code generation and text processing.
"""

import re
from typing import List, Dict, Any


def sanitize_python_identifier(name: str) -> str:
    """
    Convert a string to a valid Python identifier.
    
    Args:
        name: Input string
        
    Returns:
        str: Valid Python identifier
    """
    # Replace spaces and invalid chars with underscores
    identifier = re.sub(r'[^a-zA-Z0-9_]', '_', name)
    
    # Ensure it doesn't start with a number
    if identifier and identifier[0].isdigit():
        identifier = f"_{identifier}"
    
    # Handle empty string
    if not identifier:
        identifier = "unnamed"
        
    return identifier


def truncate_string(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate a string to a maximum length with optional suffix.
    
    Args:
        text: Input text
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        str: Truncated string
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def extract_quoted_strings(text: str) -> List[str]:
    """
    Extract all quoted strings from text.
    
    Args:
        text: Input text
        
    Returns:
        List[str]: List of quoted strings (without quotes)
    """
    # Match both single and double quoted strings
    pattern = r'["\']([^"\']*)["\']'
    matches = re.findall(pattern, text)
    return matches


def format_code_block(code: str, indent_level: int = 0) -> str:
    """
    Format a code block with consistent indentation.
    
    Args:
        code: Code string
        indent_level: Indentation level (spaces = level * 4)
        
    Returns:
        str: Formatted code
    """
    lines = code.splitlines()
    indent = "    " * indent_level
    return "\n".join(f"{indent}{line}" if line.strip() else line for line in lines)


def camel_to_snake(name: str) -> str:
    """Convert CamelCase to snake_case."""
    s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()


def snake_to_camel(name: str) -> str:
    """Convert snake_case to CamelCase."""
    components = name.split('_')
    return ''.join(word.capitalize() for word in components)


def clean_multiline_string(text: str) -> str:
    """
    Clean multiline string by removing extra whitespace and empty lines.
    
    Args:
        text: Multiline string
        
    Returns:
        str: Cleaned string
    """
    lines = [line.strip() for line in text.splitlines()]
    # Remove empty lines at start and end
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    return "\n".join(lines)
