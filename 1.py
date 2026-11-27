import pandas as pd
from quality_checker import detect_invalid_decisions


from io import StringIO

csv_data = """sample_id,error_type,severity,decision
d,事实错误,严重,退回
e,无明显错误,轻微,通过
d,事实错误,严重,通过
"""

df = pd.read_csv("测试数据.csv", encoding="utf-8")

print(df)
print("数据形状：", df.shape)

print("通过数量：", (df["decision"] == "通过").sum())

print("退回数量：", (df["decision"] == "退回").sum())

print("通过率：", (df["decision"] == "通过").mean())

print("错误类型统计：")
print(df["error_type"].value_counts())

print("严重程度统计：")
print(df["severity"].value_counts())

print("各字段缺失数量：")
print(df.isnull().sum())

print("重复样本数量：", df["sample_id"].duplicated().sum())

print("重复记录详情：")
print(df[df["sample_id"].duplicated(keep=False)])

df_clean = df.drop_duplicates(subset=["sample_id"])

print("去重前数量：", len(df))
print("去重后数量：", len(df_clean))

print("空样本ID数量：", df["sample_id"].isna().sum())

invalid_mask = detect_invalid_decisions(df)

invalid = df[invalid_mask]

print("非法质检结果数量：", len(invalid))

print("非法记录详情：")
print(invalid)

print("原始数据量：", len(df))
print("去重后数据量：", len(df_clean))
print("重复数据量：", len(df) - len(df_clean))

duplicate_rate = (len(df) - len(df_clean)) / len(df)

print("重复率：", duplicate_rate)

valid_rate = len(df_clean) / len(df)

print("有效数据率：", valid_rate)

serious_errors = df[df["severity"] == "严重"]

print("严重错误数量：", len(serious_errors))

serious_error_rate = len(serious_errors) / len(df)

print("严重错误率：", serious_error_rate)

print("错误严重程度分布：")
print(df["severity"].value_counts())

print("\n========== AI数据质检报告 ==========")
print("原始数据量：", len(df))
print("去重后数据量：", len(df_clean))
print("重复数据量：", len(df) - len(df_clean))
print("重复率：", round(duplicate_rate * 100, 2), "%")
print("严重错误数量：", len(serious_errors))
print("严重错误率：", round(serious_error_rate * 100, 2), "%")
print("非法判定数量：", len(invalid))
print("====================================")

serious_errors_clean = df_clean[
    df_clean["severity"] == "严重"
]

serious_error_rate_clean = (
    len(serious_errors_clean) / len(df_clean)
)

print(
    "去重后严重错误率：",
    round(serious_error_rate_clean * 100, 2),
    "%"
)

invalid_clean = df_clean[
    ~df_clean["decision"].isin(["通过", "退回"])
]

print("去重后非法判定数量：", len(invalid_clean))

conflicts = (
    df.groupby("sample_id")["decision"]
    .nunique()
)

conflict_ids = conflicts[conflicts > 1]

print("冲突样本数量：", len(conflict_ids))
print("冲突样本ID：")
print(conflict_ids)

conflict_details = df[
    df["sample_id"].isin(conflict_ids.index)
]

print("冲突记录详情：")
print(conflict_details)

df["review_status"] = "正常"

df["is_invalid"] = ~df["decision"].isin(
    ["通过", "退回"]
)

df["has_conflict"] = (
    df["sample_id"].isin(conflict_ids.index)
)

df.loc[
    df["has_conflict"],
    "review_status"
] = "待人工复核"

df.loc[
    df["is_invalid"],
    "review_status"
] = "数据异常"

print("复核状态：")
print("异常标签：")
print(df[["sample_id", "decision", "is_invalid", "has_conflict"]])
print(df[["sample_id", "decision", "review_status"]])

pending_count = (
    df["review_status"] == "待人工复核"
).sum()

conflict_record_count = df["has_conflict"].sum()

invalid_record_count = df["is_invalid"].sum()

normal_record_count = (
    df["review_status"] == "正常"
).sum()

print("冲突记录数量：", conflict_record_count)
print("数据异常记录数量：", invalid_record_count)
print("正常记录数量：", normal_record_count)

print("待人工复核记录数量：", pending_count)

review_rate = pending_count / len(df)

print("人工复核比例：", round(review_rate * 100, 2), "%")

print("\n========== 数据冲突复核报告 ==========")
print("冲突样本数量：", len(conflict_ids))
print("待人工复核记录数量：", pending_count)
print("人工复核比例：", round(review_rate * 100, 2), "%")

print("\n冲突样本详情：")
print(conflict_details[["sample_id", "decision"]])

print("======================================")

df_final = df[
    df["review_status"] == "正常"
]

final_pass_count = (
    df_final["decision"] == "通过"
).sum()

final_pass_rate = (
    final_pass_count / len(df_final)
    if len(df_final) > 0 else 0
)

print("排除冲突后的有效样本数量：", len(df_final))
print("排除冲突后的通过数量：", final_pass_count)
print("排除冲突后的通过率：", final_pass_rate)

review_coverage = (
    len(df_final) / len(df)
    if len(df) > 0 else 0
)

print(
    "可参与最终统计的数据比例：",
    round(review_coverage * 100, 2),
    "%"
)

print("\n========== 最终数据质量报告 ==========")
print("原始记录数量：", len(df))
print("冲突样本数量：", len(conflict_ids))
print("待人工复核记录数量：", pending_count)
print("可参与最终统计数量：", len(df_final))
print("最终通过数量：", final_pass_count)
print("最终通过率：", round(final_pass_rate * 100, 2), "%")
print("可参与最终统计的数据比例：", round(review_coverage * 100, 2), "%")
print("======================================")

df.to_csv(
    "质检结果.csv",
    index=False,
    encoding="utf-8-sig"
)

print("质检结果已导出：质检结果.csv")

conflict_details.to_csv(
    "人工复核清单.csv",
    index=False,
    encoding="utf-8-sig"
)

print("人工复核清单已导出")

abnormal_count = df[
    (df["has_conflict"]) | (df["is_invalid"])
].shape[0]

abnormal_rate = abnormal_count / len(df) if len(df) > 0 else 0

print("存在异常的记录数量：", abnormal_count)
print("异常记录覆盖率：", round(abnormal_rate * 100, 2), "%")

print("异常原因统计：")

print("存在重复冲突的记录：", df["has_conflict"].sum())

print("存在非法判定的记录：", df["is_invalid"].sum())

print(
    "同时存在两种异常的记录：",
    (df["has_conflict"] & df["is_invalid"]).sum()
)

normal_rate = normal_record_count / len(df) if len(df) > 0 else 0

print(
    "无异常数据比例：",
    round(normal_rate * 100, 2),
    "%"
)

print("\n========== 数据异常统计报告 ==========")

print("原始记录数量：", len(df))
print("存在异常的记录数量：", abnormal_count)

print("异常记录覆盖率：", round(abnormal_rate * 100, 2), "%")

print("无异常记录数量：", normal_record_count)
print("无异常数据比例：", round(normal_rate * 100, 2), "%")

print("重复冲突记录：", conflict_record_count)
print("非法判定记录：", invalid_record_count)
print("多重异常记录：", (df["has_conflict"] & df["is_invalid"]).sum())

print("======================================")
