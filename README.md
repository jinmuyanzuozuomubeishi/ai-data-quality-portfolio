![AI Data Quality Tests](https://github.com/jinmuyanzuozuomubeishi/ai-data-quality-portfolio/actions/workflows/ci.yml/badge.svg)

# 基于Python的AI训练数据自动质检系统

## 项目简介

本项目使用Python和Pandas开发，用于对AI训练数据进行自动化质量检查。

系统支持数据完整性检查、重复样本检测、非法数据识别、质检结果冲突检测和人工复核清单导出，帮助提高训练数据质量管理效率。

## 技术栈

- Python 3.12
- Pandas 3.1.1
- NumPy 2.5.5
- CSV 数据处理
- PowerShell
## 核心功能

1. CSV训练数据读取与分析
2. 数据缺失值检测
3. 重复样本识别与统计
4. 非法质检结果检测
5. 重复样本质检冲突识别
6. 自动标记待人工复核记录
7. 数据质量指标统计
8. 自动导出完整质检结果
9. 自动导出人工复核清单

## 运行方式

### 1. 进入项目目录

```powershell
cd D:\tools\自动统计错误率
```

### 2. 运行程序

```powershell
.\.venv\Scripts\python.exe .\1.py
```

### 3. 查看输出文件

程序运行后，在项目目录中查看：

- 质检结果.csv
- 人工复核清单.csv


## 测试案例

> 注意：本项目使用模拟质检数据进行功能演示和自动化测试，
> 不包含真实用户数据或商业业务数据。

### 测试数据

| 样本ID | 质检结果 | 预期处理 |
|---|---|---|
| d | 退回 | 待人工复核 |
| e | 通过 | 正常 |
| d | 通过 | 待人工复核 |

### 测试结果

- 原始记录数量：3
- 冲突样本数量：1
- 待人工复核记录数量：2
- 排除冲突后的有效样本数量：1
- 排除冲突后的通过率：100%
- 可参与最终统计的数据比例：33.33%

## 自动化测试

项目使用 pytest 和 pytest-cov 进行自动化测试。

### 测试结果

- 自动化测试数量：24项
- 测试通过数量：24项
- 测试失败数量：0
- 代码语句覆盖率：100%
- 未覆盖语句：0

### 运行测试

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_quality.py -v
```

### 查看代码覆盖率

```powershell
.\.venv\Scripts\python.exe -m pytest --cov=quality_checker --cov-report=term-missing tests/
```

## 当前局限性与后续改进

1. 当前使用模拟质检数据进行功能验证，尚未经过大规模真实业务数据测试。
2. 当前通过样本ID识别重复记录，暂未实现复杂文本相似度去重。
3. 当前冲突记录需要人工复核，尚未实现自动仲裁。
4. 当前质量报告主要通过终端输出，后续可以增加Excel报告和可视化仪表盘。
