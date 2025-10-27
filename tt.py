import akshare as ak

stock_zh_a_hist_df = ak.stock_zh_a_hist(symbol="300750", period="daily", start_date="20251024", end_date='20251024', adjust="")
print(stock_zh_a_hist_df)