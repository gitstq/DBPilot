<p align="center">
  <a href="README.md">简体中文</a> | 
  <a href="README_EN.md">English</a> | 
  <a href="README_TC.md">繁體中文</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/Zero%20Dependencies-✓-brightgreen.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Platform-Windows%20|%20macOS%20|%20Linux-lightgrey.svg" alt="Platform">
</p>

<h1 align="center">🗄️ DBPilot</h1>

<p align="center">
  <strong>Lightweight Terminal Database Intelligent Management Engine</strong><br>
  <sub>A zero-dependency, cross-platform CLI tool for database management</sub>
</p>

---

## 🎉 Introduction

**DBPilot** is a **zero-dependency**, **lightweight**, **cross-platform** terminal database management CLI tool. Designed for developers, it provides powerful features like intelligent query suggestions, data visualization, and multi-format export.

### 🎯 Problems We Solve

- ❌ **Bloated Database Tools**: Traditional GUI tools are large with many dependencies
- ❌ **Inefficient CLI Operations**: Writing SQL manually is error-prone without smart hints
- ❌ **Limited Export Formats**: Multiple tools needed for different export formats
- ❌ **Hard to Evaluate Data Quality**: Lack of data quality analysis tools

### ✨ Key Differentiators

| Feature | Traditional Tools | DBPilot |
|---------|------------------|---------|
| **Dependencies** | Multiple third-party libraries | ✅ **Zero dependencies**, pure Python stdlib |
| **Smart Suggestions** | None | ✅ **Intelligent query suggestions** based on schema analysis |
| **Export Formats** | Single format | ✅ **6 formats** (JSON/CSV/Markdown/HTML/SQL/YAML) |
| **Data Analysis** | None | ✅ **Data quality scoring**, intelligent schema analysis |
| **Size** | Large | ✅ **Lightweight**, single-file executable |

---

## ✨ Core Features

### 🗄️ Multi-Database Support
- **SQLite**: Works out of the box, no extra configuration
- **PostgreSQL**: Connect to remote databases
- **MySQL**: Support for mainstream relational databases

### 🧠 Intelligent Analysis
- 📊 **Data Quality Scoring**: Completeness, uniqueness, consistency checks
- 💡 **Smart Query Suggestions**: Auto-generate queries based on table structure
- 📈 **Statistical Summary**: Auto-calculate numeric field statistics

### 📤 Multi-Format Export
- 📋 **JSON**: Structured data, easy for programmatic processing
- 📝 **CSV**: Tabular data, Excel compatible
- 📖 **Markdown**: Documentation friendly, great for display
- 🌐 **HTML**: Web format, beautiful presentation
- 🔧 **SQL**: INSERT statements, easy for migration

### 🖥️ Terminal Interface
- 🎨 **Colored Output**: Syntax highlighting, easy to read
- 📊 **ASCII Tables**: Beautiful data display in terminal
- 💻 **Interactive TUI**: Real-time database operations

---

## 🚀 Quick Start

### 📋 Requirements

- **Python 3.8+**
- **Zero Dependencies**: Uses only Python standard library

### 📦 Installation

```bash
# Method 1: Install from source
git clone https://github.com/gitstq/DBPilot.git
cd DBPilot
pip install -e .

# Method 2: Run directly
python -m dbpilot.cli connect your_database.db
```

### 🔧 Basic Usage

```bash
# Connect to database and list all tables
dbpilot connect database.db --tables

# View table structure details
dbpilot connect database.db --info users

# Execute SQL query
dbpilot connect database.db --query "SELECT * FROM users LIMIT 10"

# Get intelligent query suggestions
dbpilot connect database.db --suggest

# Analyze data quality
dbpilot connect database.db --quality users

# Export data (supports json/csv/markdown/html/sql)
dbpilot connect database.db --export users --format json --output users.json

# Launch interactive TUI
dbpilot connect database.db --tui
```

---

## 📖 Detailed Usage Guide

### 📊 Table Management Commands

```bash
# List all tables
dbpilot connect database.db --tables

# View detailed table info (columns, indexes, foreign keys)
dbpilot connect database.db --info table_name

# View database overview
dbpilot connect database.db --schema
```

### 🔍 Data Analysis Commands

```bash
# Data quality analysis
dbpilot connect database.db --quality table_name

# Statistical summary
dbpilot connect database.db --stats table_name

# Find duplicate records
dbpilot analyze database.db --duplicates table_name
```

### 📤 Data Export Commands

```bash
# Export to JSON
dbpilot connect database.db --export users --format json -o users.json

# Export to CSV
dbpilot connect database.db --export users --format csv -o users.csv

# Export to Markdown
dbpilot connect database.db --export users --format markdown -o users.md

# Export to HTML
dbpilot connect database.db --export users --format html -o users.html

# Export to SQL INSERT statements
dbpilot connect database.db --export users --format sql -o users.sql
```

### 💡 Smart Suggestions

```bash
# Get query suggestions for all tables
dbpilot connect database.db --suggest

# Get suggestions for a specific table
dbpilot connect database.db --suggest-table users
```

### 🖥️ Interactive TUI Mode

```bash
# Launch interactive terminal interface
dbpilot connect database.db --tui
```

In TUI mode, you can:
- Type `tables` to view all tables
- Type `info table_name` to view table details
- Type `quality table_name` to analyze data quality
- Type `suggest` to get query suggestions
- Enter SQL directly to execute queries
- Type `exit` to quit

---

## 💡 Design Philosophy & Roadmap

### 🏗️ Technical Architecture

```
DBPilot/
├── dbpilot/
│   ├── cli.py           # CLI entry point and command parsing
│   ├── core/
│   │   ├── engine.py    # Database engine abstraction layer
│   │   ├── sqlite.py    # SQLite adapter
│   │   └── analyzer.py  # Intelligent analyzer
│   ├── exporters/       # Multi-format exporters
│   ├── tui/             # Terminal interface
│   └── utils/           # Utility functions
└── tests/               # Test suite
```

### 🎯 Design Principles

1. **Zero Dependencies**: Uses only Python standard library for maximum compatibility
2. **Lightweight**: Core code is concise, easy to understand and extend
3. **Cross-Platform**: Supports Windows, macOS, and Linux
4. **Intelligent**: Provides smart analysis and suggestion features

### 📅 Roadmap

- [ ] **v1.1**: PostgreSQL and MySQL support
- [ ] **v1.2**: Database migration functionality
- [ ] **v1.3**: Database backup and restore
- [ ] **v1.4**: SQL formatting feature
- [ ] **v1.5**: Database comparison and synchronization

---

## 📦 Build & Deployment

### 🔨 Build from Source

```bash
# Clone repository
git clone https://github.com/gitstq/DBPilot.git
cd DBPilot

# Install dev dependencies (optional)
pip install -e ".[dev]"

# Run tests
python -m unittest tests.test_dbpilot -v

# Build distribution packages
python setup.py sdist bdist_wheel
```

### 🐳 Docker Deployment

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -e .
ENTRYPOINT ["dbpilot"]
```

---

## 🤝 Contributing

Contributions, bug reports, and suggestions are welcome!

### 📝 Commit Convention

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test related

### 🔀 Pull Request Process

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'feat: add new feature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Create a Pull Request

---

## 📄 License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) file for details.

---

<p align="center">
  Made with ❤️ by DBPilot Team
</p>
