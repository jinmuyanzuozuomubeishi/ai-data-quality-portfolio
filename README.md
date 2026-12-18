# Python 数据质量检查与规则评测项目

> 使用 Python 对业务 CSV、SQuAD JSON 和 UCI Bank Marketing CSV 进行规则化质量检查，并用合成样例验证规则边界。

## 材料科学大模型回答评测

**[三轮匿名盲评与评分一致性](https://jinmuyanzuozuomubeishi.github.io/ai-data-quality-portfolio/materials-review/blind.html)**　4 个作答入口、96 条回答、4 位模型评审。主结果排除同厂商评分，可查看逐条分歧及 Cohen’s κ。复用上一版跨厂商 32 条，新增 64 条。

**[跨厂商材料测验 · 对照 32 条真实回答](https://jinmuyanzuozuomubeishi.github.io/ai-data-quality-portfolio/materials-review/cross.html)**　DeepSeek、千问、豆包网页端与 GPT-6.3 Astra CLI 各完成 8 题。分开检查数值与论证。首版两批共 20 个题号、68 条实测回答，题目不同，分批呈现。

**[在线对比三款模型的 36 条真实回答](https://jinmuyanzuozuomubeishi.github.io/ai-data-quality-portfolio/materials-review/comparison.html)** · [原始输出](materials-review/raw/)

GPT-6.1 Terra、GPT-6.2 Sol 和 GPT-6.3 Astra 分别完成两轮同题阅读与计算。事实均吻合，推导完整性存在一处差异。结果只描述本次给定证据下的表现。

[下载离线网页](materials-review/index.html) · [演示与评测方法](materials-review/README.md)。依据两篇结构色论文建立 6 道题，支持导入模型回答、对照文献改判和导出修订历史。12 条示范记录仅用于展示流程。

## 项目简介

本项目包含三个数据质检模块、自动化测试，以及对公开数据集开展的规则适配验证。检查范围包括字段结构、缺失表达、类别取值、数值边界、标注一致性和重复记录。

项目没有训练机器学习或大语言模型，原有数据质检模块只检查规则，新增材料专题单独评审模型回答。公开数据扫描无异常只表示指定文件在列明规则下未触发问题，不代表真实企业数据质量或业务泛化能力。

## 补充演示：多表合并与材料 AI 回答核查

[`demos/2026-12-16-synthetic-data-quality/`](demos/2026-12-16-synthetic-data-quality/) 包含两项**合成演示，均非客户交付**：三张异构线索表的合并质检（17 行输入、12 行主表、重复/冲突/缺失清单和行数对账），以及 6 条材料科学 AI 回答事实核查样例。目录内提供 Python 脚本、合成输入数据和对应输出；详见该目录 README。

## 核心功能

- **业务 CSV 质检**：检查非法判定、缺失样本 ID、重复样本 ID、判定冲突。综合函数 `detect_multiple_abnormalities(df)` 用于标记同时存在非法判定和判定冲突的记录，不代表汇总全部异常类型。
- **SQuAD 2.0 JSON（R1–R5）**：检查问题 ID 唯一性、必需字段、不可回答标记与答案的一致性、答案位置边界、答案文本与上下文的精确匹配。
- **Bank Marketing CSV（B1–B6）**：检查表结构、缺失表达、类别域、数值边界、特殊值及完全重复行。
- **可追溯验证**：记录来源、固定版本、文件大小与 SHA-256，并以独立脚本复核公开数据统计。
- **合成评测**：用 pytest 检查正常输入、规则边界和异常输入结构。

## 项目结构

~~~text
.
├── 1.py
├── generate_mock_data.py
├── quality_checker.py
├── squad_quality_checker.py
├── bank_quality_checker.py
├── tests/
│   ├── test_quality.py
│   ├── test_evaluation_edges.py
│   ├── test_squad_quality.py
│   └── test_bank_quality.py
├── .github/workflows/ci.yml
├── evaluation_plan.md
├── data_source_registry.md
├── squad_evaluation_report.md
├── bank_evaluation_report.md
└── requirements.txt
~~~

`1.py` 保留原始业务 CSV 流程，`generate_mock_data.py` 用于生成模拟数据。原始公开数据文件默认保留在本地，不列入仓库结构。

## 系统接口

- `quality_checker.py`：`detect_invalid_decisions(df)`、`detect_missing_sample_ids(df)`、`detect_duplicate_samples(df)`、`detect_decision_conflicts(df)`。综合函数 `detect_multiple_abnormalities(df)` 汇总异常，不代表第五类独立异常。
- `squad_quality_checker.py`：`run_squad_quality_checks(data)`，接收已解析的 JSON 数据对象。
- `bank_quality_checker.py`：`run_bank_quality_checks(source)`，接收 CSV 文本或 `StringIO`；调用方负责读取文件内容后传入。

## 技术栈

- Python 3.12
- pandas 3.1.1、NumPy 2.5.5
- pytest 9.2.0、pytest-cov 7.1.0
- Python 标准库：csv、json、hashlib、collections、decimal、io

完整依赖版本见 `requirements.txt`。

## 数据来源与许可

- **SQuAD 2.0 开发集**：来自 [Stanford SQuAD 项目](https://rajpurkar.github.io/SQuAD-explorer/)，本项目验证官方 v2.0 开发集 `dev-v2.0.json`。数据集按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 分发。再分发时须按许可要求署名、链接许可、说明修改，并遵循相同方式共享条件。
- **Bank Marketing**：来自 UCI Machine Learning Repository [Dataset 222](https://archive.ics.uci.edu/dataset/222/bank%2Bmarketing)，引用 DOI [10.24432/C5K306](https://doi.org/10.24432/C5K306)，数据集许可为 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
- **合成盲测标签**：按预先设计的场景和规则制定，含 AI 辅助，不是外部真人独立标注的金标准，也不构成严格双盲评测。
- 原始公开数据默认不提交到代码仓库。使用者应从官方来源获取数据，并核对版本、许可和 SHA-256。数据集许可不等于项目代码许可；本项目代码许可尚未确定。

## 测试与覆盖率

- Bank 专项：43 项通过，146/146 statements，语句覆盖率 100%。
- SQuAD 专项：34 项通过，语句覆盖率 97%（Task 412 修改 R2 前的 SQuAD 专项运行记录；本次未重新测量覆盖率）。
- 完整项目回归：106 项通过，0 项失败（2026-11-28）。
- CI 已配置在 push 和 pull request 时运行 `tests/`。当前 CI 覆盖率目标为 `quality_checker`；Bank 与 SQuAD 的覆盖率来自各自专项测试运行。
- 语句覆盖率表示测试执行过相应语句，不代表所有逻辑和输入组合均已验证。

安装依赖并运行全套测试：

~~~powershell
python -m pip install -r requirements.txt
python -m pytest tests/ -v -p no:cacheprovider
~~~

## 公开数据验证结果

- **SQuAD 2.0 开发集**：35 篇文章、11,873 个问题、20,302 条答案记录。R1–R5 在该固定文件上均为 0 issues。各规则的 checked 统计单位不同，不能相加作为数据集总记录数。
- **Bank Marketing**：45,211 条记录、17 个字段。B1–B6 在该固定文件上均为 0 issues；`unknown`、`pdays=-1` 和负余额均依照规则中的数据语义处理。
- 以上结论仅适用于指定公开快照与所列规则，不是独立人工金标准评测或生产数据质量准确率。

规则、版本、详细统计与限制见 `squad_evaluation_report.md` 和 `bank_evaluation_report.md`。当前数据来源、版本、许可及本地快照校验信息见 `data_source_registry.md`；后续数据版本变更时应同步更新登记记录。

## 局限与后续计划

目前验证基于合成样例和两份公开数据快照，尚未使用经授权的企业数据验证。公开数据中的零异常只表示本项目已实现的规则未报告问题。缺少客户唯一标识也限制了对同一客户多次联系的判断。

后续计划（尚未实现）：持续维护数据来源登记表、原始数据忽略规则及公开数据快照的版本和哈希记录；在明确授权、来源和独立标签的前提下增加业务样本验证；评估文本相似度、Excel 报告或可视化需求。
