import akshare as ak
import pandas as pd
from datetime import datetime

def save_institutional_holdings_to_excel(symbol="基金持仓", dates=None):
    """
    Save institutional holdings data to Excel
    
    Parameters:
    symbol (str): Type of institutional holdings
                  Options: {"基金持仓", "QFII持仓", "社保持仓", "券商持仓", "保险持仓", "信托持仓"}
    dates (list): List of dates in YYYYMMDD format
    """
    # Validate symbol parameter
    valid_symbols = {"基金持仓", "QFII持仓", "社保持仓", "券商持仓", "保险持仓", "信托持仓"}
    if symbol not in valid_symbols:
        raise ValueError(f"Invalid symbol. Must be one of {valid_symbols}")
    
    # Default dates if not provided
    if dates is None:
        # Using common reporting dates
        dates = ["20230331", "20230630", "20230930", "20231231", 
                "20240331", "20240630", "20240930", "20241231"]
    
    # Create Excel file with multiple sheets
    filename = f"stock_{symbol}_holdings_{datetime.now().strftime('%Y%m%d')}.xlsx"
    
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        all_data = []
        
        for date in dates:
            try:
                print(f"Fetching {symbol} data for {date}...")
                df = ak.stock_report_fund_hold(symbol=symbol, date=date)
                
                if not df.empty:
                    # Add date and symbol columns
                    df['报告日期'] = date
                    df['持仓类型'] = symbol
                    
                    # Save to individual sheet
                    df.to_excel(writer, sheet_name=f'{date}', index=False)
                    
                    # Add to combined data
                    all_data.append(df)
                    
                    print(f"  - Saved {len(df)} records for {date}")
                else:
                    print(f"  - No data for {symbol} on {date}")
                    
            except Exception as e:
                print(f"  - Error fetching {symbol} data for {date}: {e}")
                continue
        
        # Save combined data to a separate sheet
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            combined_df.to_excel(writer, sheet_name='全部数据', index=False)
            
            # Create summary sheet
            summary_data = []
            for date in dates:
                date_data = combined_df[combined_df['报告日期'] == date]
                summary_data.append({
                    '报告日期': date,
                    '持仓类型': symbol,
                    '记录数': len(date_data),
                    '股票数量': date_data['股票代码'].nunique() if '股票代码' in date_data.columns else 'N/A'
                })
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='数据汇总', index=False)
            
            print(f"Summary sheet created with {len(summary_data)} rows")
    
    print(f"\nAll {symbol} data saved to '{filename}'")
    return filename

def save_all_institutional_holdings_to_excel(dates=None):
    """
    Save all types of institutional holdings data to separate Excel files
    
    Parameters:
    dates (list): List of dates in YYYYMMDD format
    """
    symbols = ["基金持仓", "QFII持仓", "社保持仓", "券商持仓", "保险持仓", "信托持仓"]
    
    for symbol in symbols:
        try:
            print(f"\n=== Processing {symbol} ===")
            save_institutional_holdings_to_excel(symbol=symbol, dates=dates)
        except Exception as e:
            print(f"Error processing {symbol}: {e}")
            continue

# Example usage:
if __name__ == "__main__":
    # # Example 1: Fetch only 基金持仓 data
    # print("=== Fetching 基金持仓 data ===")
    # save_institutional_holdings_to_excel(
    #     symbol="基金持仓", 
    #     dates=["20240930"]
    # )
    
    # # Example 2: Fetch only QFII持仓 data
    # print("\n=== Fetching QFII持仓 data ===")
    # save_institutional_holdings_to_excel(
    #     symbol="QFII持仓", 
    #     dates=["20250930"]
    # )
    
    # Example 3: Fetch all institutional holdings data
    print("\n=== Fetching all institutional holdings data ===")
    save_all_institutional_holdings_to_excel(
        dates=["20250930"]
    )