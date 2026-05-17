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
  <strong>輕量級終端資料庫智慧管理引擎</strong><br>
  <sub>Lightweight Terminal Database Intelligent Management Engine</sub>
</p>

---

## 🎉 專案介紹

**DBPilot** 是一款**零依賴**、**輕量級**、**跨平台**的終端資料庫管理命令列工具。專為開發者設計，提供智慧查詢建議、資料視覺化、多格式匯出等強大功能。

### 🎯 解決的痛點

- ❌ **資料庫管理工具臃腫**：傳統GUI工具體積大、依賴多
- ❌ **命令列操作效率低**：手寫SQL容易出錯，缺乏智慧提示
- ❌ **資料匯出格式單一**：需要多種工具才能匯出不同格式
- ❌ **資料品質難以評估**：缺乏資料品質分析工具

### ✨ 自研差異化亮點

| 特性 | 傳統工具 | DBPilot |
|-----|---------|---------|
| **依賴** | 需要多個第三方函式庫 | ✅ **零依賴**，純Python標準庫 |
| **智慧建議** | 無 | ✅ **智慧查詢建議**，基於表結構分析 |
| **匯出格式** | 單一 | ✅ **6種格式**（JSON/CSV/Markdown/HTML/SQL/YAML） |
| **資料分析** | 無 | ✅ **資料品質評分**、表結構智慧分析 |
| **體積** | 較大 | ✅ **輕量級**，單檔案可執行 |

---

## ✨ 核心特性

### 🗄️ 多資料庫支援
- **SQLite**：開箱即用，無需額外配置
- **PostgreSQL**：支援連線遠端資料庫
- **MySQL**：支援主流關聯式資料庫

### 🧠 智慧分析
- 📊 **資料品質評分**：完整性、唯一性、一致性檢查
- 💡 **智慧查詢建議**：基於表結構自動生成查詢建議
- 📈 **統計摘要**：自動計算數值欄位統計資訊

### 📤 多格式匯出
- 📋 **JSON**：結構化資料，易於程式處理
- 📝 **CSV**：表格資料，相容Excel
- 📖 **Markdown**：文件友善，適合展示
- 🌐 **HTML**：網頁格式，美觀展示
- 🔧 **SQL**：INSERT語句，便於遷移

### 🖥️ 終端介面
- 🎨 **彩色輸出**：語法高亮，易於閱讀
- 📊 **ASCII表格**：終端內美觀展示資料
- 💻 **互動式TUI**：即時操作資料庫

---

## 🚀 快速開始

### 📋 環境要求

- **Python 3.8+**
- **零依賴**：僅使用Python標準庫

### 📦 安裝

```bash
# 方式1：從原始碼安裝
git clone https://github.com/gitstq/DBPilot.git
cd DBPilot
pip install -e .

# 方式2：直接執行
python -m dbpilot.cli connect your_database.db
```

### 🔧 基本用法

```bash
# 連線資料庫並列出所有表
dbpilot connect database.db --tables

# 查看表結構詳情
dbpilot connect database.db --info users

# 執行SQL查詢
dbpilot connect database.db --query "SELECT * FROM users LIMIT 10"

# 取得智慧查詢建議
dbpilot connect database.db --suggest

# 分析資料品質
dbpilot connect database.db --quality users

# 匯出資料（支援json/csv/markdown/html/sql）
dbpilot connect database.db --export users --format json --output users.json

# 啟動互動式TUI
dbpilot connect database.db --tui
```

---

## 📖 詳細使用指南

### 📊 表管理命令

```bash
# 列出所有表
dbpilot connect database.db --tables

# 查看表詳細資訊（欄位、索引、外鍵）
dbpilot connect database.db --info table_name

# 查看資料庫概覽
dbpilot connect database.db --schema
```

### 🔍 資料分析命令

```bash
# 資料品質分析
dbpilot connect database.db --quality table_name

# 統計摘要
dbpilot connect database.db --stats table_name

# 尋找重複記錄
dbpilot analyze database.db --duplicates table_name
```

### 📤 資料匯出命令

```bash
# 匯出為JSON
dbpilot connect database.db --export users --format json -o users.json

# 匯出為CSV
dbpilot connect database.db --export users --format csv -o users.csv

# 匯出為Markdown
dbpilot connect database.db --export users --format markdown -o users.md

# 匯出為HTML
dbpilot connect database.db --export users --format html -o users.html

# 匯出為SQL INSERT語句
dbpilot connect database.db --export users --format sql -o users.sql
```

### 💡 智慧建議

```bash
# 取得所有表的查詢建議
dbpilot connect database.db --suggest

# 取得特定表的建議
dbpilot connect database.db --suggest-table users
```

### 🖥️ 互動式TUI模式

```bash
# 啟動互動式終端介面
dbpilot connect database.db --tui
```

在TUI模式下，你可以：
- 輸入 `tables` 查看所有表
- 輸入 `info 表名` 查看表詳情
- 輸入 `quality 表名` 分析資料品質
- 輸入 `suggest` 取得查詢建議
- 直接輸入SQL執行查詢
- 輸入 `exit` 退出

---

## 💡 設計思路與迭代規劃

### 🏗️ 技術架構

```
DBPilot/
├── dbpilot/
│   ├── cli.py           # CLI入口與命令解析
│   ├── core/
│   │   ├── engine.py    # 資料庫引擎抽象層
│   │   ├── sqlite.py    # SQLite適配器
│   │   └── analyzer.py  # 智慧分析器
│   ├── exporters/       # 多格式匯出器
│   ├── tui/             # 終端介面
│   └── utils/           # 工具函數
└── tests/               # 測試套件
```

### 🎯 設計理念

1. **零依賴**：僅使用Python標準庫，確保最大相容性
2. **輕量級**：核心程式碼簡潔，易於理解和擴展
3. **跨平台**：支援Windows、macOS、Linux
4. **智慧化**：提供智慧分析和建議功能

### 📅 迭代規劃

- [ ] **v1.1**：支援PostgreSQL和MySQL
- [ ] **v1.2**：新增資料庫遷移功能
- [ ] **v1.3**：支援資料庫備份與還原
- [ ] **v1.4**：新增SQL格式化功能
- [ ] **v1.5**：支援資料庫對比與同步

---

## 📦 打包與部署指南

### 🔨 從原始碼構建

```bash
# 複製儲存庫
git clone https://github.com/gitstq/DBPilot.git
cd DBPilot

# 安裝開發依賴（可選）
pip install -e ".[dev]"

# 執行測試
python -m unittest tests.test_dbpilot -v

# 構建分發套件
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

## 🤝 貢獻指南

歡迎貢獻程式碼、報告問題或提出建議！

### 📝 提交規範

- `feat:` 新功能
- `fix:` 修復問題
- `docs:` 文件更新
- `refactor:` 程式碼重構
- `test:` 測試相關

### 🔀 提交流程

1. Fork 本儲存庫
2. 建立特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交變更 (`git commit -m 'feat: 新增新功能'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 建立 Pull Request

---

## 📄 開源協議

本專案採用 **MIT 協议** 開源。詳見 [LICENSE](LICENSE) 文件。

---

<p align="center">
  Made with ❤️ by DBPilot Team
</p>
