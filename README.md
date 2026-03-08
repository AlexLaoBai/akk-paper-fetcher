# AKK Paper Fetcher | AKK论文智能抓取工具

[![Version](https://img.shields.io/badge/version-3.0.0-blue)](https://github.com/AlexLaoBai/akk-paper-fetcher)
[![Python](https://img.shields.io/badge/python-3.8+-green)](https://www.python.org/)

升级版AKK论文智能抓取工具 - 支持PDF下载、完整内容抓取、关键词分类、批量处理、知识库集成。

## ✨ 功能特性

### 1. PDF下载
- ✅ 多源下载（PMC、DOI、出版社）
- ✅ 完整性验证
- ✅ 损坏自动重试
- ✅ 下载链接记录

### 2. 完整内容
- ✅ 全文HTML抓取
- ✅ 关键内容摘要
- ✅ 图片提取保存（规划中）

### 3. 关键词分类
- ✅ 自动标签生成
- ✅ 主题分类（代谢疾病、肠道疾病、癌症、神经系统等）
- ✅ 疾病关联

### 4. 批量处理
- ✅ 批量PMID输入
- ✅ 关键词搜索抓取
- ✅ 断点续传
- ✅ 去重处理

### 5. 知识库（开发中）
- ✅ 自动创建文档
- ⚠️ 知识库权限需解决

### 6. 数据存储
- ✅ SQLite本地存储
- ✅ Excel导出
- ✅ 自动同步更新

## 🚀 快速开始

### 安装依赖

```bash
pip install requests openpyxl pandas
```

### 使用方法

```bash
# 单篇
python fetcher.py 35874661

# 批量（逗号分隔）
python fetcher.py 35874661,39406893,41752118

# 关键词搜索
python fetcher.py "AKK 肥胖"
python fetcher.py "AKK diabetes"
```

### 输出

```
akk_papers/
├── pdfs/              # PDF文件
├── papers.db          # SQLite数据库
└── akk_papers_20260308.xlsx  # Excel导出
```

## 📊 分类标签

| 分类 | 关键词 |
|------|--------|
| 代谢疾病 | obesity, diabetes, metabolic, 肥胖, 糖尿病 |
| 肠道疾病 | IBD, colitis, 肠炎, 结肠炎 |
| 癌症肿瘤 | cancer, tumor, PD-1, 免疫治疗 |
| 神经系统 | brain, Alzheimer, 神经, 认知 |
| 心血管 | cardiovascular, 高血压 |
| 免疫炎症 | immune, inflammation, 炎症 |
| 微生物组 | microbiome, probiotic, 益生菌 |

## 📁 项目结构

```
akk-paper-fetcher/
├── SKILL.md              # 技能文档
├── README.md             # 本文件
├── fetcher.py           # 主程序
├── pdf_downloader.py    # PDF下载
├── content_parser.py    # 内容解析
├── classifier.py        # 分类器
├── storage.py          # 数据存储
├── wiki_manager.py     # 知识库管理
└── config.py          # 配置
```

## 📝 使用示例

```python
from fetcher import AKKPaperFetcher

# 初始化
fetcher = AKKPaperFetcher("./output")

# 抓取单篇
result = await fetcher.fetch_paper("35874661")

# 批量抓取
results = await fetcher.fetch_batch(["35874661", "39406893"])

# 导出Excel
fetcher.export_excel("output.xlsx")

# 获取统计
stats = fetcher.get_stats()
```

## 🔧 配置

修改 `config.py`:

```python
OUTPUT_DIR = "./akk_papers"
FEISHU_APP_ID = "your_app_id"
FEISHU_APP_SECRET = "your_secret"
WIKI_SPACE_NAME = "AKK论文知识库"
```

## 📋 待完成

- [ ] PDF多源优化
- [ ] 图片提取保存
- [ ] 知识库权限问题
- [ ] 关键词搜索功能

## 📄 许可证

MIT License

## 👤 作者

AlexLaoBai (OpenClaw)
