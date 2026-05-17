"""
Database Engine Abstraction Layer
数据库引擎抽象层

Provides a unified interface for different database backends.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import json


class DatabaseType(Enum):
    """Supported database types"""
    SQLITE = "sqlite"
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"


@dataclass
class ColumnInfo:
    """Column information structure"""
    name: str
    type: str
    nullable: bool
    default: Any
    primary_key: bool
    foreign_key: Optional[Tuple[str, str]] = None  # (table, column)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "type": self.type,
            "nullable": self.nullable,
            "default": str(self.default) if self.default else None,
            "primary_key": self.primary_key,
            "foreign_key": f"{self.foreign_key[0]}.{self.foreign_key[1]}" if self.foreign_key else None
        }


@dataclass
class TableInfo:
    """Table information structure"""
    name: str
    columns: List[ColumnInfo]
    row_count: int
    indexes: List[Dict[str, Any]]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "columns": [c.to_dict() for c in self.columns],
            "row_count": self.row_count,
            "indexes": self.indexes
        }


@dataclass
class QueryResult:
    """Query execution result"""
    columns: List[str]
    rows: List[Tuple]
    affected_rows: int
    execution_time: float
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "columns": self.columns,
            "rows": [list(r) for r in self.rows],
            "affected_rows": self.affected_rows,
            "execution_time": self.execution_time,
            "error": self.error
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Convert result to JSON string"""
        data = []
        for row in self.rows:
            record = {}
            for i, col in enumerate(self.columns):
                val = row[i]
                # Handle non-serializable types
                if hasattr(val, 'isoformat'):
                    val = val.isoformat()
                record[col] = val
            data.append(record)
        return json.dumps(data, indent=indent, ensure_ascii=False, default=str)


class DatabaseEngine(ABC):
    """Abstract base class for database engines"""
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self.connection = None
        self.db_type: DatabaseType = None
    
    @abstractmethod
    def connect(self) -> bool:
        """Establish database connection"""
        pass
    
    @abstractmethod
    def disconnect(self) -> None:
        """Close database connection"""
        pass
    
    @abstractmethod
    def execute(self, query: str, params: tuple = None) -> QueryResult:
        """Execute SQL query"""
        pass
    
    @abstractmethod
    def get_tables(self) -> List[str]:
        """Get list of all tables"""
        pass
    
    @abstractmethod
    def get_table_info(self, table_name: str) -> TableInfo:
        """Get detailed table information"""
        pass
    
    @abstractmethod
    def get_schema(self) -> Dict[str, TableInfo]:
        """Get complete database schema"""
        pass
    
    def execute_script(self, script: str) -> List[QueryResult]:
        """Execute multiple SQL statements"""
        results = []
        for statement in script.split(';'):
            statement = statement.strip()
            if statement:
                results.append(self.execute(statement))
        return results
    
    def __enter__(self):
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
        return False
