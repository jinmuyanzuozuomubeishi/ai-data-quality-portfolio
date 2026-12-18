# 材料科学回答评测 · 结构色

**[跨厂商材料测验 · 对照 32 条真实回答](https://jinmuyanzuozuomubeishi.github.io/ai-data-quality-portfolio/materials-review/cross.html)**　DeepSeek、千问、豆包网页端与 GPT-6.3 Astra CLI 各完成 8 题。分开检查数值与论证。两批共 20 个题号、68 条实测回答，题目不同，分批呈现。

**[三轮匿名盲评与评分一致性](https://jinmuyanzuozuomubeishi.github.io/ai-data-quality-portfolio/materials-review/blind.html)**　4 个作答入口、96 条回答、4 位模型评审。主结果排除同厂商评分，可查看逐条分歧及 Cohen’s κ。复用上一版跨厂商 32 条，新增 64 条。

## 追加测验 Q13–20

[题单](cross.txt) · [发题前制定的判据](rubric.md) · [网页原答数组](web-replies.json) · [CLI 原答](astra-cross.json)

2026-12-17 使用三个产品的网页新对话与 GPT-6.3 Astra CLI medium，要求不检索。网页后台版本、路由及检索状态不可核实。DeepSeek 首次多行录入被拆分，弃用该会话，新建会话提交完整题单。三个网页均核对了去空白后的题干。保留可见数组中的回答文字，不收录后续推荐、界面、账号与会话信息。每个入口仅一次有效采样。第 13–16 题借用两篇论文的端点，其余为自拟情境，假设均不作为真实实验数据。

数值按所求量评分，如 Q15 对相对变化而非原始比值算误差。正确列式但算错可获得论证分，矛盾的解释会扣论证分。评分由 Codex 完成，模型身份可见，未做独立盲审。单轮结果不支持产品排名。运行 python cross_build.py 校验摘要并重建页面，使用 Python 3.11 或更高版本。分数来自逐题评语，脚本只负责校验和汇总。

[在线实测对比](https://jinmuyanzuozuomubeishi.github.io/ai-data-quality-portfolio/materials-review/comparison.html) · [工作台](https://jinmuyanzuozuomubeishi.github.io/ai-data-quality-portfolio/materials-review/)

## 2026-12-17 独立实测

三款 OpenAI 模型各跑两次独立临时会话。第一轮 [8 题](prompt.txt) 全部吻合，随后追加 [4 题](challenge.txt)。输入相同的论文转述，禁用外部查找的指令写在题首，日志未见工具调用。未指定温度或随机种子。以 CLI 返回的模型标识记录，每轮只有一次采样。

| 模型 | 基础事实 | 追加题事实 | 追加题推导完整 |
| --- | --- | --- | --- |
| gpt-6.1-terra | 8/8 | 4/4 | 3/4 |
| gpt-6.2-sol | 8/8 | 4/4 | 4/4 |
| gpt-6.3-astra | 8/8 | 4/4 | 4/4 |

评分由 Codex 在看过输出后给出。各题数值、方向、单位及适用范围须与复核依据一致。第 9–12 题另要求给出关键关系或代入式。Terra 第 12 题未写频率换算关系，事实仍通过。样本有限，同厂商、非盲、无重复试验，不推断模型总体优劣。

原答在 [raw](raw/) 中，hard- 前缀为追加题。CLI 0.178.0-alpha.5 的运行方式如下，在空目录执行，替换模型和题单路径，每次使用新的输出文件。

~~~powershell
Get-Content -Raw -Encoding utf8 <题单路径> | codex exec --ephemeral --ignore-user-config --skip-git-repo-check -s read-only -m <模型标识> -c model_reasoning_effort=medium -o <输出路径> -
~~~

本目录执行 python build_report.py 校验冻结回答的 SHA-256 并重建 comparison.html。脚本汇总固定评审结论，不对新模型自动评分。新回答需要重新复核。以下工作台使用单独的六题教学集。

## 自由复核工作台

双击 index.html 即可离线演示。查看原文需要联网。数据保存在当前浏览器，页面没有调用外部模型。

## 一分钟演示

1. 选 M1B。数字匹配，但从 356 nm 到 658 nm 是红移。对照图 2，将方向写反判为事实矛盾。
2. 选 M3B。100 次循环的结果不能证明一万次表现。判证据不足，并保留已验证条件。
3. 下载题单，将相同题单交给待评模型。记录模型版本、日期及是否能访问全文。将原始返回的 JSON 数组存为 UTF-8 文件，点击批量导入。也可逐条录入。
4. 新回答一律待复核。对照原文填写理由再保存。来源筛选选自行录入，导出当前筛选的 CSV，包含原始回答、DOI、图号或摘要、理由和修改历史。换电脑或浏览器前先导出。CSV 用于分析归档，不能直接导回页面。

## 实验边界

[褶皱光栅](https://doi.org/10.3390/gels12050356) 对应第 1、4、5 题。[光子弹性体](https://doi.org/10.3390/polym15122635) 对应第 2、3、6 题。证据为中文转述。模型示范由 Codex 在看到证据后生成，构造反例用于检验流程。两类均不应进入外部模型独立评测。预检仅做数字和关键词提示，复核人负责语义判定。六题样本有限，比较时应统一题目和文献访问条件，待复核记录单列。

## 简历描述

基于两篇结构色原始研究设计 6 道文献核查题，使用 Codex 辅助开发离线评测工具，支持模型回答批量导入、数值与方向预检、文献对照复核、判定修订追踪和 CSV 导出。
