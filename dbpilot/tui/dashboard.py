"""
Terminal User Interface Dashboard
终端用户界面仪表盘

Interactive TUI for database management.
"""

import sys
from typing import Optional, List, Dict, Any


class Colors:
    """ANSI color codes"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    UNDERLINE = '\033[4m'
    RESET = '\033[0m'
    
    # Background colors
    BG_BLUE = '\033[44m'
    BG_GREEN = '\033[42m'
    BG_RED = '\033[41m'
    BG_YELLOW = '\033[43m'


class TableRenderer:
    """ASCII table renderer"""
    
    @staticmethod
    def render(columns: List[str], rows: List[tuple], max_width: int = 120, max_rows: int = 50) -> str:
        """Render data as ASCII table"""
        if not columns:
            return "No data"
        
        # Calculate column widths
        col_widths = []
        for i, col in enumerate(columns):
            max_len = len(str(col))
            for row in rows[:max_rows]:
                if i < len(row):
                    val_len = len(str(row[i]) if row[i] is not None else 'NULL')
                    max_len = max(max_len, val_len)
            # Limit column width
            max_len = min(max_len, 40)
            col_widths.append(max_len)
        
        # Build table
        lines = []
        
        # Top border
        border_parts = ['─' * (w + 2) for w in col_widths]
        lines.append('┌' + '┬'.join(border_parts) + '┐')
        
        # Header
        header_parts = []
        for i, col in enumerate(columns):
            w = col_widths[i]
            header_parts.append(f' {str(col)[:w]:<{w}} ')
        lines.append('│' + '│'.join(header_parts) + '│')
        
        # Header separator
        lines.append('├' + '┼'.join(border_parts) + '┤')
        
        # Data rows
        display_rows = rows[:max_rows]
        for row in display_rows:
            row_parts = []
            for i, w in enumerate(col_widths):
                if i < len(row):
                    val = row[i]
                    if val is None:
                        val_str = f'{Colors.DIM}NULL{Colors.RESET}'
                    else:
                        val_str = str(val)
                    # Truncate if too long
                    if len(val_str) > w:
                        val_str = val_str[:w-3] + '...'
                    row_parts.append(f' {val_str:<{w}} ')
                else:
                    row_parts.append(' ' * (w + 2))
            lines.append('│' + '│'.join(row_parts) + '│')
        
        # Bottom border
        lines.append('└' + '┴'.join(border_parts) + '┘')
        
        # Add row count info
        if len(rows) > max_rows:
            lines.append(f'{Colors.DIM}... showing {max_rows} of {len(rows)} rows{Colors.RESET}')
        
        return '\n'.join(lines)


class Dashboard:
    """TUI Dashboard for database management"""
    
    def __init__(self, engine):
        self.engine = engine
        self.current_table = None
        self.renderer = TableRenderer()
    
    def clear_screen(self):
        """Clear terminal screen"""
        print('\033[2J\033[H', end='')
    
    def print_header(self, title: str):
        """Print dashboard header"""
        width = 70
        print()
        print(f"{Colors.BG_BLUE}{' ' * width}{Colors.RESET}")
        print(f"{Colors.BG_BLUE}{Colors.BOLD}  🗄️  {title:<{width-5}}{Colors.RESET}")
        print(f"{Colors.BG_BLUE}{' ' * width}{Colors.RESET}")
        print()
    
    def print_section(self, title: str):
        """Print section header"""
        print(f"\n{Colors.BOLD}{Colors.CYAN}▶ {title}{Colors.RESET}")
        print(f"{Colors.DIM}{'─' * 50}{Colors.RESET}")
    
    def print_table_list(self):
        """Print list of tables"""
        tables = self.engine.get_tables()
        self.print_section(f"📋 Tables ({len(tables)})")
        
        if not tables:
            print(f"  {Colors.DIM}No tables found{Colors.RESET}")
            return
        
        for i, table in enumerate(tables, 1):
            info = self.engine.get_table_info(table)
            print(f"  {Colors.GREEN}{i:2}.{Colors.RESET} {table:<30} "
                  f"{Colors.DIM}({info.row_count:,} rows, {len(info.columns)} cols){Colors.RESET}")
    
    def print_table_info(self, table_name: str):
        """Print detailed table information"""
        info = self.engine.get_table_info(table_name)
        
        self.print_section(f"📊 Table: {table_name}")
        print(f"  {Colors.BOLD}Rows:{Colors.RESET} {info.row_count:,}")
        print(f"  {Colors.BOLD}Columns:{Colors.RESET} {len(info.columns)}")
        print(f"  {Colors.BOLD}Indexes:{Colors.RESET} {len(info.indexes)}")
        
        # Column details
        print(f"\n  {Colors.BOLD}Columns:{Colors.RESET}")
        for col in info.columns:
            flags = []
            if col.primary_key:
                flags.append(f"{Colors.YELLOW}PK{Colors.RESET}")
            if col.foreign_key:
                flags.append(f"{Colors.CYAN}FK→{col.foreign_key[0]}.{col.foreign_key[1]}{Colors.RESET}")
            if not col.nullable:
                flags.append(f"{Colors.RED}NOT NULL{Colors.RESET}")
            
            flag_str = f" [{', '.join(flags)}]" if flags else ""
            print(f"    • {col.name:<20} {Colors.DIM}{col.type}{Colors.RESET}{flag_str}")
        
        # Index details
        if info.indexes:
            print(f"\n  {Colors.BOLD}Indexes:{Colors.RESET}")
            for idx in info.indexes:
                unique_str = f"{Colors.GREEN}UNIQUE{Colors.RESET} " if idx['unique'] else ""
                cols_str = ", ".join(idx['columns'])
                print(f"    • {idx['name']}: {unique_str}({cols_str})")
    
    def print_query_result(self, result):
        """Print query result"""
        if result.error:
            print(f"\n{Colors.BG_RED} Error {Colors.RESET}")
            print(f"  {Colors.RED}{result.error}{Colors.RESET}")
            return
        
        if result.columns:
            print(self.renderer.render(result.columns, result.rows))
            print(f"\n{Colors.DIM}⏱ {result.execution_time*1000:.2f}ms | "
                  f"{len(result.rows)} rows{Colors.RESET}")
        else:
            print(f"\n{Colors.GREEN}✓ Query executed successfully{Colors.RESET}")
            if result.affected_rows >= 0:
                print(f"  {Colors.DIM}{result.affected_rows} rows affected{Colors.RESET}")
    
    def print_suggestions(self, table_name: str = None):
        """Print query suggestions"""
        from ..core.analyzer import DatabaseAnalyzer
        analyzer = DatabaseAnalyzer(self.engine)
        suggestions = analyzer.generate_suggestions(table_name)
        
        self.print_section("💡 Query Suggestions")
        
        for i, sug in enumerate(suggestions[:10], 1):
            print(f"\n  {Colors.GREEN}{i}.{Colors.RESET} {sug.description}")
            print(f"    {Colors.DIM}{sug.query[:70]}{'...' if len(sug.query) > 70 else ''}{Colors.RESET}")
    
    def print_data_quality(self, table_name: str):
        """Print data quality analysis"""
        from ..core.analyzer import DatabaseAnalyzer
        analyzer = DatabaseAnalyzer(self.engine)
        quality = analyzer.analyze_data_quality(table_name)
        
        self.print_section(f"🔍 Data Quality: {table_name}")
        
        score = quality['quality_score']
        if score >= 80:
            score_color = Colors.GREEN
        elif score >= 60:
            score_color = Colors.YELLOW
        else:
            score_color = Colors.RED
        
        print(f"\n  {Colors.BOLD}Overall Quality Score:{Colors.RESET} {score_color}{score}/100{Colors.RESET}")
        
        if quality['issues']:
            print(f"\n  {Colors.BOLD}Issues:{Colors.RESET}")
            for issue in quality['issues']:
                severity = issue['severity']
                if severity == 'warning':
                    icon = f"{Colors.YELLOW}⚠{Colors.RESET}"
                elif severity == 'error':
                    icon = f"{Colors.RED}✗{Colors.RESET}"
                else:
                    icon = f"{Colors.BLUE}ℹ{Colors.RESET}"
                print(f"    {icon} {issue['message']}")
    
    def print_schema_overview(self):
        """Print database schema overview"""
        schema = self.engine.get_schema()
        
        self.print_section("📚 Schema Overview")
        
        total_tables = len(schema)
        total_rows = sum(t.row_count for t in schema.values())
        total_cols = sum(len(t.columns) for t in schema.values())
        
        print(f"  {Colors.BOLD}Tables:{Colors.RESET} {total_tables}")
        print(f"  {Colors.BOLD}Total Rows:{Colors.RESET} {total_rows:,}")
        print(f"  {Colors.BOLD}Total Columns:{Colors.RESET} {total_cols}")
    
    def run_interactive(self):
        """Run interactive TUI mode"""
        self.clear_screen()
        self.print_header("DBPilot Dashboard")
        
        try:
            self.print_schema_overview()
            self.print_table_list()
            
            print(f"\n{Colors.DIM}Press Ctrl+C to exit{Colors.RESET}")
            
            while True:
                try:
                    cmd = input(f"\n{Colors.GREEN}dbpilot>{Colors.RESET} ").strip()
                    
                    if not cmd:
                        continue
                    
                    if cmd.lower() in ('exit', 'quit', 'q'):
                        break
                    
                    elif cmd.lower() == 'tables':
                        self.print_table_list()
                    
                    elif cmd.lower().startswith('info '):
                        table = cmd[5:].strip()
                        self.print_table_info(table)
                    
                    elif cmd.lower().startswith('quality '):
                        table = cmd[8:].strip()
                        self.print_data_quality(table)
                    
                    elif cmd.lower().startswith('suggest'):
                        table = cmd[7:].strip() if len(cmd) > 7 else None
                        self.print_suggestions(table)
                    
                    elif cmd.lower().startswith('select') or cmd.lower().startswith('show'):
                        result = self.engine.execute(cmd)
                        self.print_query_result(result)
                    
                    else:
                        result = self.engine.execute(cmd)
                        self.print_query_result(result)
                
                except KeyboardInterrupt:
                    print(f"\n{Colors.DIM}Use 'exit' to quit{Colors.RESET}")
                except Exception as e:
                    print(f"{Colors.RED}Error: {e}{Colors.RESET}")
        
        except KeyboardInterrupt:
            pass
        
        print(f"\n{Colors.GREEN}Goodbye! 👋{Colors.RESET}\n")
