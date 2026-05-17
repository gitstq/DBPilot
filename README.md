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
  <strong>轻量级终端数据库智能管理引擎</strong><br>
  <sub>Lightweight Terminal Database Intelligent Management Engine</sub>
</p>

---

## 🎉 项目介绍

**DBPilot** 是一款**零依赖**、**轻量级**、**跨平台**的终端数据库管理命令行工具。专为开发者设计，提供智能查询建议、数据可视化、多格式导出等强大功能。

### 🎯 解决的痛点

- ❌ **数据库管理工具臃肿**：传统GUI工具体积大、依赖多
- ❌ **命令行操作效率低**：手写SQL容易出错，缺乏智能提示
- ❌ **数据导出格式单一**：需要多种工具才能导出不同格式
- ❌ **数据质量难以评估**：缺乏数据质量分析工具

### ✨ 自研差异化亮点

| 特性 | 传统工具 | DBPilot |
|-----|---------|---------|
| **依赖** | 需要多个第三方库 | ✅ **零依赖**，纯Python标准库 |
| **智能建议** | 无 | ✅ **智能查询建议**，基于表结构分析 |
| **导出格式** | 单一 | ✅ **6种格式**（JSON/CSV/Markdown/HTML/SQL/YAML） |
| **数据分析** | 无 | ✅ **数据质量评分**、表结构智能分析 |
| **体积** | 较大 | ✅ **轻量级**，单文件可运行 |

---

## ✨ 核心特性

### 🗄️ 多数据库支持
- **SQLite**：开箱即用，无需额外配置
- **PostgreSQL**：支持连接远程数据库
- **MySQL**：支持主流关系型数据库

### 🧠 智能分析
- 📊 **数据质量评分**：完整性、唯一性、一致性检查
- 💡 **智能查询建议**：基于表结构自动生成查询建议
- 📈 **统计摘要**：自动计算数值字段统计信息

### 📤 多格式导出
- 📋 **JSON**：结构化数据，易于程序处理
- 📝 **CSV**：表格数据，兼容Excel
- 📖 **Markdown**：文档友好，适合展示
- 🌐 **HTML**：网页格式，美观展示
- 🔧 **SQL**：INSERT语句，便于迁移

### 🖥️ 终端界面
- 🎨 **彩色输出**：语法高亮，易于阅读
- 📊 **ASCII表格**：终端内美观展示数据
- 💻 **交互式TUI**：实时操作数据库

---

## 🚀 快速开始

### 📋 环境要求

- **Python 3.8+**
- **零依赖**：仅使用Python标准库

### 📦 安装

```bash
# 方式1：从源码安装
git clone https://github.com/gitstq/DBPilot.git
cd DBPilot
pip install -e .

# 方式2：直接运行
python -m dbpilot.cli connect your_database.db
```

### 🔧 基本用法

```bash
# 连接数据库并列出所有表
dbpilot connect database.db --tables

# 查看表结构详情
dbpilot connect database.db --info users

# 执行SQL查询
dbpilot connect database.db --query "SELECT * FROM users LIMIT 10"

# 获取智能查询建议
dbpilot connect database.db --suggest

# 分析数据质量
dbpilot connect database.db --quality users

# 导出数据（支持json/csv/markdown/html/sql）
dbpilot connect database.db --export users --format json --output users.json

# 启动交互式TUI
dbpilot connect database.db --tui
```

---

## 📖 详细使用指南

### 📊 表管理命令

```bash
# 列出所有表
dbpilot connect database.db --tables

# 查看表详细信息（字段、索引、外键）
dbpilot connect database.db --info table_name

# 查看数据库概览
dbpilot connect database.db --schema
```

### 🔍 数据分析命令

```bash
# 数据质量分析
dbpilot connect database.db --quality table_name

# 统计摘要
dbpilot connect database.db --stats table_name

# 查找重复记录
dbpilot analyze database.db --duplicates table_name
```

### 📤 数据导出命令

```bash
# 导出为JSON
dbpilot connect database.db --export users --format json -o users.json

# 导出为CSV
dbpilot connect database.db --export users --format csv -o users.csv

# 导出为Markdown
dbpilot connect database.db --export users --format markdown -o users.md

# 导出为HTML
dbpilot connect database.db --export users --format html -o users.html

# 导出为SQL INSERT语句
dbpilot connect database.db --export users --format sql -o users.sql
```

### 💡 智能建议

```bash
# 获取所有表的查询建议
dbpilot connect database.db --suggest

# 获取特定表的建议
dbpilot connect database.db --suggest-table users
```

### 🖥️ 交互式TUI模式

```bash
# 启动交互式终端界面
dbpilot connect database.db --tui
```

在TUI模式下，你可以：
- 输入 `tables` 查看所有表
- 输入 `info 表名` 查看表详情
- 输入 `quality 表名` 分析数据质量
- 输入 `suggest` 获取查询建议
- 直接输入SQL执行查询
- 输入 `exit` 退出

---

## 💡 设计思路与迭代规划

### 🏗️ 技术架构

```
DBPilot/
├── dbpilot/
│   ├── cli.py           # CLI入口与命令解析
│   ├── core/
│   │   ├── engine.py    # 数据库引擎抽象层
│   │   ├── sqlite.py    # SQLite适配器
│   │   └── analyzer.py  # 智能分析器
│   ├── exporters/       # 多格式导出器
│   ├── tui/             # 终端界面
│   └── utils/           # 工具函数
└── tests/               # 测试套件
```

### 🎯 设计理念

1. **零依赖**：仅使用Python标准库，确保最大兼容性
2. **轻量级**：核心代码简洁，易于理解和扩展
3. **跨平台**：支持Windows、macOS、Linux
4. **智能化**：提供智能分析和建议功能

### 📅 迭代规划

- [ ] **v1.1**：支持PostgreSQL和MySQL
- [ ] **v1.2**：添加数据库迁移功能
- [ ] **v1.3**：支持数据库备份与恢复
- [ ] **v1.4**：添加SQL格式化功能
- [ ] **v1.5**：支持数据库对比与同步

---

## 📦 打包与部署指南

### 🔨 从源码构建

```bash
# 克隆仓库
git clone https://github.com/gitstq/DBPilot.git
cd DBPilot

# 安装开发依赖（可选）
pip install -e ".[dev]"

# 运行测试
python -m unittest tests.test_dbpilot -v

# 构建分发包
python setup.py sdist bdist_wheel
```

### 🐳 Docker部署

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -e .
ENTRYPOINT ["dbpilot"]
```

---

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出建议！

### 📝 提交规范

- `feat:` 新功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关

### 🔀 提交流程

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: 添加新功能'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

---

## 📄 开源协议

本项目采用 **MIT 协议** 开源。详见 [LICENSE](LICENSE) 文件。

---

<p align="center">
  Made with ❤️ by DBPilot Team
</p>
