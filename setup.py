"""Setup script for config_genie."""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text() if readme_file.exists() else ""

setup(
    name="config-genie",
    version="0.1.0",
    description="A powerful configuration management library for Python applications",
    long_description_content_type="text/markdown",
    author="Saadullah bin Saleem",
    author_email="saadullahsaleem7@gmail.com",
    url="https://github.com/saadsaleem01/config-genie",
    packages=find_packages(exclude=["tests", "tests.*"]),
    python_requires=">=3.7",
    install_requires=[
        # Core dependencies - no required dependencies for basic functionality
    ],
    extras_require={
        "yaml": ["pyyaml>=5.4.1"],
        "dev": [
            "pytest>=6.0.0",
            "pytest-cov>=2.10.0",
            "black>=21.0.0",
            "flake8>=3.8.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "config-genie=config_genie.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Systems Administration",
    ],
    keywords="configuration config yaml json environment variables validation",
)

