import akshare as ak
import pandas as pd
from time import sleep

# Get all A-share stock codes and names
stock_info_a_code_name_df = ak.stock_info_a_code_name()
print("Total stocks:", len(stock_info_a_code_name_df))

# Select a few stocks as examples (you can modify this selection)
# For demonstration, let's take the first 5 stocks
sample_stocks = stock_info_a_code_name_df.head(10)

# Initialize result dataframe
result_data = []

# Loop through each stock to get required information
for index, row in sample_stocks.iterrows():
    stock_code = row['code']
    stock_name = row['name']
    sleep(10)
    
    try:
        # Get stock industry and sector information
        # Using stock_individual_info_em interface to get basic stock info
        # stock_info_df = ak.stock_individual_info_em(symbol=stock_code)

        # Extract industry information if available
        # industry = ""
        # if not stock_info_df.empty:
        #     industry_info = stock_info_df[stock_info_df['item'] == '行业']
        #     if not industry_info.empty:
        #         industry = industry_info['value'].values[0]
        
        # Get historical financial data (last 3 years)
        # stock_financial_df = ak.stock_financial_analysis_indicator(symbol=stock_code, start_year="2023")
        # print(stock_financial_df)

        # stock_financial_df = stock_financial_df[stock_financial_df['报告期'].str.contains('2023|2024|2025')]
        # print(stock_financial_df)





        stock_financial_abstract_ths_df = ak.stock_financial_abstract_ths(symbol=stock_code, indicator="按报告期")
        # print(stock_financial_abstract_ths_df)
        stock_financial_abstract_ths_df = stock_financial_abstract_ths_df[stock_financial_abstract_ths_df['报告期'].str.contains('2023|2024|2025')]
        print(stock_financial_abstract_ths_df)
        if not stock_financial_abstract_ths_df.empty:
            # Add stock code and name to each row
            stock_financial_abstract_ths_df.insert(0, '股票代码', stock_code)
            stock_financial_abstract_ths_df.insert(1, '股票名称', stock_name)
            
            # Append to collection
            result_data.append(stock_financial_abstract_ths_df)
            # result_data.append({
            #     'code': stock_code,
            #     'name': stock_name,
            #     'year': stock_financial_abstract_ths_df['报告期'].values[0],
            #     'pe_ratio': stock_financial_abstract_ths_df['市盈率'].values[0],
            #     'pb_ratio': stock_financial_abstract_ths_df['市净率'].values[0],
            # })
        else:
            print(f"No financial data found for {stock_code}-{stock_name}")
  
        


        # Get financial data from THS
        # stock_financial_abstract_ths_df = ak.stock_financial_abstract_ths(symbol=stock_code, indicator="按年度")
        # print(stock_financial_abstract_ths_df)  

        # # Extract last 3 years of key indicators
        # if not stock_financial_abstract_ths_df.empty:
        #     # Get recent 3 years of data
        #     recent_3_years = stock_financial_df.head(3)
            
        #     for _, fin_row in recent_3_years.iterrows():
        #         year = fin_row.get('日期', 'N/A') if '日期' in fin_row else 'N/A'
        #         pe = fin_row.get('市盈率', 'N/A') if '市盈率' in fin_row else 'N/A'
        #         pb = fin_row.get('市净率', 'N/A') if '市净率' in fin_row else 'N/A'
        #         roe = fin_row.get('净资产收益率', 'N/A') if '净资产收益率' in fin_row else 'N/A'
                
        #         result_data.append({
        #             'code': stock_code,
        #             'name': stock_name,
        #             'industry': industry,
        #             'year': year,
        #             'pe_ratio': pe,
        #             'pb_ratio': pb,
        #             'roe': roe
        #         })
        


    except Exception as e:
        print(f"Error processing {stock_code}: {e}")
        continue

# Convert to DataFrame
if result_data:
    final_df = pd.DataFrame(result_data)
    print("\nFinal Results:")
    print(final_df)
    
    # Save to CSV if needed
    final_df.to_csv("stock_financial_data.csv", index=False, encoding="utf-8-sig")