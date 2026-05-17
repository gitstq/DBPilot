#!/usr/bin/env python3
"""
DBPilot - Lightweight Terminal Database Intelligent Management Engine
轻量级终端数据库智能管理引擎

Setup script for pip installation.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read version
version = "1.0.0"

# Read README
readme_path = Path(__file__).parent / "README.md"
long_description = ""
if readme_path.exists():
    long_description = readme_path.read_text(encoding='utf-8')

setup(
    name="dbpilot",
    version=version,
    author="DBPilot Team",
    author_email="dbpilot@example.com",
    description="🗄️ Lightweight Terminal Database Intelligent Management Engine | 轻量级终端数据库智能管理引擎",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/DBPilot",
    license="MIT",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Database",
        "Topic :: Software Development",
        "Topic :: Terminals",
        "Topic :: Utilities",
    ],
    python_requires=">=3.8",
    install_requires=[],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "isort>=5.0.0",
            "mypy>=1.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "dbpilot=dbpilot.cli:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords="database sqlite cli terminal tui sql query export analysis",
)
