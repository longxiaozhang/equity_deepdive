import akshare as ak
import pandas as pd
import random
from time import sleep

# Get all A-share stock codes and names
stock_info_a_code_name_df = ak.stock_info_a_code_name()
print("Total stocks:", len(stock_info_a_code_name_df))

# Initialize dataframes
all_data = []
qualified_stocks_data = []
stock = stock_info_a_code_name_df.head(5)
# Loop through each stock to get required information
for index, row in stock_info_a_code_name_df.iterrows():
    stock_code = row['code']
    stock_name = row['name']
    
    # Randomized delay with exponential backoff
    # base_delay = random.uniform(8, 15)
    # delay = base_delay * (1.2 ** index)  # Gradually increase delay
    delay = random.uniform(5, 10)  # Reduced from 8-15 to 5-10 seconds
    print(f"Processing {stock_code}-{stock_name}, sleeping for {delay:.2f} seconds...")
    sleep(delay)
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            stock_financial_abstract_ths_df = ak.stock_financial_abstract_ths(
                symbol=stock_code, 
                indicator="按报告期"
            )
            
            # Filter data for specific years with June 30th dates (fixed regex to avoid warning)
            stock_financial_abstract_ths_df = stock_financial_abstract_ths_df[
                stock_financial_abstract_ths_df['报告期'].str.contains(r'(?:2023|2024|2025)-06-30')
            ]
            print(stock_financial_abstract_ths_df)

            if not stock_financial_abstract_ths_df.empty:
                # Clean and convert financial data to numeric values
                stock_financial_abstract_ths_df = stock_financial_abstract_ths_df.copy()
                
                # Process 净资产收益率 (ROE) - FIXED VERSION
                stock_financial_abstract_ths_df['净资产收益率_numeric'] = (
                    stock_financial_abstract_ths_df['净资产收益率']
                    .astype(str)
                    .str.replace('%', '')
                    .str.replace(',', '')
                    .str.replace('--', '0')
                    .apply(lambda x: '-' + x[1:] if x.startswith('-') else x)  # Preserve negative sign
                    .astype(float)
                )

                # Process 净利润同比增长率 (Net Profit Growth Rate) - FIXED VERSION
                stock_financial_abstract_ths_df['净利润同比增长率_numeric'] = (
                    stock_financial_abstract_ths_df['净利润同比增长率']
                    .astype(str)
                    .str.replace('%', '')
                    .str.replace(',', '')
                    .str.replace('--', '0')
                    .apply(lambda x: '-' + x[1:] if x.startswith('-') else x)  # Preserve negative sign
                    .astype(float)
                )

                # Process 每股经营现金流 (Operating Cash Flow Per Share) - NEW FIELD
                stock_financial_abstract_ths_df['每股经营现金流_numeric'] = (
                    stock_financial_abstract_ths_df['每股经营现金流']
                    .astype(str)
                    .str.replace(',', '')
                    .str.replace('--', '0')
                    .apply(lambda x: '-' + x[1:] if x.startswith('-') else x)  # Preserve negative sign
                    .astype(float)
                )

                # Add stock code and name to each row
                stock_financial_abstract_ths_df.insert(0, '股票代码', stock_code)
                stock_financial_abstract_ths_df.insert(1, '股票名称', stock_name)
                
                # Append ALL data to all_data collection
                all_data.append(stock_financial_abstract_ths_df)
                
                # Check qualification criteria - MODIFIED TO CHECK ALL AVAILABLE YEARS
                # Extract all available years from the data
                years_extracted = stock_financial_abstract_ths_df['报告期'].str.extract(r'(\d{4})-06-30')[0]
                available_years = set(years_extracted.dropna().astype(int).tolist())
                print(f"Available years: {available_years}")
                
                # Check qualification based on all available years (no need for consecutive 3 years)
                # Filter data for the available years only
                available_years_data = stock_financial_abstract_ths_df[
                    stock_financial_abstract_ths_df['报告期'].str.contains(r'(?:2023|2024|2025)-06-30')
                ]
                
                # Check criteria 1: All available years with net profit growth > 20%
                high_profit_growth = available_years_data[
                    available_years_data['净利润同比增长率_numeric'] > 20
                ]
                
                # Check criteria 2: All available years with ROE > 10%
                high_roe = available_years_data[
                    available_years_data['净资产收益率_numeric'] > 10
                ]

                # Check criteria 3: All available years with 每股经营现金流 > 1
                high_cash_flow = available_years_data[
                    available_years_data['每股经营现金流_numeric'] > 1
                ]

                
                # Qualify if either condition is met for ALL available years
                if (len(high_profit_growth) == len(available_years_data)) or \
                   (len(high_roe) == len(available_years_data)) or \
                   (len(high_cash_flow) == len(available_years_data)):
                    print(f"QUALIFIED STOCK: {stock_code}-{stock_name}")
                    if len(high_profit_growth) == len(available_years_data):
                        print(f"  - All {len(available_years_data)} years net profit growth > 20%")
                    if len(high_roe) == len(available_years_data):
                        print(f"  - All {len(available_years_data)} years ROE > 10%")
                    if len(high_cash_flow) == len(available_years_data):
                        print(f"  - All {len(available_years_data)} years 每股经营现金流 > 1")
                    
                    # Append qualified stock data to qualified collection
                    qualified_stocks_data.append(stock_financial_abstract_ths_df)
                
                # Save to CSV every 50 records
                if len(all_data) % 100 == 0:
                    print(f"\nSaving checkpoint: {len(all_data)} records processed...")
                    # Save current data to A.csv
                    temp_df = pd.concat(all_data, ignore_index=True)
                    temp_df.to_csv("A.csv", index=False, encoding="utf-8-sig")
                    print(f"Saved {len(all_data)} records to A.csv")
                    
                    # Save qualified stocks if any
                    if qualified_stocks_data:
                        qualified_df = pd.concat(qualified_stocks_data, ignore_index=True)
                        qualified_df.to_csv("B.csv", index=False, encoding="utf-8-sig")
                        print(f"Saved {len(qualified_stocks_data)} qualified stocks to B.csv")
                    
                    # Wait for 5 minutes before continuing
                    print("Waiting for 5 minutes before continuing...")
                    sleep(300)  # 300 seconds = 5 minutes
                
                break  # Success, exit retry loop
                
            else:
                print(f"No financial data found for {stock_code}-{stock_name}")
                break  # No data, no point in retrying
                
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = (2 ** attempt) + random.uniform(1, 3)
                print(f"Attempt {attempt + 1} failed for {stock_code}: {e}. Retrying in {wait_time:.2f} seconds...")
                sleep(wait_time)
            else:
                print(f"Failed to fetch data for {stock_code} after {max_retries} attempts: {e}")
                break

# Save ALL data to A.csv (final save)
if all_data:
    all_df = pd.concat(all_data, ignore_index=True)
    print("\nSaving ALL financial data to A.csv...")
    print(f"Total records: {len(all_df)}")
    
    # Save all financial data to CSV (A.csv)
    all_df.to_csv("A.csv", index=False, encoding="utf-8-sig")
    print("All financial data saved to A.csv")
else:
    print("No data to save to A.csv")

# Save QUALIFIED stocks data to B.csv (final save)
if qualified_stocks_data:
    qualified_df = pd.concat(qualified_stocks_data, ignore_index=True)
    print("\nSaving QUALIFIED stocks data to B.csv...")
    print(f"Qualified stocks records: {len(qualified_df)}")
    
    # Save qualified stocks data to CSV (B.csv)
    qualified_df.to_csv("B.csv", index=False, encoding="utf-8-sig")
    print("Qualified stocks data saved to B.csv")
    
    # Show summary of qualified stocks
    qualified_summary = qualified_df.groupby(['股票代码', '股票名称']).size().reset_index(name='years_count')
    print("\nSummary of qualified stocks:")
    print(qualified_summary)
    
else:
    print("No stocks met the qualification criteria for B.csv")