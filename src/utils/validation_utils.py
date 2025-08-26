"""
Validation Utilities

Common validation functions for data integrity and format checking.
"""

import re
from typing import Dict, Any, List, Optional
from pathlib import Path


def validate_agent_spec(agent_spec: Dict[str, Any]) -> tuple[bool, List[str]]:
    """
    Validate agent specification dictionary.
    
    Args:
        agent_spec: Agent specification dictionary
        
    Returns:
        tuple: (is_valid, list_of_errors)
    """
    errors = []
    required_fields = ['role', 'goal', 'backstory']
    
    for field in required_fields:
        if field not in agent_spec:
            errors.append(f"Missing required field: {field}")
        elif not isinstance(agent_spec[field], str) or not agent_spec[field].strip():
            errors.append(f"Field '{field}' must be a non-empty string")
    
    # Validate tools if present
    if 'tools' in agent_spec:
        if not isinstance(agent_spec['tools'], list):
            errors.append("Field 'tools' must be a list")
    
    return len(errors) == 0, errors


def validate_task_spec(task_spec: Dict[str, Any]) -> tuple[bool, List[str]]:
    """
    Validate task specification dictionary.
    
    Args:
        task_spec: Task specification dictionary
        
    Returns:
        tuple: (is_valid, list_of_errors)
    """
    errors = []
    required_fields = ['description', 'expected_output']
    
    for field in required_fields:
        if field not in task_spec:
            errors.append(f"Missing required field: {field}")
        elif not isinstance(task_spec[field], str) or not task_spec[field].strip():
            errors.append(f"Field '{field}' must be a non-empty string")
    
    return len(errors) == 0, errors


def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_url(url: str) -> bool:
    """Validate URL format."""
    pattern = r'^https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:\w*))?)?$'
    return re.match(pattern, url) is not None


def validate_file_path(file_path: str) -> tuple[bool, Optional[str]]:
    """
    Validate file path exists and is accessible.
    
    Args:
        file_path: Path to validate
        
    Returns:
        tuple: (is_valid, error_message)
    """
    try:
        path = Path(file_path)
        if not path.exists():
            return False, f"File does not exist: {file_path}"
        if not path.is_file():
            return False, f"Path is not a file: {file_path}"
        if not os.access(path, os.R_OK):
            return False, f"File is not readable: {file_path}"
        return True, None
    except Exception as e:
        return False, f"Invalid path: {str(e)}"


def validate_json_structure(data: Dict[str, Any], required_keys: List[str]) -> tuple[bool, List[str]]:
    """
    Validate JSON structure has required keys.
    
    Args:
        data: JSON data as dictionary
        required_keys: List of required keys
        
    Returns:
        tuple: (is_valid, list_of_missing_keys)
    """
    missing_keys = [key for key in required_keys if key not in data]
    return len(missing_keys) == 0, missing_keys
