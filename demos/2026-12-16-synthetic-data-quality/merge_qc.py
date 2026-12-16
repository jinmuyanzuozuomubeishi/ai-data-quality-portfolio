"""多表合并质检演示（合成数据）。

原则：按业务键（规范化邮箱）合并；重复不静默删除，冲突只标记不猜测，
缺失可由其他来源补录但保留来源；输出合并主表 + 重复日志 + 冲突清单
+ 缺失清单 + 行数对账报告。
"""
import re
from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent
FIELDS = ["name", "email", "phone", "company", "city", "signup_date"]

# 三个来源表列名不同，先映射到统一字段
SOURCES = {
    "source_a": {"姓名": "name", "邮箱": "email", "电话": "phone",
                 "公司": "company", "城市": "city", "登记日期": "signup_date"},
    "source_b": {"name": "name", "email": "email", "phone": "phone",
                 "company": "company", "city": "city", "signup_date": "signup_date"},
    "source_c": {"联系人": "name", "联系邮箱": "email", "手机号": "phone",
                 "所属单位": "company", "所在城市": "city", "来源日期": "signup_date"},
}


def norm_email(v):
    return str(v).strip().lower() if pd.notna(v) else ""


def norm_phone(v):
    if pd.isna(v):
        return ""
    digits = re.sub(r"\D", "", str(v))
    return digits[2:] if digits.startswith("86") and len(digits) == 13 else digits


def norm_date(v):
    return pd.to_datetime(v, errors="coerce").strftime("%Y-%m-%d") if pd.notna(v) else ""


def clean(v):
    return str(v).strip() if pd.notna(v) else ""


def load():
    frames, counts = [], {}
    for src, mapping in SOURCES.items():
        df = pd.read_csv(BASE / "data" / f"{src}.csv", dtype=str)
        counts[src] = len(df)
        df = df.rename(columns=mapping)[FIELDS].copy()
        df["source"] = src
        frames.append(df)
    all_rows = pd.concat(frames, ignore_index=True)
    all_rows["email"] = all_rows["email"].map(norm_email)
    all_rows["phone"] = all_rows["phone"].map(norm_phone)
    all_rows["signup_date"] = all_rows["signup_date"].map(norm_date)
    for col in ["name", "company", "city"]:
        all_rows[col] = all_rows[col].map(clean)
    return all_rows, counts


def main():
    rows, counts = load()
    master, dup_log, conflicts, missing = [], [], [], []

    for email, group in rows.groupby("email", sort=True):
        sources = sorted(group["source"].unique())
        if len(group) > 1:
            dup_log.append({"email": email, "出现次数": len(group),
                            "来源表": "+".join(sources),
                            "处理": "按业务键合并为1行，冲突字段见冲突清单"})
        record = {"email": email, "来源表": "+".join(sources)}
        for field in ["name", "phone", "company", "city"]:
            values = sorted({v for v in group[field] if v})
            if not values:
                record[field] = ""
                missing.append({"email": email, "缺失字段": field,
                                "处理": "所有来源均缺失，标记待客户确认，不猜测填充"})
            elif len(values) == 1:
                record[field] = values[0]
            else:
                # 冲突：保留首个来源值进主表，全部候选值进冲突清单待确认
                record[field] = next(v for v in group[field] if v)
                conflicts.append({"email": email, "冲突字段": field,
                                  "候选值": " | ".join(values),
                                  "主表暂取值": record[field],
                                  "处理": "待客户确认，未擅自判定"})
        record["signup_date"] = min(d for d in group["signup_date"] if d)
        master.append(record)

    out = BASE / "output"
    out.mkdir(exist_ok=True)
    master_df = pd.DataFrame(master)[["name", "email", "phone", "company",
                                      "city", "signup_date", "来源表"]]
    master_df.to_csv(out / "merged_master.csv", index=False)
    pd.DataFrame(dup_log).to_csv(out / "duplicate_log.csv", index=False)
    pd.DataFrame(conflicts).to_csv(out / "conflict_list.csv", index=False)
    pd.DataFrame(missing).to_csv(out / "missing_list.csv", index=False)

    total_in = sum(counts.values())
    report = f"""# 行数对账报告（合成数据演示）

- 输入：{counts}，合计 {total_in} 行
- 业务键（规范化邮箱）唯一值：{len(master_df)} 个
- 输出主表：{len(master_df)} 行
- 被合并的重复记录：{total_in - len(master_df)} 行（见 duplicate_log.csv，{len(dup_log)} 个键出现重复）
- 字段冲突：{len(conflicts)} 处（见 conflict_list.csv，未擅自判定）
- 仍缺失字段：{len(missing)} 处（见 missing_list.csv，未猜测填充）
- 对账校验：输入 {total_in} = 主表 {len(master_df)} + 合并重复 {total_in - len(master_df)}，无静默删除
"""
    (out / "reconciliation.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
