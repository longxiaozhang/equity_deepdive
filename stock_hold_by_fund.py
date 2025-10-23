import akshare as ak
import pandas as pd

import akshare as ak

stock_report_fund_hold_df = ak.stock_report_fund_hold(symbol="基金持仓", date="20250930")
# print(stock_report_fund_hold_detail_df)

# Convert to DataFrame
if stock_report_fund_hold_df is not None and not stock_report_fund_hold_df.empty:
    final_df = pd.DataFrame(stock_report_fund_hold_df)
    print("\nFinal Results:")
    print(final_df)
    
    # Save to CSV if needed
    final_df.to_csv("stock_hold_by_fund.csv", index=False, encoding="utf-8-sig")
else:
    print("No data retrieved or data is empty")