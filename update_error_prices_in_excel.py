import akshare as ak
import pandas as pd
import random
from time import sleep
from datetime import datetime

def fetch_single_stock_price(stock_code, price_dates):
    """
    Fetch price data for a single stock for specified dates
    
    Parameters:
    stock_code (str): Stock code
    price_dates (list): List of price dates in YYYYMMDD format
    
    Returns:
    dict: Price information for the stock
    """
    print(f"  - Re-fetching prices for {stock_code}...")
    
    # Get prices for each target date
    price_info = {'股票代码': stock_code}
    price_values = []



    for target_date in price_dates:
        try:
            # Fetch price for specific date
            start_date = target_date
            end_date = target_date
            
            price_df = ak.stock_zh_a_hist(symbol=stock_code, period="daily", start_date=start_date, end_date=end_date, adjust="")
            
            if not price_df.empty:
                # Convert date column to datetime
                price_df['日期'] = pd.to_datetime(price_df['日期'])
                target_dt = pd.to_datetime(target_date[:4] + '-' + target_date[4:6] + '-' + target_date[6:8])
                
                # Find the closest available date
                closest_row = price_df.iloc[(price_df['日期'] - target_dt).abs().argsort()[:1]]
                
                if not closest_row.empty:
                    price = closest_row['收盘'].iloc[0]
                    price_info[f'{target_date}_价格'] = round(price, 2)
                    price_values.append(price)
                    print(f"    - {target_date} price: {round(price, 2)}")
                else:
                    price_info[f'{target_date}_价格'] = 'N/A'
                    price_values.append(None)
            else:
                print(f"    - No price data for {stock_code} on {target_date}")
                price_info[f'{target_date}_价格'] = 'N/A'
                price_values.append(None)

            # Add random sleep before API call
            sleep_duration = random.uniform(2, 7)
            print(f"    - Sleeping for {sleep_duration:.2f} seconds...")
            sleep(sleep_duration)    
        except Exception as e:
            print(f"    - Error fetching price for {stock_code} on {target_date}: {e}")
            price_info[f'{target_date}_价格'] = 'Error'
            price_values.append(None)
            sleep(1)
            continue
    
    # Calculate price change percentage
    if len(price_values) >= 2 and all(p is not None for p in price_values):
        start_price = price_values[0]
        end_price = price_values[-1]
        if start_price is not None and end_price is not None and start_price != 0:
            pct_change = ((end_price - start_price) / start_price) * 100
            price_info['价格涨幅(%)'] = round(pct_change, 2)
        else:
            price_info['价格涨幅(%)'] = 'N/A'
    else:
        price_info['价格涨幅(%)'] = 'N/A'
    
    return price_info

def update_error_prices_in_excel(filename, price_dates=None):
    """
    Read Excel file, find stocks with 'Error' prices, re-fetch data and update Excel
    
    Parameters:
    filename (str): Path to the Excel file
    price_dates (list): List of price dates in YYYYMMDD format
    """
    if price_dates is None:
        price_dates = ["20250630", "20251024"]
    
    # Read the Excel file
    print(f"Reading Excel file: {filename}")
    try:
        df = pd.read_excel(filename, sheet_name='持仓与价格')
        print(f"Loaded {len(df)} records from Excel file")
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return
    
    # Find stocks with 'Error' prices
    error_stocks = df[df['20251024_价格'] == 'Error']
    
    if error_stocks.empty:
        print("No stocks with 'Error' prices found")
        return
    
    print(f"Found {len(error_stocks)} stocks with 'Error' prices")
    
    # Re-fetch price data for error stocks
    updated_price_data = []
    for index, row in error_stocks.iterrows():
        stock_code = str(row['股票代码']).zfill(6)
        try:
            price_info = fetch_single_stock_price(stock_code, price_dates)
            updated_price_data.append(price_info)
            print(f"  - Successfully re-fetched data for {stock_code}")
        except Exception as e:
            print(f"  - Error re-fetching data for {stock_code}: {e}")
            # Keep original error data if re-fetch fails
            price_info = {'股票代码': stock_code}
            for date in price_dates:
                price_info[f'{date}_价格'] = 'Error'
            price_info['价格涨幅(%)'] = 'Error'
            updated_price_data.append(price_info)
    
    # Convert updated price data to DataFrame
    updated_df = pd.DataFrame(updated_price_data)
    
    # Merge updated data with original DataFrame
    # First, remove the error stocks from original DataFrame
    df_clean = df[~df['股票代码'].isin(error_stocks['股票代码'])]
    
    # Merge with updated data
    df_updated = pd.concat([df_clean, updated_df], ignore_index=True)
    
    # Update the Excel file
    try:
        with pd.ExcelWriter(filename, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
            # Save main data
            df_updated.to_excel(writer, sheet_name='持仓与价格', index=False)
            
            # Update summary sheet if it exists
            try:
                summary_df = pd.read_excel(filename, sheet_name='数据汇总')
                if not summary_df.empty:
                    # Update average price change
                    avg_change = round(pd.to_numeric(df_updated['价格涨幅(%)'], errors='coerce').mean(), 2)
                    summary_df.loc[summary_df.index[0], '平均价格涨幅(%)'] = avg_change
                    summary_df.to_excel(writer, sheet_name='数据汇总', index=False)
            except:
                pass  # Summary sheet doesn't exist or error reading it
            
            # Update price statistics if it exists
            try:
                stats_df = pd.read_excel(filename, sheet_name='价格统计')
                if not stats_df.empty:
                    # Recalculate statistics
                    price_stats_data = {
                        '统计项目': ['股票总数', '有价格数据股票数', '平均涨幅(%)', '最大涨幅(%)', '最小涨幅(%)',
                                  '上涨股票数', '下跌股票数', '平盘股票数'],
                        '数值': [
                            df_updated['股票代码'].nunique(),
                            len(df_updated[pd.to_numeric(df_updated['价格涨幅(%)'], errors='coerce').notna()]),
                            round(pd.to_numeric(df_updated['价格涨幅(%)'], errors='coerce').mean(), 2),
                            round(pd.to_numeric(df_updated['价格涨幅(%)'], errors='coerce').max(), 2),
                            round(pd.to_numeric(df_updated['价格涨幅(%)'], errors='coerce').min(), 2),
                            len(df_updated[pd.to_numeric(df_updated['价格涨幅(%)'], errors='coerce') > 0]),
                            len(df_updated[pd.to_numeric(df_updated['价格涨幅(%)'], errors='coerce') < 0]),
                            len(df_updated[pd.to_numeric(df_updated['价格涨幅(%)'], errors='coerce') == 0])
                        ]
                    }
                    new_stats_df = pd.DataFrame(price_stats_data)
                    new_stats_df.to_excel(writer, sheet_name='价格统计', index=False)
            except:
                pass  # Stats sheet doesn't exist or error reading it
        
        print(f"Successfully updated Excel file: {filename}")
        
        # Show summary of updates
        error_count_after = len(df_updated[df_updated['20251024_价格'] == 'Error'])
        print(f"Error stocks reduced from {len(error_stocks)} to {error_count_after}")
        
    except Exception as e:
        print(f"Error updating Excel file: {e}")
        # Save to a new file as backup
        backup_filename = f"{filename.replace('.xlsx', '')}_updated_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        try:
            with pd.ExcelWriter(backup_filename, engine='openpyxl') as writer:
                df_updated.to_excel(writer, sheet_name='持仓与价格', index=False)
            print(f"Saved updated data to backup file: {backup_filename}")
        except Exception as e2:
            print(f"Error saving backup file: {e2}")

# Example usage
if __name__ == "__main__":
    filename = "QFII持仓_with_prices_20251027.xlsx"
    update_error_prices_in_excel(filename)