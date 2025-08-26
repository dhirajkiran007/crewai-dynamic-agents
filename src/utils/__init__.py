"""
Utility Functions Package

Common utilities used across the CrewAI dynamic agent creation system.
"""

from .file_utils import (
    ensure_directory_exists,
    save_json_file,
    load_json_file,
    get_safe_filename,
    is_supported_document
)

from .logger import (
    setup_logger,
    log_function_call
)

from .string_utils import (
    sanitize_python_identifier,
    truncate_string,
    format_code_block,
    camel_to_snake,
    snake_to_camel,
    clean_multiline_string
)

from .validation_utils import (
    validate_agent_spec,
    validate_task_spec,
    validate_file_path,
    validate_json_structure
)

__all__ = [
    # File utilities
    'ensure_directory_exists',
    'save_json_file', 
    'load_json_file',
    'get_safe_filename',
    'is_supported_document',
    
    # Logging utilities
    'setup_logger',
    'log_function_call',
    
    # String utilities
    'sanitize_python_identifier',
    'truncate_string',
    'format_code_block',
    'camel_to_snake',
    'snake_to_camel',
    'clean_multiline_string',
    
    # Validation utilities
    'validate_agent_spec',
    'validate_task_spec',
    'validate_file_path',
    'validate_json_structure',
]
