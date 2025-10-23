import akshare as ak
import pandas as pd
import time
from datetime import datetime

# 获取所有 A 股代码
stock_list = ak.stock_info_a_code_name()
codes = stock_list["code"].tolist()

# 存放结果
all_data = []

# 计算近三年年份
year_now = datetime.now().year
years = [str(y) for y in range(year_now-2, year_now+1)]

for i, code in enumerate(codes):
    try:
        df = ak.stock_financial_analysis_indicator(stock=code)
        # 提取近三年
        df = df[df["报告期"].str[:4].isin(years)]
        df["代码"] = code
        all_data.append(df)
        print(f"[{i+1}/{len(codes)}] {code} OK")
        time.sleep(0.5)  # 防止请求太频繁
    except Exception as e:
        print(f"[{i+1}/{len(codes)}] {code} 出错：{e}")
        continue

# 汇总保存
final_df = pd.concat(all_data, ignore_index=True)
final_df.to_csv("A股近三年财务指标.csv", index=False)
print("✅ 所有股票三年财务数据已保存。")
