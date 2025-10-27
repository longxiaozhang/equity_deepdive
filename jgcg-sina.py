import akshare as ak
import pandas as pd
from datetime import datetime

def save_sina_institutional_holdings_to_excel(symbols=None):
    """
    Save Sina institutional holdings data to Excel
    
    Parameters:
    symbols (list): List of symbols in format like "YYYYQ" where:
                    YYYY = year (e.g., 2024)
                    Q = quarter/report type: 1=Q1, 2=Interim, 3=Q3, 4=Annual
                    e.g., "20241" = 2024 Q1 report
    """
    # Default symbols if not provided
    if symbols is None:
        # Common symbols for Sina institutional holdings data
        symbols = ["20241", "20242", "20243", "20244"]  # 2024 year quarters
    
    # Create Excel file with multiple sheets
    filename = f"sina_institutional_holdings_{datetime.now().strftime('%Y%m%d')}.xlsx"
    
    all_data = []
    successful_symbols = []
    
    for symbol in symbols:
        try:
            print(f"Fetching Sina institutional holdings data for symbol {symbol}...")
            df = ak.stock_institute_hold(symbol=symbol)
            
            if not df.empty:
                # Add symbol column
                df['报告期标识'] = symbol
                
                # Add to combined data
                all_data.append(df)
                successful_symbols.append(symbol)
                
                print(f"  - Fetched {len(df)} records for symbol {symbol}")
            else:
                print(f"  - No data for symbol {symbol}")
                
        except Exception as e:
            print(f"  - Error fetching data for symbol {symbol}: {e}")
            continue
    
    # Only create Excel file if we have data
    if all_data and successful_symbols:
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Save individual sheets for each successful symbol
            for symbol in successful_symbols:
                try:
                    # Filter data for this symbol
                    symbol_data = [df for df in all_data if df['报告期标识'].iloc[0] == symbol]
                    if symbol_data:
                        df = symbol_data[0]
                        # Save to individual sheet
                        df.to_excel(writer, sheet_name=f'{symbol}', index=False)
                        print(f"  - Saved {len(df)} records to sheet {symbol}")
                except Exception as e:
                    print(f"  - Error saving sheet {symbol}: {e}")
                    continue
            
            # Save combined data to a separate sheet
            combined_df = pd.concat(all_data, ignore_index=True)
            combined_df.to_excel(writer, sheet_name='全部数据', index=False)
            
            # Create summary sheet
            summary_data = []
            for symbol in symbols:
                symbol_count = 0
                symbol_stock_count = 0
                
                # Count records for this symbol
                symbol_data_list = [df for df in all_data if df['报告期标识'].iloc[0] == symbol]
                if symbol_data_list:
                    df = symbol_data_list[0]
                    symbol_count = len(df)
                    symbol_stock_count = df['股票代码'].nunique() if '股票代码' in df.columns else 0
                
                # Add report type description
                report_type_map = {
                    '1': '一季报',
                    '2': '中报',
                    '3': '三季报',
                    '4': '年报'
                }
                report_type = report_type_map.get(symbol[-1], '未知') if symbol else '未知'
                
                summary_data.append({
                    '报告期标识': symbol,
                    '报告类型': report_type,
                    '记录数': symbol_count,
                    '股票数量': symbol_stock_count if symbol_count > 0 else 'N/A'
                })
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='数据汇总', index=False)
            
            print(f"Summary sheet created with {len(summary_data)} rows")
        
        print(f"\nAll Sina institutional holdings data saved to '{filename}'")
        return filename
    else:
        print("No data was successfully fetched. Excel file not created.")
        return None

def save_recent_periods_sina_holdings_to_excel():
    """
    Save Sina institutional holdings data for recent periods to Excel
    """
    # Generate symbols for recent years and quarters
    symbols = []
    
    # Recent years (2020-2024) with all quarters
    for year in range(2020, 2025):
        for quarter in range(1, 5):
            symbols.append(f"{year}{quarter}")
    
    return save_sina_institutional_holdings_to_excel(symbols)

def save_specific_year_sina_holdings_to_excel(year):
    """
    Save Sina institutional holdings data for a specific year
    
    Parameters:
    year (int): Year to fetch data for (e.g., 2024)
    """
    symbols = [f"{year}{quarter}" for quarter in range(1, 5)]
    return save_sina_institutional_holdings_to_excel(symbols)

# Example usage:
if __name__ == "__main__":
    # Example 1: Fetch 2024 data
    print("=== Fetching Sina institutional holdings data for 2024 ===")
    save_sina_institutional_holdings_to_excel(symbols=["20241", "20242", "20243", "20244","20251", "20252", "20253"])
    
    # Example 2: Fetch specific period
    # print("\n=== Fetching Sina institutional holdings data for 2024 Q1 ===")
    # save_sina_institutional_holdings_to_excel(symbols=["20241"])
    
    # Example 3: Fetch recent periods
    # print("\n=== Fetching Sina institutional holdings data for recent periods ===")
    # save_recent_periods_sina_holdings_to_excel()