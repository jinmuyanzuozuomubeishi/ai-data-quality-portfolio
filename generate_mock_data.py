import random
from pathlib import Path

import pandas as pd


def generate_data():
    rng = random.Random(42)
    rows = []

    # 1. 正常通过：60条
    for i in range(60):
        rows.append({
            "sample_id": f"P{i + 1:03d}",
            "error_type": "无明显错误",
            "severity": "轻微",
            "decision": "通过",
        })

    # 2. 正常退回：20条
    for i in range(20):
        rows.append({
            "sample_id": f"R{i + 1:03d}",
            "error_type": "事实错误",
            "severity": "严重",
            "decision": "退回",
        })

    # 3. 重复冲突：5对，共10条
    for i in range(5):
        sample_id = f"C{i + 1:03d}"

        rows.append({
            "sample_id": sample_id,
            "error_type": "事实错误",
            "severity": "严重",
            "decision": "通过",
        })

        rows.append({
            "sample_id": sample_id,
            "error_type": "事实错误",
            "severity": "严重",
            "decision": "退回",
        })

    # 4. 非法判定：5条
    for i in range(5):
        rows.append({
            "sample_id": f"I{i + 1:03d}",
            "error_type": "事实错误",
            "severity": "严重",
            "decision": "合格",
        })

    # 5. 缺失 sample_id：5条，避免完全重复
    missing_id_records = [
        ("无明显错误", "轻微"),
        ("事实错误", "严重"),
        ("逻辑错误", "中等"),
        ("格式错误", "轻微"),
        ("信息缺失", "中等"),
    ]

    for error_type, severity in missing_id_records:
        rows.append({
            "sample_id": None,
            "error_type": error_type,
            "severity": severity,
            "decision": "通过",
        })

    # 使用固定随机种子打乱数据顺序
    rng.shuffle(rows)
    df = pd.DataFrame(rows)

    # 校验总记录数、缺失 ID、决策分布和冲突样本数
    assert len(df) == 100, f"记录数量错误：{len(df)}"
    assert df["sample_id"].isna().sum() == 5
    assert (df["decision"] == "通过").sum() == 70
    assert (df["decision"] == "退回").sum() == 25
    assert (df["decision"] == "合格").sum() == 5

    conflicts = (
        df.groupby("sample_id", dropna=True)["decision"]
        .nunique()
    )
    conflict_count = int((conflicts > 1).sum())
    assert conflict_count == 5

    # 使用独立文件名，且不覆盖已有文件
    output_path = Path(__file__).with_name("扩展模拟数据_100条_v3.csv")
    if output_path.exists():
        raise FileExistsError(
            f"文件已存在，为防止覆盖而停止：{output_path}"
        )

    df.to_csv(output_path, index=False, encoding="utf-8-sig")

    print("总记录数量：", len(df))
    print("通过数量：", int((df["decision"] == "通过").sum()))
    print("退回数量：", int((df["decision"] == "退回").sum()))
    print("非法判定数量：", int((df["decision"] == "合格").sum()))
    print("缺失 sample_id 数量：", int(df["sample_id"].isna().sum()))
    print("冲突样本数量：", conflict_count)
    print("生成文件：", output_path.name)


if __name__ == "__main__":
    generate_data()
