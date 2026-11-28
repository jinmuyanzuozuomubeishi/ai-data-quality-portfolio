# SQuAD 2.0 开发集结构与标注质量扫描报告

扫描日期：2026-11-27

## 数据来源与完整性

- 数据集：Stanford Question Answering Dataset（SQuAD）2.0。
- 本次文件：官方开发集 `dev-v2.0.json`，数据版本 `v2.0`。
- 官方来源：[SQuAD 项目主页](https://rajpurkar.github.io/SQuAD-explorer/)。官方主页说明数据集按 CC BY-SA 4.0 分发；使用或分享时须遵守[CC BY-SA 4.0 许可证](https://creativecommons.org/licenses/by-sa/4.0/legalcode)，包括署名、提供许可证链接、说明修改，并在分发改编材料时遵守 ShareAlike 条件。
- 下载地址：<https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json>
- 文件大小：4,370,528 bytes。
- SHA-256：`80a5225e94905956a6446d296ca1093975c4d3b3260f1d6c8f68bc2ab77182d8`；扫描前重新计算并与登记基准一致。
- 固定版本元数据参考：[Hugging Face 固定 revision](https://huggingface.co/datasets/rajpurkar/squad_v2/blob/fa4841721584174c3d4bdbc9c6366a32dc7f4bdf/dataset_infos.json)。该 revision 用于固定版本及哈希基准；许可证依据仍以 Stanford 官方主页为准。

## 检查环境与规则

- Python：3.12.14。
- 检查模块：`squad_quality_checker.py`。
- SQuAD 专项测试：34 项通过，0 项失败。
- 完整项目回归测试：106 项通过，0 项失败（2026-11-28）；此为全项目数量，不是 SQuAD 专项数量。
- 语句覆盖率：97%（Task 412 修改 R2 前的 SQuAD 专项运行记录；本次未重新测量覆盖率，不代表新增检查后的覆盖率）。
- 规则：R1 问题 ID 唯一性；R2 必需字段完整性；R3 `is_impossible` 与 `answers` 一致性；R4 答案位置边界；R5 答案文本与 `context` 精确匹配。
- R2 要求 root `version` 和 article `title` 均为非空字符串；缺失、类型错误和空值分别沿用 `missing_field`、`invalid_field_type` 和 `empty_field` 分类。

## 完整扫描结果

| 规则 | checked | passed | issue_count |
|---|---:|---:|---:|
| R1：问题 ID 唯一性 | 11,873 | 11,873 | 0 |
| R2：必需字段完整性 | 90,576 | 90,576 | 0 |
| R3：答案逻辑一致性 | 11,873 | 11,873 | 0 |
| R4：答案位置边界 | 20,302 | 20,302 | 0 |
| R5：答案文本精确匹配 | 20,302 | 20,302 | 0 |

- 数据版本：`v2.0`。
- 文章数：35。
- 问题数：11,873。
- 答案记录数：20,302。
- 总异常数：0；异常示例：无。

各规则的 `checked` 统计单位不同：R2 按字段检查计数，R4 和 R5 按答案记录计数；这些分母不可相加作为数据集记录总数。R2 相比旧规则的 90,540 次增加 36 次，来源为 1 次 root `version` 检查和 35 次 article `title` 检查。`is_impossible=True` 的问题是数据集有意设计的不可回答样本；其空 `answers` 列表按规则视为正常。

## 结果解释与限制

本次扫描表明，SQuAD 2.0 开发集在 R1–R5 这五项结构与标注一致性检查下未发现异常。该结果只描述本数据集和本次规则扫描。

SQuAD 是公开问答数据集，不是企业生产日志或企业业务质检数据。本次不是原项目四类业务异常评测，也没有进行独立人工标注评测。零异常不能证明检查器具备企业业务泛化能力，也不能替代独立金标准、人工复核或真实业务验证。
