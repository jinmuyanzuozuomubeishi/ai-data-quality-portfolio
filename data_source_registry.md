# 数据来源登记表

登记日期：2026-11-28<br>
状态：已登记并在本地保存 SQuAD 2.0 开发集及 UCI Bank Marketing 数据文件；本登记记录本地文件位置和既有完整性核验值。原始公开数据默认不提交到公开代码仓库。

## 数据集登记

### SQuAD 2.0

| 项目 | 记录 |
|---|---|
| 数据集 | Stanford Question Answering Dataset（SQuAD）2.0 |
| 发布方 / 作者 | Stanford SQuAD 项目；论文作者 Pranav Rajpurkar、Robin Jia、Percy Liang |
| 官方主页 | https://rajpurkar.github.io/SQuAD-explorer/ |
| 官方版本 | v2.0（元数据版本号 2.0.0） |
| 本项目使用文件 | 开发集 `dev-v2.0.json`；训练集未下载、未使用 |
| 本地路径 | `data/raw/squad_v2/dev-v2.0.json` |
| 文件大小 | 4,370,528 bytes |
| 本地文件 SHA-256 | `80a5225e94905956a6446d296ca1093975c4d3b3260f1d6c8f68bc2ab77182d8` |
| 许可 | CC BY-SA 4.0（官方数据集主页明确标注） |
| 许可全文 | https://creativecommons.org/licenses/by-sa/4.0/legalcode |
| 许可摘要 | 可复制、分享、改编并用于商业目的；分享时须适当署名、链接许可并说明修改；分发改编材料时须遵守 ShareAlike 条件。不得暗示发布方认可使用者或其用途。 |
| 本项目使用范围 | 使用 v2.0 开发集进行 SQuAD 结构与标注一致性规则（R1–R5）检查；不把数据集原有字段当作本项目四类业务异常的独立人工金标准。 |
| 固定版本 / 可复现性 | 固定为官方 SQuAD v2.0；HF 元数据镜像 revision：`fa4841721584174c3d4bdbc9c6366a32dc7f4bdf`。该镜像用于固定版本及哈希基准，官方 Stanford 文件仍为首选来源。 |
| 数据规模 | 开发集：11,873 个问题，4,370,528 bytes。上游元数据另列训练集 130,319 个问题、42,123,633 bytes；训练集不在本地使用范围内。 |
| 发布文件 SHA-256 基准 | 固定 HF 元数据 revision 中的训练集基准：`68dcfbb971bd3e96d5b46c7177b16c1a4e7d4bdef19fb204502738552dede002`；开发集基准与本地记录值一致。 |
| 原始与加工数据关系 | 本地保存官方开发集文件；报告记录该快照的扫描结果。原始文件未由项目修改、筛选或清洗。 |
| 许可边界备注 | 官方页面声明该数据集按 CC BY-SA 4.0 分发。页面未逐条说明所有上游文本的权利链；公开再分发前仍须保留来源信息并检查具体内容及上游条件。 |

### UCI Bank Marketing

| 项目 | 记录 |
|---|---|
| 数据集 | UCI Machine Learning Repository，Bank Marketing，Dataset 222 |
| 作者 | S. Moro、P. Rita、P. Cortez（2014） |
| 官方数据集页面 | https://archive.ics.uci.edu/dataset/222/bank+marketing |
| DOI | https://doi.org/10.24432/C5K306 |
| 许可 | UCI 页面标注 CC BY 4.0；许可全文：https://creativecommons.org/licenses/by/4.0/legalcode |
| 本地压缩包 | `data/raw/uci_bank_marketing/bank.zip`，579,043 bytes |
| 本地使用文件 | `data/raw/uci_bank_marketing/bank-full.csv`，4,610,348 bytes |
| CSV SHA-256 | `d1513ec63b385506f7cfce9f2c5caa9fe99e7ba4e8c3fa264b3aaf0f849ed32d` |
| 数据版本 | UCI Dataset 222 官方压缩包中的 `bank-full.csv`；45,211 条记录、17 个字段，以本地 CSV 的 SHA-256 标识固定快照。 |
| 原始与加工数据关系 | `bank-full.csv` 来自本地官方 `bank.zip`；项目对 CSV 执行只读 B1–B6 质量检查，未覆盖或改写原始文件。 |
| 许可边界备注 | 使用和再分发时按 CC BY 4.0 提供适当署名、许可链接并说明修改；不得暗示数据发布方认可本项目。 |

## 数据管理与许可边界

- SQuAD 和 UCI 原始公开数据保存在 `data/raw/`，默认不提交到公开代码仓库。
- 原始公开数据与项目生成的合成样例、评测标签和报告分开管理；合成标签的来源与判定原则见 `evaluation_plan.md`。
- 数据集许可只适用于相应数据集及其许可范围，不代表本项目代码采用相同许可。本项目代码许可证尚未确定。
- 文件大小和 SHA-256 用于标识已登记的本地快照；重新获取文件后，应重新计算并与登记值核对。

## 核验来源

1. 官方 SQuAD 项目主页：版本、官方文件入口、CC BY-SA 4.0 声明及隐藏测试集说明。<br>
   https://rajpurkar.github.io/SQuAD-explorer/
2. Creative Commons 官方许可全文：<br>
   https://creativecommons.org/licenses/by-sa/4.0/legalcode
3. Hugging Face 固定 revision 的 SQuAD 元数据（版本、记录数、文件大小和 SHA-256 基准）：<br>
   https://huggingface.co/datasets/rajpurkar/squad_v2/blob/fa4841721584174c3d4bdbc9c6366a32dc7f4bdf/dataset_infos.json
4. UCI Machine Learning Repository，Bank Marketing，Dataset 222：<br>
   https://archive.ics.uci.edu/dataset/222/bank+marketing
5. UCI Bank Marketing 数据集 DOI：<br>
   https://doi.org/10.24432/C5K306
6. Creative Commons Attribution 4.0 International：<br>
   https://creativecommons.org/licenses/by/4.0/legalcode

## 署名记录草案

**SQuAD 2.0：** Dataset: SQuAD 2.0, by Pranav Rajpurkar, Robin Jia, and Percy Liang. Source: https://rajpurkar.github.io/SQuAD-explorer/. Licensed under CC BY-SA 4.0: https://creativecommons.org/licenses/by-sa/4.0/. Changes, if any: [describe extraction or transformation].

**Bank Marketing：** Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5K306. Licensed under CC BY 4.0: https://creativecommons.org/licenses/by/4.0/. Changes: the original CSV was not modified; this project performed read-only quality checks and prepared reports.

> 这是来源与许可登记，不构成对所有上游材料权利状态的独立法律判定。
