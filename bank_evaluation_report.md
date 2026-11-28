# UCI Bank Marketing 数据质量扫描报告

**报告日期：** 2026-11-28<br>
**项目：** AI训练数据质量检查器<br>
**扫描方式：** 只读；调用方读取 CSV 文本并传入 `StringIO`

## 1. 项目目的

本报告记录 Bank Marketing 专用 B1–B6 数据质量规则在 UCI 公布的 `bank-full.csv` 固定快照上的适配检查结果。工作范围是验证字段结构、缺失表达、类别域、数值边界、特殊值和完全重复行规则，并由独立脚本复核主要统计。

这项工作验证的是公开数据集上的规则适配，不是银行生产数据验证，也不是模型效果或异常检测准确率评测。

## 2. 数据来源

- 数据集：UCI Machine Learning Repository，**Bank Marketing**，Dataset 222。
- 数据集元数据列出的作者：S. Moro、P. Rita、P. Cortez。
- 数据集 DOI：[`10.24432/C5K306`](https://doi.org/10.24432/C5K306)。
- 官方数据集页面：[UCI Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing)。
- 相关论文：Sérgio Moro、P. Cortez、P. Rita，*A data-driven approach to predict the success of bank telemarketing*，Decision Support Systems，2014。
- UCI 标注的许可：[`CC BY 4.0`](https://creativecommons.org/licenses/by/4.0/)，许可全文见 [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/legalcode)。
- 本地文件来自官方 `bank.zip` 中的 `bank-full.csv`；本报告只记录扫描结果，不重新分发数据文件。

## 3. 数据完整性

| 项目 | 核验结果 |
|---|---:|
| 本地文件 | `data/raw/uci_bank_marketing/bank-full.csv` |
| 版本 | UCI Dataset 222 官方压缩包中的 `bank-full.csv` 17 字段版本；本地快照由下列 SHA-256 唯一标识 |
| 文件大小 | 4,610,348 bytes |
| SHA-256（扫描前） | `d1513ec63b385506f7cfce9f2c5caa9fe99e7ba4e8c3fa264b3aaf0f849ed32d` |
| SHA-256（扫描后及独立复核后） | 与扫描前一致 |
| 数据记录数 | 45,211 |
| CSV 字段数 | 17（含目标字段 `y`） |
| 分隔符 | 分号（`;`） |
| 表头 | 与冻结的 17 字段及顺序一致 |
| 行宽 | 45,211 条数据行均为 17 列 |

## 4. 检查环境

- Python：3.12.14。
- 检查器：`bank_quality_checker.py`，公开入口 `run_bank_quality_checks(source)`；本次由调用方只读读取 UTF-8 文本，再以 `StringIO` 传入。
- 合成专项测试：`tests/test_bank_quality.py`，T01–T43 全部通过（43 passed，0 failed）。
- 语句覆盖率：146/146 statements，0 missed，100%。覆盖率表示这些测试执行过全部语句，不代表所有输入组合均已验证。
- 完整项目回归：106 passed，0 failed（2026-11-28）。
- 独立复核：使用 Python 标准库 `csv`、`hashlib`、`collections.Counter` 和 `decimal.Decimal`；没有调用生产检查器。

## 5. B1–B6 规则及判定边界

| 规则 | 检查内容 | 判定边界 |
|---|---|---|
| B1 字段结构 | 必需字段、重复或额外字段、字段顺序、行宽、快照记录数 | 固定快照为 45,211 条；记录数差异单独报告为版本差异候选，不据此自动判定内容错误。 |
| B2 缺失表达 | 原始空单元格、解析为空值的单元格、纯空白单元格 | 原始空单元格和解析空值分别记录；纯空白为候选。字面值 `unknown` 不作缺失处理。 |
| B3 类别域 | Bank Marketing 类别字段的观测值是否落在固定类别域 | 未列类别候选与来源定义冲突分开记录；来源冲突不计为确定非法类别。`y` 只检查类别取值，不作为异常标签。 |
| B4 数值 | `age`、`balance`、`day`、`duration`、`campaign`、`previous` 的数值解析、整数性和已定义边界 | `day` 为 1–31，`duration` ≥ 0，`campaign` ≥ 1，`previous` ≥ 0；不为没有依据的字段臆造上限。负余额允许。 |
| B5 特殊值 | `pdays` 特殊值及 `unknown` 计数 | `pdays=-1` 是合法哨兵值；其他非负整数可接受。负余额不属于 B5 异常。按字段统计 `job`、`education`、`contact`、`poutcome` 中的 `unknown`。 |
| B6 完全重复行 | 以完整 17 列元组识别完全相同行并定位组内各记录 | 报告每个重复组的所有成员，不自动删除或修改记录；没有客户唯一标识，无法据此判断同一客户的多次联系是否重复。 |

## 6. 扫描结果

| 规则 | Checked | Passed | Issues |
|---|---:|---:|---:|
| B1 | 45,246 | 45,246 | 0 |
| B2 | 768,587 | 768,587 | 0 |
| B3 | 452,110 | 452,110 | 0 |
| B4 | 271,266 | 271,266 | 0 |
| B5 | 97,335 | 97,335 | 0 |
| B6 | 45,211 | 45,211 | 0 |

六项规则共报告 0 个 issue；`confirmed`、`candidate` 和 `source_conflict` 分类均为 0，因此没有异常样例。`checked` 是各规则按实现定义的检查计数；尤其 B1 的 45,246 是检查器的组合计数，不是数据记录数。数据记录数为 45,211。

### 缺失值与空白

17 个字段的原始空单元格、解析空值和纯空白单元格均为 0。`unknown` 按类别值保留，见第 7 节。

### B3 类别异常

未列类别候选：0；来源定义冲突：0。两类计数分开核对，没有把来源冲突并入确定非法类别。

### B6 完全重复行

重复组：0；涉及记录：0；多余重复记录：0；记录位置和样例：无。

## 7. 类别分布

以下频数由 CSV 原始值统计；`y` 作为数据集目标字段展示，不解释为质量标签。

| 字段 | 观测值频数 |
|---|---|
| `job` | admin. 5,171；blue-collar 9,732；entrepreneur 1,487；housemaid 1,240；management 9,458；retired 2,264；self-employed 1,579；services 4,154；student 938；technician 7,597；unemployed 1,303；unknown 288 |
| `marital` | divorced 5,207；married 27,214；single 12,790 |
| `education` | primary 6,851；secondary 23,202；tertiary 13,301；unknown 1,857 |
| `default` | no 44,396；yes 815 |
| `housing` | no 20,081；yes 25,130 |
| `loan` | no 37,967；yes 7,244 |
| `contact` | cellular 29,285；telephone 2,906；unknown 13,020 |
| `month` | apr 2,932；aug 6,247；dec 214；feb 2,649；jan 1,403；jul 6,895；jun 5,341；mar 477；may 13,766；nov 3,970；oct 738；sep 579 |
| `poutcome` | failure 4,901；other 1,840；success 1,511；unknown 36,959 |
| `y` | no 39,922；yes 5,289 |

四个 `unknown` 字段的计数分别为：`job` 288、`education` 1,857、`contact` 13,020、`poutcome` 36,959。它们是已记录的类别值，不是空值。

## 8. 数值统计

| 字段 | 最小值 | 最大值 | 独立复核的边界统计 | 解释 |
|---|---:|---:|---:|---|
| `age` | 18 | 95 | 非整数 0 | 未设置来源未支持的年龄上限。 |
| `balance` | -8,019 | 102,127 | 负值 3,766 | 负余额允许，不作为异常。 |
| `day` | 1 | 31 | 超出 1–31 为 0 | 符合日字段规则。 |
| `duration` | 0 | 4,918 | 负值 0 | 符合非负边界。 |
| `campaign` | 1 | 63 | 非正值 0 | 符合下界。 |
| `pdays` | -1 | 871 | `-1` 为 36,954；小于 `-1` 为 0；非整数 0 | `-1` 是合法特殊值。 |
| `previous` | 0 | 275 | 负值 0 | 符合非负边界。 |

## 9. 独立核验

独立程序不调用 `bank_quality_checker.py`，直接用 Python 标准库重新读取 CSV 并统计。

| 项目 | 独立结果 | 与扫描结果比较 |
|---|---|---|
| SHA-256 前后 | 均为 `d1513ec63b385506f7cfce9f2c5caa9fe99e7ba4e8c3fa264b3aaf0f849ed32d` | MATCH |
| 文件大小、记录数、字段数、表头、行宽 | 4,610,348 bytes；45,211 条；17 列；顺序一致；每行 17 列 | MATCH |
| 各字段空值及纯空白计数 | 全为 0 | MATCH |
| 全部类别频数及 `y` 的 yes/no 频数 | 与扫描统计逐字段、逐类别一致 | MATCH |
| 四个 `unknown` 字段与 `pdays=-1` | 288、1,857、13,020、36,959；36,954 | MATCH |
| 类别未列值、来源冲突 | 均为 0 | MATCH |
| 数值边界问题 | 年龄非整数、day 越界、duration 负数、campaign 非正、pdays 小于 -1/非整数、previous 负数均为 0 | MATCH |
| 完全重复行 | 重复组 0、涉及记录 0、多余重复记录 0 | MATCH |

逐项比较结果：MISMATCH 为 0。独立核验还给出了第 8 节的最小值、最大值和负余额数量；这些描述值不改变规则判定。

## 10. 结果解释

在这份固定公开快照上，B1–B6 没有报告异常。这个结论只描述指定文件在当前规则下的扫描结果。它不表示数据不存在其他未纳入规则的问题，也不表示规则能识别所有潜在问题。

负余额、`unknown` 和 `pdays=-1` 均按预先定义的合法语义保留。目标字段 `y` 只作类别分布统计，不是质量异常的人工标签。

## 11. 局限性

1. 数据来自公开历史营销活动，不代表企业当前生产数据或其他业务场景。
2. 文件没有客户唯一标识；完全相同行统计不能识别同一客户的不同联系，也不能判断跨行重复联系是否业务上冗余。
3. `unknown` 是类别值，不等于真正缺失；`pdays=-1` 是特殊哨兵值；负余额是允许值。
4. `y` 是营销目标变量，不是独立人工标注的质量异常标签；本报告没有评估模型准确率、召回率或业务效果。
5. 100% 语句覆盖率仅说明这 43 项合成测试执行覆盖了检查器的语句，不证明逻辑对所有输入都正确。
6. 零异常只意味着本次 B1–B6 未报告问题，不等于所有潜在数据质量问题都已排除。

## 12. 许可与署名

数据集引用：Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing* [Dataset]. UCI Machine Learning Repository. [https://doi.org/10.24432/C5K306](https://doi.org/10.24432/C5K306)。UCI 页面标注许可为 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。

**来源：** [UCI Machine Learning Repository — Bank Marketing, Dataset 222](https://archive.ics.uci.edu/dataset/222/bank+marketing)。<br>
**许可：** [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/legalcode)。<br>
CC BY 4.0 要求提供适当署名、许可链接并说明是否有修改；署名方式不得暗示 UCI 认可本项目。<br>
**修改说明：** 原始 CSV 未修改、筛选或清洗；本项目仅对本地副本进行只读质量扫描，并撰写本报告。数据集由上述作者提供，归属原数据来源；本项目报告不表示 UCI 对本项目作出认可。
