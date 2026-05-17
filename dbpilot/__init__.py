"""
DBPilot - Lightweight Terminal Database Intelligent Management Engine
轻量级终端数据库智能管理引擎

A zero-dependency, cross-platform CLI tool for database management with
intelligent query suggestions, data visualization, and multi-format export.
"""

__version__ = "1.0.0"
__author__ = "DBPilot Team"
__license__ = "MIT"

from .cli import main, app

__all__ = ["main", "app", "__version__"]
