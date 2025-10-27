import akshare as ak
import pandas as pd
from datetime import datetime

def get_stocks_with_no_reduction(dates=None):
    """
    Get stocks that have no reduction in holdings across all institutional holding types
    
    Parameters:
    dates (list): List of dates in YYYYMMDD format
    """
    # Default dates if not provided
    if dates is None:
        dates = ["20240630", "20240930"]  # Recent reporting periods
    
    # Institutional holding types
    symbols = ["基金持仓", "QFII持仓", "社保持仓", "券商持仓", "保险持仓", "信托持仓"]
    
    # Dictionary to store data for each holding type
    all_holdings_data = {}
    
    # Fetch data for each holding type
    for symbol in symbols:
        try:
            print(f"Fetching {symbol} data...")
            all_data = []
            
            for date in dates:
                try:
                    print(f"  - Fetching data for {date}...")
                    df = ak.stock_report_fund_hold(symbol=symbol, date=date)
                    
                    if not df.empty:
                        # Add date and symbol columns
                        df['报告日期'] = date
                        df['持仓类型'] = symbol
                        all_data.append(df)
                        print(f"    - Saved {len(df)} records for {date}")
                    else:
                        print(f"    - No data for {date}")
                        
                except Exception as e:
                    print(f"    - Error fetching data for {date}: {e}")
                    continue
            
            # Combine all data for this holding type
            if all_data:
                combined_df = pd.concat(all_data, ignore_index=True)
                all_holdings_data[symbol] = combined_df
                print(f"  - Combined {len(combined_df)} records for {symbol}")
            else:
                print(f"  - No data available for {symbol}")
                
        except Exception as e:
            print(f"Error processing {symbol}: {e}")
            continue
    
    # Find stocks with no reduction across all holding types
    no_reduction_stocks = find_no_reduction_stocks(all_holdings_data)
    
    # Save results to Excel
    if not no_reduction_stocks.empty:
        filename = f"no_reduction_stocks_{datetime.now().strftime('%Y%m%d')}.xlsx"
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Save the no reduction stocks
            no_reduction_stocks.to_excel(writer, sheet_name='无减仓股票', index=False)
            
            # Save summary by holding type
            summary_data = []
            for symbol, data in all_holdings_data.items():
                summary_data.append({
                    '持仓类型': symbol,
                    '记录数': len(data),
                    '股票数量': data['股票代码'].nunique() if '股票代码' in data.columns else 0
                })
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='数据汇总', index=False)
            
            # Save raw data for each holding type
            for symbol, data in all_holdings_data.items():
                # Limit sheet name to 31 characters (Excel limit)
                sheet_name = symbol[:31] if len(symbol) > 31 else symbol
                data.to_excel(writer, sheet_name=sheet_name, index=False)
        
        print(f"\nResults saved to '{filename}'")
        print(f"Found {len(no_reduction_stocks)} stocks with no reduction across all holding types")
        return filename
    
    return None

def find_no_reduction_stocks(all_holdings_data):
    """
    Find stocks that have no reduction in holdings across all institutional types
    
    Parameters:
    all_holdings_data (dict): Dictionary with holding type as key and DataFrame as value
    
    Returns:
    DataFrame: Stocks with no reduction in holdings
    """
    if not all_holdings_data:
        return pd.DataFrame()
    
    # Collect all stocks and their holding changes
    stock_analysis = {}
    
    # Process each holding type
    for symbol, data in all_holdings_data.items():
        if '股票代码' not in data.columns or '持股变动数值' not in data.columns:
            continue
            
        # Process each stock
        for _, row in data.iterrows():
            stock_code = row['股票代码']
            change_value = row['持股变动数值']
            
            # Convert change value to numeric
            try:
                change_value = pd.to_numeric(change_value, errors='coerce')
            except:
                change_value = 0
            
            # Initialize stock entry if not exists
            if stock_code not in stock_analysis:
                stock_analysis[stock_code] = {
                    '股票代码': stock_code,
                    '股票简称': row.get('股票简称', ''),
                    '持仓类型_count': 0,
                    '减仓_count': 0,
                    'total_changes': []
                }
            
            # Update counts
            stock_analysis[stock_code]['持仓类型_count'] += 1
            if pd.notna(change_value) and change_value < 0:
                stock_analysis[stock_code]['减仓_count'] += 1
            stock_analysis[stock_code]['total_changes'].append(change_value)
    
    # Filter stocks with no reduction
    no_reduction_list = []
    total_holding_types = len(all_holdings_data)
    
    for stock_code, info in stock_analysis.items():
        # Stock has no reduction if:
        # 1. It appears in at least one holding type
        # 2. It has zero reductions across all appearances
        if info['持仓类型_count'] > 0 and info['减仓_count'] == 0:
            no_reduction_list.append({
                '股票代码': info['股票代码'],
                '股票简称': info['股票简称'],
                '出现的持仓类型数': info['持仓类型_count'],
                '总持仓类型数': total_holding_types,
                '减仓次数': info['减仓_count'],
                '平均持股变动': pd.Series(info['total_changes']).mean() if info['total_changes'] else 0,
                '总持股变动': pd.Series(info['total_changes']).sum() if info['total_changes'] else 0
            })
    
    # Convert to DataFrame and sort
    result_df = pd.DataFrame(no_reduction_list)
    if not result_df.empty:
        result_df = result_df.sort_values(['出现的持仓类型数', '总持股变动'], ascending=[False, False])
    
    return result_df

# Example usage:
if __name__ == "__main__":
    print("=== Finding stocks with no reduction across all institutional holdings ===")
    filename = get_stocks_with_no_reduction(
        dates=["20250930"]
    )
    
    if filename:
        print(f"Analysis complete. Results saved to {filename}")
    else:
        print("No data available for analysis")