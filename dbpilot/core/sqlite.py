"""
SQLite Database Adapter
SQLite数据库适配器

Zero-dependency SQLite implementation using Python's built-in sqlite3 module.
"""

import sqlite3
import time
from typing import List, Dict, Any, Optional, Tuple
from .engine import (
    DatabaseEngine, DatabaseType, ColumnInfo, TableInfo, QueryResult
)


class SQLiteEngine(DatabaseEngine):
    """SQLite database engine implementation"""
    
    def __init__(self, db_path: str):
        super().__init__(db_path)
        self.db_type = DatabaseType.SQLITE
        self.db_path = db_path
    
    def connect(self) -> bool:
        """Establish SQLite connection"""
        try:
            self.connection = sqlite3.connect(
                self.db_path,
                detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES
            )
            self.connection.row_factory = sqlite3.Row
            # Enable foreign keys
            self.connection.execute("PRAGMA foreign_keys = ON")
            return True
        except sqlite3.Error as e:
            raise ConnectionError(f"Failed to connect to SQLite database: {e}")
    
    def disconnect(self) -> None:
        """Close SQLite connection"""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def execute(self, query: str, params: tuple = None) -> QueryResult:
        """Execute SQL query"""
        start_time = time.time()
        columns = []
        rows = []
        affected_rows = 0
        error = None
        
        try:
            cursor = self.connection.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # Check if it's a SELECT query
            if cursor.description:
                columns = [desc[0] for desc in cursor.description]
                rows = cursor.fetchall()
                rows = [tuple(row) for row in rows]
            
            affected_rows = cursor.rowcount
            self.connection.commit()
            
        except sqlite3.Error as e:
            error = str(e)
            self.connection.rollback()
        
        execution_time = time.time() - start_time
        
        return QueryResult(
            columns=columns,
            rows=rows,
            affected_rows=affected_rows,
            execution_time=execution_time,
            error=error
        )
    
    def get_tables(self) -> List[str]:
        """Get list of all tables"""
        result = self.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
        return [row[0] for row in result.rows]
    
    def get_views(self) -> List[str]:
        """Get list of all views"""
        result = self.execute(
            "SELECT name FROM sqlite_master WHERE type='view' ORDER BY name"
        )
        return [row[0] for row in result.rows]
    
    def get_indexes(self, table_name: str) -> List[Dict[str, Any]]:
        """Get indexes for a table"""
        result = self.execute(f"PRAGMA index_list({table_name})")
        indexes = []
        
        for row in result.rows:
            idx_name = row[1]
            idx_unique = bool(row[2])
            
            # Get index columns
            idx_info = self.execute(f"PRAGMA index_info({idx_name})")
            columns = [col[2] for col in idx_info.rows]
            
            indexes.append({
                "name": idx_name,
                "unique": idx_unique,
                "columns": columns
            })
        
        return indexes
    
    def get_table_info(self, table_name: str) -> TableInfo:
        """Get detailed table information"""
        # Get column info
        pragma_result = self.execute(f"PRAGMA table_info({table_name})")
        columns = []
        primary_keys = []
        
        for row in pragma_result.rows:
            col = ColumnInfo(
                name=row[1],
                type=row[2],
                nullable=not row[3],  # notnull is inverted
                default=row[4],
                primary_key=bool(row[5])
            )
            columns.append(col)
            if col.primary_key:
                primary_keys.append(col.name)
        
        # Get foreign keys
        fk_result = self.execute(f"PRAGMA foreign_key_list({table_name})")
        for row in fk_result.rows:
            col_name = row[3]  # from column
            ref_table = row[2]  # references table
            ref_col = row[4]  # references column
            
            for col in columns:
                if col.name == col_name:
                    col.foreign_key = (ref_table, ref_col)
        
        # Get row count
        count_result = self.execute(f"SELECT COUNT(*) FROM {table_name}")
        row_count = count_result.rows[0][0] if count_result.rows else 0
        
        # Get indexes
        indexes = self.get_indexes(table_name)
        
        return TableInfo(
            name=table_name,
            columns=columns,
            row_count=row_count,
            indexes=indexes
        )
    
    def get_schema(self) -> Dict[str, TableInfo]:
        """Get complete database schema"""
        tables = self.get_tables()
        return {table: self.get_table_info(table) for table in tables}
    
    def get_create_statement(self, table_name: str) -> str:
        """Get CREATE TABLE statement"""
        result = self.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,)
        )
        return result.rows[0][0] if result.rows else ""
    
    def analyze_table(self, table_name: str) -> Dict[str, Any]:
        """Analyze table data quality"""
        table_info = self.get_table_info(table_name)
        analysis = {
            "table_name": table_name,
            "row_count": table_info.row_count,
            "column_count": len(table_info.columns),
            "columns": {}
        }
        
        for col in table_info.columns:
            col_analysis = {
                "name": col.name,
                "type": col.type,
                "nullable": col.nullable,
                "primary_key": col.primary_key,
                "foreign_key": col.foreign_key
            }
            
            # Get null count
            null_result = self.execute(
                f"SELECT COUNT(*) FROM {table_name} WHERE {col.name} IS NULL"
            )
            col_analysis["null_count"] = null_result.rows[0][0]
            col_analysis["null_percentage"] = (
                round(col_analysis["null_count"] / max(table_info.row_count, 1) * 100, 2)
                if table_info.row_count > 0 else 0
            )
            
            # Get distinct count
            distinct_result = self.execute(
                f"SELECT COUNT(DISTINCT {col.name}) FROM {table_name}"
            )
            col_analysis["distinct_count"] = distinct_result.rows[0][0]
            col_analysis["uniqueness"] = (
                round(col_analysis["distinct_count"] / max(table_info.row_count, 1) * 100, 2)
                if table_info.row_count > 0 else 0
            )
            
            analysis["columns"][col.name] = col_analysis
        
        return analysis
