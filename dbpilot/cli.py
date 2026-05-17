"""
DBPilot CLI Entry Point
DBPilot命令行入口

Main command-line interface for DBPilot.
"""

import sys
import os
import argparse
from typing import Optional

# Version
__version__ = "1.0.0"


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser"""
    parser = argparse.ArgumentParser(
        prog='dbpilot',
        description='🗄️ DBPilot - Lightweight Terminal Database Intelligent Management Engine',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  dbpilot connect database.db                    Connect to SQLite database
  dbpilot connect database.db --tables           List all tables
  dbpilot connect database.db --info users       Show table info
  dbpilot connect database.db --query "SELECT * FROM users LIMIT 10"
  dbpilot connect database.db --suggest          Get query suggestions
  dbpilot connect database.db --quality users    Analyze data quality
  dbpilot connect database.db --export users --format json
  dbpilot connect database.db --tui              Launch interactive TUI
        """
    )
    
    parser.add_argument(
        '-v', '--version',
        action='version',
        version=f'%(prog)s {__version__}'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Connect command
    connect_parser = subparsers.add_parser(
        'connect',
        help='Connect to a database'
    )
    connect_parser.add_argument(
        'database',
        help='Database file path (SQLite) or connection string'
    )
    connect_parser.add_argument(
        '--type', '-t',
        choices=['sqlite', 'postgresql', 'mysql'],
        default='sqlite',
        help='Database type (default: sqlite)'
    )
    connect_parser.add_argument(
        '--tables',
        action='store_true',
        help='List all tables'
    )
    connect_parser.add_argument(
        '--info',
        metavar='TABLE',
        help='Show detailed table information'
    )
    connect_parser.add_argument(
        '--query', '-q',
        metavar='SQL',
        help='Execute SQL query'
    )
    connect_parser.add_argument(
        '--suggest',
        action='store_true',
        help='Generate intelligent query suggestions'
    )
    connect_parser.add_argument(
        '--suggest-table',
        metavar='TABLE',
        help='Generate suggestions for specific table'
    )
    connect_parser.add_argument(
        '--quality',
        metavar='TABLE',
        help='Analyze data quality for a table'
    )
    connect_parser.add_argument(
        '--stats',
        metavar='TABLE',
        help='Get statistical summary for a table'
    )
    connect_parser.add_argument(
        '--export',
        metavar='TABLE',
        help='Export table data'
    )
    connect_parser.add_argument(
        '--format', '-f',
        choices=['json', 'csv', 'markdown', 'md', 'html', 'sql'],
        default='json',
        help='Export format (default: json)'
    )
    connect_parser.add_argument(
        '--output', '-o',
        metavar='FILE',
        help='Output file path (default: stdout)'
    )
    connect_parser.add_argument(
        '--limit',
        type=int,
        default=1000,
        help='Maximum rows to export (default: 1000)'
    )
    connect_parser.add_argument(
        '--tui',
        action='store_true',
        help='Launch interactive TUI dashboard'
    )
    connect_parser.add_argument(
        '--schema',
        action='store_true',
        help='Show database schema overview'
    )
    
    # Analyze command
    analyze_parser = subparsers.add_parser(
        'analyze',
        help='Analyze database'
    )
    analyze_parser.add_argument(
        'database',
        help='Database file path'
    )
    analyze_parser.add_argument(
        '--duplicates',
        metavar='TABLE',
        help='Find duplicate records in table'
    )
    analyze_parser.add_argument(
        '--columns',
        nargs='+',
        help='Columns to check for duplicates'
    )
    
    return parser


def print_error(message: str):
    """Print error message"""
    print(f"\033[91m✗ Error:\033[0m {message}", file=sys.stderr)


def print_success(message: str):
    """Print success message"""
    print(f"\033[92m✓\033[0m {message}")


def print_info(message: str):
    """Print info message"""
    print(f"\033[94mℹ\033[0m {message}")


def main(args: list = None):
    """Main entry point"""
    parser = create_parser()
    parsed_args = parser.parse_args(args)
    
    if not parsed_args.command:
        parser.print_help()
        return 0
    
    # Handle connect command
    if parsed_args.command == 'connect':
        return handle_connect(parsed_args)
    
    # Handle analyze command
    if parsed_args.command == 'analyze':
        return handle_analyze(parsed_args)
    
    return 0


def handle_connect(args) -> int:
    """Handle connect command"""
    from dbpilot.core.sqlite import SQLiteEngine
    from dbpilot.core.analyzer import DatabaseAnalyzer
    from dbpilot.exporters import ExporterFactory
    from dbpilot.tui.dashboard import Dashboard
    
    db_path = args.database
    
    # Check if database exists
    if args.type == 'sqlite' and not os.path.exists(db_path):
        print_error(f"Database file not found: {db_path}")
        return 1
    
    try:
        # Connect to database
        if args.type == 'sqlite':
            engine = SQLiteEngine(db_path)
        else:
            print_error(f"Unsupported database type: {args.type}")
            return 1
        
        engine.connect()
        print_success(f"Connected to {args.type} database: {db_path}")
        
        # Handle different operations
        if args.tables:
            tables = engine.get_tables()
            print_info(f"Found {len(tables)} tables:")
            for table in tables:
                info = engine.get_table_info(table)
                print(f"  • {table} ({info.row_count:,} rows, {len(info.columns)} columns)")
        
        elif args.info:
            table_name = args.info
            info = engine.get_table_info(table_name)
            
            print(f"\n\033[1m📊 Table: {table_name}\033[0m")
            print(f"  Rows: {info.row_count:,}")
            print(f"  Columns: {len(info.columns)}")
            print(f"  Indexes: {len(info.indexes)}")
            
            print(f"\n\033[1mColumns:\033[0m")
            for col in info.columns:
                flags = []
                if col.primary_key:
                    flags.append("PK")
                if col.foreign_key:
                    flags.append(f"FK→{col.foreign_key[0]}.{col.foreign_key[1]}")
                if not col.nullable:
                    flags.append("NOT NULL")
                
                flag_str = f" [\033[93m{', '.join(flags)}\033[0m]" if flags else ""
                print(f"  • {col.name}: \033[90m{col.type}\033[0m{flag_str}")
        
        elif args.query:
            result = engine.execute(args.query)
            
            if result.error:
                print_error(result.error)
                return 1
            
            if result.columns:
                # Render table
                from dbpilot.tui.dashboard import TableRenderer
                print(TableRenderer.render(result.columns, result.rows))
                print(f"\n\033[90m⏱ {result.execution_time*1000:.2f}ms | {len(result.rows)} rows\033[0m")
            else:
                print_success(f"Query executed. {result.affected_rows} rows affected.")
        
        elif args.suggest or args.suggest_table:
            analyzer = DatabaseAnalyzer(engine)
            table = args.suggest_table if args.suggest_table else None
            suggestions = analyzer.generate_suggestions(table)
            
            print(f"\n\033[1m💡 Query Suggestions:\033[0m\n")
            for i, sug in enumerate(suggestions[:15], 1):
                print(f"  \033[92m{i}.\033[0m {sug.description}")
                print(f"     \033[90m{sug.query}\033[0m\n")
        
        elif args.quality:
            analyzer = DatabaseAnalyzer(engine)
            quality = analyzer.analyze_data_quality(args.quality)
            
            score = quality['quality_score']
            score_color = "\033[92m" if score >= 80 else "\033[93m" if score >= 60 else "\033[91m"
            
            print(f"\n\033[1m🔍 Data Quality: {args.quality}\033[0m")
            print(f"  Overall Score: {score_color}{score}/100\033[0m")
            
            if quality['issues']:
                print(f"\n  \033[1mIssues:\033[0m")
                for issue in quality['issues']:
                    icon = "\033[93m⚠\033[0m" if issue['severity'] == 'warning' else "\033[94mℹ\033[0m"
                    print(f"    {icon} {issue['message']}")
        
        elif args.stats:
            analyzer = DatabaseAnalyzer(engine)
            stats = analyzer.get_table_statistics(args.stats)
            
            print(f"\n\033[1m📈 Statistics: {args.stats}\033[0m")
            print(f"  Rows: {stats['row_count']:,}")
            print(f"  Columns: {stats['column_count']}")
            
            for col_name, col_stats in stats['columns'].items():
                print(f"\n  \033[1m{col_name}\033[0m ({col_stats['type']}):")
                for key, val in col_stats.items():
                    if key not in ['name', 'type'] and val is not None:
                        print(f"    • {key}: {val}")
        
        elif args.export:
            table_name = args.export
            result = engine.execute(f"SELECT * FROM {table_name} LIMIT {args.limit}")
            
            if result.error:
                print_error(result.error)
                return 1
            
            # Convert to dict list
            data = []
            for row in result.rows:
                record = {}
                for i, col in enumerate(result.columns):
                    val = row[i]
                    if hasattr(val, 'isoformat'):
                        val = val.isoformat()
                    record[col] = val
                data.append(record)
            
            # Get exporter
            exporter = ExporterFactory.get_exporter(args.format)
            if not exporter:
                print_error(f"Unsupported format: {args.format}")
                return 1
            
            output = exporter.export(data, result.columns, table_name=table_name)
            
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    f.write(output)
                print_success(f"Exported {len(data)} rows to {args.output}")
            else:
                print(output)
        
        elif args.schema:
            schema = engine.get_schema()
            
            print(f"\n\033[1m📚 Database Schema\033[0m")
            print(f"  Tables: {len(schema)}")
            print(f"  Total Rows: {sum(t.row_count for t in schema.values()):,}")
            print(f"  Total Columns: {sum(len(t.columns) for t in schema.values())}")
            
            print(f"\n\033[1mTables:\033[0m")
            for table_name, info in schema.items():
                print(f"  • {table_name}: {info.row_count:,} rows, {len(info.columns)} columns")
        
        elif args.tui:
            dashboard = Dashboard(engine)
            dashboard.run_interactive()
        
        else:
            # Default: show tables
            tables = engine.get_tables()
            print_info(f"Found {len(tables)} tables. Use --help for more options.")
            for table in tables:
                info = engine.get_table_info(table)
                print(f"  • {table} ({info.row_count:,} rows)")
        
        engine.disconnect()
        return 0
    
    except Exception as e:
        print_error(str(e))
        return 1


def handle_analyze(args) -> int:
    """Handle analyze command"""
    from dbpilot.core.sqlite import SQLiteEngine
    from dbpilot.core.analyzer import DatabaseAnalyzer
    
    if not os.path.exists(args.database):
        print_error(f"Database file not found: {args.database}")
        return 1
    
    try:
        engine = SQLiteEngine(args.database)
        engine.connect()
        
        if args.duplicates:
            analyzer = DatabaseAnalyzer(engine)
            duplicates = analyzer.find_duplicates(args.duplicates, args.columns)
            
            print(f"\n\033[1m🔍 Duplicate Analysis: {args.duplicates}\033[0m")
            print(f"  Columns checked: {', '.join(duplicates['columns_checked'])}")
            print(f"  Duplicates found: {duplicates['duplicate_count']}")
            
            if duplicates['duplicates']:
                print(f"\n  \033[1mTop duplicates:\033[0m")
                for dup in duplicates['duplicates'][:10]:
                    print(f"    • {dup['values']} (appears {dup['count']} times)")
        
        engine.disconnect()
        return 0
    
    except Exception as e:
        print_error(str(e))
        return 1


# Create app for entry point
app = main


if __name__ == '__main__':
    sys.exit(main())
