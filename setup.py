#!/usr/bin/env python3
"""
Setup script for CrewAI Dynamic Agent Creation System

This setup.py enables:
1. Package installation: pip install -e .
2. Command line entry point: crewai-dynamic-agents
3. Dependency management
4. Distribution to PyPI (future)
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the contents of README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

# Read requirements
def read_requirements(filename):
    """Read requirements from file, filtering out comments and empty lines."""
    requirements = []
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    requirements.append(line)
    except FileNotFoundError:
        print(f"Warning: {filename} not found, using minimal requirements")
        requirements = [
            "crewai>=0.28.8",
            "langchain>=0.1.0",
            "openai>=1.10.0",
            "pydantic>=2.0.0"
        ]
    return requirements

setup(
    # Package metadata
    name="crewai-dynamic-agents",
    version="0.1.0",
    author="Dhiraj Patnaik",  
    description="Dynamic agent creation system with CrewAI and RAG capabilities",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/dhirajkiran007/crewai-dynamic-agents",  
    
    # Package discovery
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    
    # Include additional files
    include_package_data=True,
    package_data={
        "": ["*.txt", "*.md", "*.yaml", "*.yml", "*.json"],
    },
    
    # Dependencies
    install_requires=read_requirements("requirements.txt"),
    
    # Optional dependencies for development
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
        ],
        "docs": [
            "sphinx>=4.0.0",
            "sphinx-rtd-theme>=1.0.0",
        ]
    },
    
    # Python version requirement
    python_requires=">=3.8",
    
    # PyPI classifiers
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Text Processing :: Linguistic",
    ],
    
    # Keywords for PyPI search
    keywords="crewai, ai agents, rag, langchain, openai, dynamic agents, artificial intelligence",
    
    # Command line entry points
    entry_points={
        "console_scripts": [
            "crewai-dynamic-agents=main:main",
        ],
    },
    
    # Project URLs
    project_urls={
        "Bug Reports": "https://github.com/dhirajkiran007/crewai-dynamic-agents/issues",
        "Source": "https://github.com/dhirajkiran007/crewai-dynamic-agents",
        "Documentation": "https://github.com/dhirajkiran007/crewai-dynamic-agents#readme",
    },
    
    # Zip safe
    zip_safe=False,
)
