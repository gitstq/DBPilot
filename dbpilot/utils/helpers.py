"""
Utility Functions
工具函数
"""

import os
import re
from typing import List, Dict, Any, Optional
from datetime import datetime


def format_size(size_bytes: int) -> str:
    """Format file size in human-readable format"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} PB"


def format_duration(seconds: float) -> str:
    """Format duration in human-readable format"""
    if seconds < 1:
        return f"{seconds * 1000:.2f}ms"
    elif seconds < 60:
        return f"{seconds:.2f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"


def format_number(num: int) -> str:
    """Format number with thousands separator"""
    return f"{num:,}"


def truncate_string(s: str, max_length: int = 50, suffix: str = "...") -> str:
    """Truncate string to max length"""
    if len(s) <= max_length:
        return s
    return s[:max_length - len(suffix)] + suffix


def sanitize_identifier(name: str) -> str:
    """Sanitize SQL identifier to prevent injection"""
    # Remove any characters that aren't alphanumeric or underscore
    return re.sub(r'[^\w]', '_', name)


def is_valid_table_name(name: str) -> bool:
    """Check if table name is valid"""
    if not name:
        return False
    if not name[0].isalpha() and name[0] != '_':
        return False
    return all(c.isalnum() or c == '_' for c in name)


def parse_connection_string(conn_str: str) -> Dict[str, Any]:
    """Parse database connection string"""
    # SQLite: just a file path
    if not conn_str.startswith(('postgresql://', 'mysql://')):
        return {
            'type': 'sqlite',
            'path': conn_str
        }
    
    # PostgreSQL/MySQL connection string
    # Format: postgresql://user:password@host:port/database
    pattern = r'(\w+)://(\w+):([^@]+)@([^:]+):(\d+)/(\w+)'
    match = re.match(pattern, conn_str)
    
    if match:
        return {
            'type': match.group(1),
            'user': match.group(2),
            'password': match.group(3),
            'host': match.group(4),
            'port': int(match.group(5)),
            'database': match.group(6)
        }
    
    return {'type': 'unknown', 'connection_string': conn_str}


def get_file_info(file_path: str) -> Dict[str, Any]:
    """Get file information"""
    if not os.path.exists(file_path):
        return {'exists': False}
    
    stat = os.stat(file_path)
    return {
        'exists': True,
        'size': stat.st_size,
        'size_formatted': format_size(stat.st_size),
        'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
        'is_file': os.path.isfile(file_path),
        'is_dir': os.path.isdir(file_path)
    }


def highlight_sql(sql: str) -> str:
    """Highlight SQL keywords for terminal output"""
    keywords = [
        'SELECT', 'FROM', 'WHERE', 'AND', 'OR', 'NOT', 'IN', 'LIKE',
        'JOIN', 'LEFT', 'RIGHT', 'INNER', 'OUTER', 'ON', 'AS',
        'INSERT', 'INTO', 'VALUES', 'UPDATE', 'SET', 'DELETE',
        'CREATE', 'TABLE', 'DROP', 'ALTER', 'INDEX', 'VIEW',
        'ORDER', 'BY', 'GROUP', 'HAVING', 'LIMIT', 'OFFSET',
        'ASC', 'DESC', 'DISTINCT', 'COUNT', 'SUM', 'AVG', 'MIN', 'MAX',
        'NULL', 'IS', 'PRIMARY', 'KEY', 'FOREIGN', 'REFERENCES',
        'UNIQUE', 'DEFAULT', 'CHECK', 'CONSTRAINT'
    ]
    
    result = sql
    for kw in keywords:
        # Case-insensitive replacement
        pattern = r'\b(' + kw + r')\b'
        result = re.sub(pattern, f'\033[94m\\1\033[0m', result, flags=re.IGNORECASE)
    
    return result


def generate_insert_statement(table_name: str, columns: List[str], row: tuple) -> str:
    """Generate INSERT statement for a row"""
    values = []
    for val in row:
        if val is None:
            values.append('NULL')
        elif isinstance(val, (int, float)):
            values.append(str(val))
        elif isinstance(val, bool):
            values.append('1' if val else '0')
        else:
            val_str = str(val).replace("'", "''")
            values.append(f"'{val_str}'")
    
    cols = ', '.join(columns)
    vals = ', '.join(values)
    return f"INSERT INTO {table_name} ({cols}) VALUES ({vals});"


def estimate_row_size(columns: List[Dict]) -> int:
    """Estimate average row size in bytes"""
    size = 0
    for col in columns:
        col_type = col.get('type', '').lower()
        if 'int' in col_type:
            size += 4
        elif 'float' in col_type or 'double' in col_type or 'real' in col_type:
            size += 8
        elif 'text' in col_type or 'char' in col_type or 'varchar' in col_type:
            size += 50  # Average text length
        elif 'blob' in col_type:
            size += 100
        elif 'date' in col_type:
            size += 8
        elif 'datetime' in col_type or 'timestamp' in col_type:
            size += 8
        else:
            size += 10  # Default
    return size
