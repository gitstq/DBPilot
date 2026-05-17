"""
Database Intelligent Analyzer
数据库智能分析器

Provides intelligent query suggestions and data quality analysis.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import re


@dataclass
class QuerySuggestion:
    """Query suggestion structure"""
    query: str
    description: str
    category: str  # 'select', 'insert', 'update', 'delete', 'analysis'


class DatabaseAnalyzer:
    """Intelligent database analyzer"""
    
    def __init__(self, engine):
        self.engine = engine
    
    def generate_suggestions(self, table_name: str = None) -> List[QuerySuggestion]:
        """Generate intelligent query suggestions"""
        suggestions = []
        
        if table_name:
            table_info = self.engine.get_table_info(table_name)
            suggestions.extend(self._generate_table_suggestions(table_info))
        else:
            tables = self.engine.get_tables()
            for table in tables:
                table_info = self.engine.get_table_info(table)
                suggestions.extend(self._generate_table_suggestions(table_info))
        
        return suggestions
    
    def _generate_table_suggestions(self, table_info) -> List[QuerySuggestion]:
        """Generate suggestions for a specific table"""
        suggestions = []
        table_name = table_info.name
        columns = table_info.columns
        
        # Basic SELECT suggestions
        col_names = [c.name for c in columns[:5]]  # First 5 columns
        suggestions.append(QuerySuggestion(
            query=f"SELECT * FROM {table_name} LIMIT 10;",
            description=f"查看 {table_name} 表的前10条记录",
            category="select"
        ))
        
        # Count suggestion
        suggestions.append(QuerySuggestion(
            query=f"SELECT COUNT(*) FROM {table_name};",
            description=f"统计 {table_name} 表的总记录数",
            category="analysis"
        ))
        
        # Find primary key
        pk_cols = [c.name for c in columns if c.primary_key]
        if pk_cols:
            suggestions.append(QuerySuggestion(
                query=f"SELECT * FROM {table_name} ORDER BY {pk_cols[0]} DESC LIMIT 10;",
                description=f"按主键 {pk_cols[0]} 倒序查看最新记录",
                category="select"
            ))
        
        # Find date/timestamp columns
        date_cols = [c.name for c in columns 
                     if any(kw in c.type.lower() for kw in ['date', 'time', 'datetime'])]
        if date_cols:
            suggestions.append(QuerySuggestion(
                query=f"SELECT * FROM {table_name} ORDER BY {date_cols[0]} DESC LIMIT 10;",
                description=f"按时间字段 {date_cols[0]} 查看最新记录",
                category="select"
            ))
        
        # Find numeric columns for aggregation
        numeric_cols = [c.name for c in columns 
                        if any(kw in c.type.lower() for kw in ['int', 'float', 'double', 'decimal', 'real', 'numeric'])]
        if numeric_cols:
            col = numeric_cols[0]
            suggestions.append(QuerySuggestion(
                query=f"SELECT SUM({col}), AVG({col}), MIN({col}), MAX({col}) FROM {table_name};",
                description=f"统计 {col} 字段的汇总信息（总和、平均值、最小值、最大值）",
                category="analysis"
            ))
        
        # Find foreign key relationships
        fk_cols = [c for c in columns if c.foreign_key]
        for fk_col in fk_cols:
            ref_table, ref_col = fk_col.foreign_key
            suggestions.append(QuerySuggestion(
                query=f"SELECT t1.*, t2.* FROM {table_name} t1 JOIN {ref_table} t2 ON t1.{fk_col.name} = t2.{ref_col};",
                description=f"关联查询 {table_name} 与 {ref_table} 表",
                category="select"
            ))
        
        # Group by suggestions for categorical columns
        text_cols = [c.name for c in columns 
                     if any(kw in c.type.lower() for kw in ['char', 'text', 'varchar'])]
        if text_cols and table_info.row_count > 10:
            col = text_cols[0]
            suggestions.append(QuerySuggestion(
                query=f"SELECT {col}, COUNT(*) as cnt FROM {table_name} GROUP BY {col} ORDER BY cnt DESC LIMIT 10;",
                description=f"按 {col} 字段分组统计",
                category="analysis"
            ))
        
        return suggestions
    
    def analyze_data_quality(self, table_name: str) -> Dict[str, Any]:
        """Analyze data quality for a table"""
        table_info = self.engine.get_table_info(table_name)
        analysis = {
            "table_name": table_name,
            "total_rows": table_info.row_count,
            "total_columns": len(table_info.columns),
            "quality_score": 0,
            "issues": [],
            "column_analysis": {}
        }
        
        if table_info.row_count == 0:
            analysis["issues"].append({
                "severity": "warning",
                "message": "表为空，没有任何数据"
            })
            return analysis
        
        total_score = 0
        
        for col in table_info.columns:
            col_analysis = self._analyze_column(table_name, col, table_info.row_count)
            analysis["column_analysis"][col.name] = col_analysis
            total_score += col_analysis["quality_score"]
            
            # Check for issues
            if col_analysis["null_percentage"] > 50:
                analysis["issues"].append({
                    "severity": "warning",
                    "message": f"列 '{col.name}' 有 {col_analysis['null_percentage']}% 的空值"
                })
            
            if col_analysis["distinct_count"] == 1 and not col.nullable:
                analysis["issues"].append({
                    "severity": "info",
                    "message": f"列 '{col.name}' 所有值都相同"
                })
        
        # Calculate overall quality score
        analysis["quality_score"] = round(total_score / len(table_info.columns), 2)
        
        return analysis
    
    def _analyze_column(self, table_name: str, column, row_count: int) -> Dict[str, Any]:
        """Analyze a single column"""
        col_name = column.name
        
        # Get null count
        null_result = self.engine.execute(
            f"SELECT COUNT(*) FROM {table_name} WHERE {col_name} IS NULL"
        )
        null_count = null_result.rows[0][0] if null_result.rows else 0
        
        # Get distinct count
        distinct_result = self.engine.execute(
            f"SELECT COUNT(DISTINCT {col_name}) FROM {table_name}"
        )
        distinct_count = distinct_result.rows[0][0] if distinct_result.rows else 0
        
        # Calculate metrics
        null_percentage = round(null_count / max(row_count, 1) * 100, 2)
        uniqueness = round(distinct_count / max(row_count, 1) * 100, 2)
        
        # Calculate quality score (0-100)
        quality_score = 100
        if not column.nullable and null_count > 0:
            quality_score -= 30  # Penalty for nulls in non-nullable column
        elif null_count > 0:
            quality_score -= null_percentage * 0.3
        
        if column.primary_key and uniqueness < 100:
            quality_score -= 50  # Primary key should be 100% unique
        
        quality_score = max(0, min(100, quality_score))
        
        return {
            "name": col_name,
            "type": column.type,
            "nullable": column.nullable,
            "primary_key": column.primary_key,
            "null_count": null_count,
            "null_percentage": null_percentage,
            "distinct_count": distinct_count,
            "uniqueness": uniqueness,
            "quality_score": round(quality_score, 2)
        }
    
    def get_table_statistics(self, table_name: str) -> Dict[str, Any]:
        """Get statistical summary for a table"""
        table_info = self.engine.get_table_info(table_name)
        stats = {
            "table_name": table_name,
            "row_count": table_info.row_count,
            "column_count": len(table_info.columns),
            "index_count": len(table_info.indexes),
            "columns": {}
        }
        
        for col in table_info.columns:
            col_stats = self._get_column_statistics(table_name, col)
            stats["columns"][col.name] = col_stats
        
        return stats
    
    def _get_column_statistics(self, table_name: str, column) -> Dict[str, Any]:
        """Get statistics for a single column"""
        col_name = column.name
        col_type = column.type.lower()
        stats = {
            "name": col_name,
            "type": column.type
        }
        
        # Numeric statistics
        if any(kw in col_type for kw in ['int', 'float', 'double', 'decimal', 'real', 'numeric']):
            result = self.engine.execute(
                f"SELECT MIN({col_name}), MAX({col_name}), AVG({col_name}), SUM({col_name}) FROM {table_name}"
            )
            if result.rows and result.rows[0][0] is not None:
                row = result.rows[0]
                stats["min"] = row[0]
                stats["max"] = row[1]
                stats["avg"] = round(row[2], 4) if row[2] else None
                stats["sum"] = row[3]
        
        # Text statistics
        elif any(kw in col_type for kw in ['char', 'text', 'varchar']):
            result = self.engine.execute(
                f"SELECT MIN(LENGTH({col_name})), MAX(LENGTH({col_name})), AVG(LENGTH({col_name})) FROM {table_name} WHERE {col_name} IS NOT NULL"
            )
            if result.rows and result.rows[0][0] is not None:
                row = result.rows[0]
                stats["min_length"] = row[0]
                stats["max_length"] = row[1]
                stats["avg_length"] = round(row[2], 2) if row[2] else None
        
        return stats
    
    def find_duplicates(self, table_name: str, columns: List[str] = None) -> Dict[str, Any]:
        """Find duplicate records"""
        table_info = self.engine.get_table_info(table_name)
        
        if columns is None:
            # Use all columns except primary key
            columns = [c.name for c in table_info.columns if not c.primary_key]
        
        col_str = ", ".join(columns)
        
        result = self.engine.execute(f"""
            SELECT {col_str}, COUNT(*) as duplicate_count
            FROM {table_name}
            GROUP BY {col_str}
            HAVING COUNT(*) > 1
            ORDER BY duplicate_count DESC
            LIMIT 100
        """)
        
        duplicates = []
        for row in result.rows:
            duplicate = {
                "values": dict(zip(columns, row[:-1])),
                "count": row[-1]
            }
            duplicates.append(duplicate)
        
        return {
            "table_name": table_name,
            "columns_checked": columns,
            "duplicate_count": len(duplicates),
            "duplicates": duplicates
        }
