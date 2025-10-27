import akshare as ak
import pandas as pd
from datetime import datetime
import random
from time import sleep

def fetch_institutional_holdings_data(symbol="基金持仓", dates=None):
    """
    Fetch institutional holdings data for specified symbol and dates
    
    Parameters:
    symbol (str): Type of institutional holdings
    dates (list): List of holding dates in YYYYMMDD format
    
    Returns:
    DataFrame: Holdings data
    """
    # Validate symbol parameter
    valid_symbols = {"基金持仓", "QFII持仓", "社保持仓", "券商持仓", "保险持仓", "信托持仓"}
    if symbol not in valid_symbols:
        raise ValueError(f"Invalid symbol. Must be one of {valid_symbols}")
    
    # Default dates if not provided
    if dates is None:
        dates = ["20250930"]
    
    # Fetch institutional holdings data
    print(f"Fetching {symbol} data...")
    all_holdings_data = []
    
    for date in dates:
        try:
            print(f"  - Fetching data for {date}...")
            df = ak.stock_report_fund_hold(symbol=symbol, date=date)
            
            if not df.empty:
                # Add date and symbol columns
                df['报告日期'] = date
                df['持仓类型'] = symbol
                all_holdings_data.append(df)
                print(f"    - Saved {len(df)} records for {date}")
            else:
                print(f"    - No data for {date}")
                
        except Exception as e:
            print(f"    - Error fetching data for {date}: {e}")
            continue
    
    if not all_holdings_data:
        print("No holdings data available")
        return pd.DataFrame()
    
    # Combine all holdings data
    combined_holdings_df = pd.concat(all_holdings_data, ignore_index=True)
    print(f"Total holdings records: {len(combined_holdings_df)}")
    
    return combined_holdings_df

def fetch_stock_prices(stock_codes, price_dates):
    """
    Fetch stock prices for specified stock codes and dates
    
    Parameters:
    stock_codes (list): List of stock codes
    price_dates (list): List of price dates in YYYYMMDD format
    
    Returns:
    DataFrame: Price information for all stocks
    """
    # Fetch price data for each stock
    price_results = []
    
    for i, stock_code in enumerate(stock_codes):
        try:
            print(f"  - Processing {stock_code} ({i+1}/{len(stock_codes)})...")
            
            # Get prices for each target date
            price_info = {'股票代码': stock_code}
            price_values = []

            # Add random sleep before each API call
            if (i + 1) % 25 == 0 and len(stock_codes):
                print(f"- Processed {i + 1} stocks. Sleeping for 2 minutes...")
                sleep(300)
            else:
                sleep_duration = random.uniform(5, 10)
                print(f"    - Sleeping for {sleep_duration:.2f} seconds...")
                sleep(sleep_duration) 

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
                        
                except Exception as e:
                    print(f"    - Error fetching price for {stock_code} on {target_date}: {e}")
                    price_info[f'{target_date}_价格'] = 'Error'
                    price_values.append(None)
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
            
            price_results.append(price_info)
            
        except Exception as e:
            print(f"    - Error processing {stock_code}: {e}")
            # Add error entry
            price_info = {'股票代码': stock_code}
            for date in price_dates:
                price_info[f'{date}_价格'] = 'Error'
            price_info['价格涨幅(%)'] = 'Error'
            price_results.append(price_info)
            continue
    
    # Convert price results to DataFrame
    return pd.DataFrame(price_results)

def get_stock_prices_for_holdings(symbol="基金持仓", dates=None, price_dates=None):
    """
    Get institutional holdings data and corresponding stock prices for specific dates
    
    Parameters:
    symbol (str): Type of institutional holdings
    dates (list): List of holding dates in YYYYMMDD format
    price_dates (list): List of price dates in YYYYMMDD format
    
    Returns:
    DataFrame: Holdings data with price information
    """
    # Default dates if not provided
    if price_dates is None:
        price_dates = ["20250630", "20251024"]
    
    # Fetch institutional holdings data using the new function
    combined_holdings_df = fetch_institutional_holdings_data(symbol, dates)
    
    if combined_holdings_df.empty:
        return pd.DataFrame()
    
    # Get unique stock codes
    stock_codes = combined_holdings_df['股票代码'].unique().tolist()
    print(f"Processing prices for {len(stock_codes)} unique stocks...")
    
    # Fetch price data using the new function
    price_df = fetch_stock_prices(stock_codes, price_dates)
    
    # Merge holdings data with price data
    merged_df = pd.merge(combined_holdings_df, price_df, on='股票代码', how='left')
    
    return merged_df

def format_stock_code(stock_code):
    """
    Format stock code with appropriate exchange suffix
    
    Parameters:
    stock_code (str): Stock code (e.g., '600000' or '000001')
    
    Returns:
    str: Formatted stock code (e.g., '600000.SH' or '000001.SZ')
    """
    stock_code = str(stock_code).strip()
    
    # Remove any existing suffix
    if '.' in stock_code:
        stock_code = stock_code.split('.')[0]
    
    # Add appropriate suffix based on code prefix
    if stock_code.startswith(('6', '688', '689')):  # Shanghai stocks
        return f"{stock_code}.SH"
    elif stock_code.startswith(('0', '3', '159', '161')):  # Shenzhen stocks
        return f"{stock_code}.SZ"
    else:
        # Default to SH if uncertain
        return f"{stock_code}.SH"

def save_holdings_with_prices_to_excel(symbol="基金持仓", dates=None, price_dates=None):
    """
    Save institutional holdings data with price information to Excel
    
    Parameters:
    symbol (str): Type of institutional holdings
    dates (list): List of holding dates in YYYYMMDD format
    price_dates (list): List of price dates in YYYYMMDD format
    
    Returns:
    str: Filename of saved Excel file
    """
    # Get data with prices
    result_df = get_stock_prices_for_holdings(symbol, dates, price_dates)
    
    if result_df.empty:
        print("No data to save")
        return None
    
    # Create filename
    filename = f"{symbol}_with_prices_{datetime.now().strftime('%Y%m%d')}.xlsx"
    
    # Save to Excel
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        # Save main data
        result_df.to_excel(writer, sheet_name='持仓与价格', index=False)
        
        # Create summary sheet
        summary_data = [
            {
                '持仓类型': symbol,
                '持仓报告日期': ', '.join(dates) if dates else 'N/A',
                '价格日期': ', '.join(price_dates) if price_dates else 'N/A',
                '股票数量': result_df['股票代码'].nunique(),
                '总记录数': len(result_df),
                '平均价格涨幅(%)': round(pd.to_numeric(result_df['价格涨幅(%)'], errors='coerce').mean(), 2)
            }
        ]
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='数据汇总', index=False)
        
        # Add price statistics
        price_stats_data = {
            '统计项目': ['股票总数', '有价格数据股票数', '平均涨幅(%)', '最大涨幅(%)', '最小涨幅(%)',
                      '上涨股票数', '下跌股票数', '平盘股票数'],
            '数值': [
                result_df['股票代码'].nunique(),
                len(result_df[pd.to_numeric(result_df['价格涨幅(%)'], errors='coerce').notna()]),
                round(pd.to_numeric(result_df['价格涨幅(%)'], errors='coerce').mean(), 2),
                round(pd.to_numeric(result_df['价格涨幅(%)'], errors='coerce').max(), 2),
                round(pd.to_numeric(result_df['价格涨幅(%)'], errors='coerce').min(), 2),
                len(result_df[pd.to_numeric(result_df['价格涨幅(%)'], errors='coerce') > 0]),
                len(result_df[pd.to_numeric(result_df['价格涨幅(%)'], errors='coerce') < 0]),
                len(result_df[pd.to_numeric(result_df['价格涨幅(%)'], errors='coerce') == 0])
            ]
        }
        price_stats_df = pd.DataFrame(price_stats_data)
        price_stats_df.to_excel(writer, sheet_name='价格统计', index=False)
    
    print(f"\nData saved to '{filename}'")
    return filename

# Example usage:
if __name__ == "__main__":
    # Example: Get 基金持仓 data with prices for 2025
    # print("=== Fetching 基金持仓 data with 2025 prices ===")
    # save_holdings_with_prices_to_excel(
    #     symbol="基金持仓",
    #     dates=["20250930"],
    #     price_dates=["20250630", "20251024"]
    # )
    
    # Example: Get QFII持仓 data with prices for 2025
    print("\n=== Fetching QFII持仓 data with 2025 prices ===")
    save_holdings_with_prices_to_excel(
        symbol="QFII持仓",
        dates=["20250930"],
        price_dates=["20250630", "20251024"]
    )