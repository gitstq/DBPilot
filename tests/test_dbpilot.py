"""
DBPilot Test Suite
测试套件
"""

import unittest
import os
import sys
import tempfile
import sqlite3

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dbpilot.core.sqlite import SQLiteEngine
from dbpilot.core.analyzer import DatabaseAnalyzer
from dbpilot.exporters import ExporterFactory


class TestSQLiteEngine(unittest.TestCase):
    """Test SQLite engine functionality"""
    
    @classmethod
    def setUpClass(cls):
        """Create test database"""
        cls.db_fd, cls.db_path = tempfile.mkstemp(suffix='.db')
        
        # Create test tables
        conn = sqlite3.connect(cls.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                age INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Orders table
        cursor.execute('''
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                product TEXT,
                amount REAL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Insert test data
        cursor.executemany(
            'INSERT INTO users (name, email, age) VALUES (?, ?, ?)',
            [
                ('Alice', 'alice@example.com', 25),
                ('Bob', 'bob@example.com', 30),
                ('Charlie', 'charlie@example.com', None),
                ('David', None, 28),
            ]
        )
        
        cursor.executemany(
            'INSERT INTO orders (user_id, product, amount) VALUES (?, ?, ?)',
            [
                (1, 'Book', 29.99),
                (1, 'Pen', 5.99),
                (2, 'Laptop', 999.99),
                (3, 'Phone', 699.99),
            ]
        )
        
        conn.commit()
        conn.close()
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test database"""
        os.close(cls.db_fd)
        os.unlink(cls.db_path)
    
    def test_connect(self):
        """Test database connection"""
        engine = SQLiteEngine(self.db_path)
        result = engine.connect()
        self.assertTrue(result)
        engine.disconnect()
    
    def test_get_tables(self):
        """Test getting table list"""
        with SQLiteEngine(self.db_path) as engine:
            tables = engine.get_tables()
            self.assertIn('users', tables)
            self.assertIn('orders', tables)
    
    def test_get_table_info(self):
        """Test getting table info"""
        with SQLiteEngine(self.db_path) as engine:
            info = engine.get_table_info('users')
            self.assertEqual(info.name, 'users')
            self.assertGreaterEqual(info.row_count, 4)
            self.assertEqual(len(info.columns), 5)
    
    def test_execute_select(self):
        """Test SELECT query"""
        with SQLiteEngine(self.db_path) as engine:
            result = engine.execute('SELECT * FROM users WHERE name != "Test"')
            self.assertIsNone(result.error)
            self.assertGreaterEqual(len(result.rows), 4)
            self.assertIn('id', result.columns)
            self.assertIn('name', result.columns)
    
    def test_execute_insert(self):
        """Test INSERT query"""
        with SQLiteEngine(self.db_path) as engine:
            result = engine.execute(
                "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
                ('Test', 'test@example.com', 99)
            )
            self.assertIsNone(result.error)
    
    def test_column_info(self):
        """Test column information"""
        with SQLiteEngine(self.db_path) as engine:
            info = engine.get_table_info('users')
            
            # Find id column
            id_col = next(c for c in info.columns if c.name == 'id')
            self.assertTrue(id_col.primary_key)
            
            # Find name column
            name_col = next(c for c in info.columns if c.name == 'name')
            self.assertFalse(name_col.nullable)
    
    def test_foreign_key(self):
        """Test foreign key detection"""
        with SQLiteEngine(self.db_path) as engine:
            info = engine.get_table_info('orders')
            
            user_id_col = next(c for c in info.columns if c.name == 'user_id')
            self.assertIsNotNone(user_id_col.foreign_key)
            self.assertEqual(user_id_col.foreign_key, ('users', 'id'))


class TestDatabaseAnalyzer(unittest.TestCase):
    """Test database analyzer functionality"""
    
    @classmethod
    def setUpClass(cls):
        """Create test database"""
        cls.db_fd, cls.db_path = tempfile.mkstemp(suffix='.db')
        
        conn = sqlite3.connect(cls.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                price REAL,
                category TEXT
            )
        ''')
        
        cursor.executemany(
            'INSERT INTO products (name, price, category) VALUES (?, ?, ?)',
            [
                ('Product A', 10.0, 'Electronics'),
                ('Product B', 20.0, 'Electronics'),
                ('Product C', None, 'Books'),
                ('Product D', 40.0, None),
            ]
        )
        
        conn.commit()
        conn.close()
    
    @classmethod
    def tearDownClass(cls):
        """Clean up"""
        os.close(cls.db_fd)
        os.unlink(cls.db_path)
    
    def test_generate_suggestions(self):
        """Test query suggestion generation"""
        with SQLiteEngine(self.db_path) as engine:
            analyzer = DatabaseAnalyzer(engine)
            suggestions = analyzer.generate_suggestions('products')
            
            self.assertGreater(len(suggestions), 0)
            
            # Check suggestion structure
            for sug in suggestions:
                self.assertIsNotNone(sug.query)
                self.assertIsNotNone(sug.description)
                self.assertIsNotNone(sug.category)
    
    def test_analyze_data_quality(self):
        """Test data quality analysis"""
        with SQLiteEngine(self.db_path) as engine:
            analyzer = DatabaseAnalyzer(engine)
            quality = analyzer.analyze_data_quality('products')
            
            self.assertEqual(quality['table_name'], 'products')
            self.assertEqual(quality['total_rows'], 4)
            self.assertIn('quality_score', quality)
            self.assertIn('column_analysis', quality)
    
    def test_get_statistics(self):
        """Test statistics generation"""
        with SQLiteEngine(self.db_path) as engine:
            analyzer = DatabaseAnalyzer(engine)
            stats = analyzer.get_table_statistics('products')
            
            self.assertEqual(stats['table_name'], 'products')
            self.assertEqual(stats['row_count'], 4)
            self.assertIn('columns', stats)


class TestExporters(unittest.TestCase):
    """Test export functionality"""
    
    def test_json_exporter(self):
        """Test JSON export"""
        exporter = ExporterFactory.get_exporter('json')
        self.assertIsNotNone(exporter)
        
        data = [{'name': 'Alice', 'age': 25}]
        result = exporter.export(data, ['name', 'age'])
        self.assertIn('Alice', result)
        self.assertIn('25', result)
    
    def test_csv_exporter(self):
        """Test CSV export"""
        exporter = ExporterFactory.get_exporter('csv')
        self.assertIsNotNone(exporter)
        
        data = [{'name': 'Alice', 'age': 25}]
        result = exporter.export(data, ['name', 'age'])
        self.assertIn('name,age', result)
        self.assertIn('Alice,25', result)
    
    def test_markdown_exporter(self):
        """Test Markdown export"""
        exporter = ExporterFactory.get_exporter('markdown')
        self.assertIsNotNone(exporter)
        
        data = [{'name': 'Alice', 'age': 25}]
        result = exporter.export(data, ['name', 'age'])
        self.assertIn('| name | age |', result)
        self.assertIn('| Alice | 25 |', result)
    
    def test_html_exporter(self):
        """Test HTML export"""
        exporter = ExporterFactory.get_exporter('html')
        self.assertIsNotNone(exporter)
        
        data = [{'name': 'Alice', 'age': 25}]
        result = exporter.export(data, ['name', 'age'])
        self.assertIn('<table', result)
        self.assertIn('Alice', result)
    
    def test_sql_exporter(self):
        """Test SQL export"""
        exporter = ExporterFactory.get_exporter('sql')
        self.assertIsNotNone(exporter)
        
        data = [{'name': 'Alice', 'age': 25}]
        result = exporter.export(data, ['name', 'age'], table_name='users')
        self.assertIn('INSERT INTO users', result)
        self.assertIn('Alice', result)
    
    def test_get_supported_formats(self):
        """Test supported formats list"""
        formats = ExporterFactory.get_supported_formats()
        self.assertIn('json', formats)
        self.assertIn('csv', formats)
        self.assertIn('markdown', formats)
        self.assertIn('html', formats)
        self.assertIn('sql', formats)


if __name__ == '__main__':
    unittest.main(verbosity=2)
