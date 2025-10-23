import akshare as ak
import pandas as pd
from datetime import datetime

def save_stock_yjbb_em_to_excel(dates=None):
    """
    Save stock earnings forecast data for multiple dates to Excel
    Just fetch data and create a comprehensive summary sheet
    
    Parameters:
    dates (list): List of dates in YYYYMMDD format
    """
    if dates is None:
        # Default dates to fetch
        dates = ["20250930"]
    
    # Create Excel file with multiple sheets
    filename = f"stock_yjbb_em_multiple_dates_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        all_data = []
        
        for date in dates:
            try:
                print(f"Fetching data for {date}...")
                df = ak.stock_yjbb_em(date=date)
                
                if not df.empty:
                    # Add date column
                    df['报告日期'] = date
                    
                    # Save to individual sheet
                    df.to_excel(writer, sheet_name=f'{date}', index=False)
                    
                    # Add to combined data
                    all_data.append(df)
                    
                    print(f"  - Saved {len(df)} records for {date}")
                else:
                    print(f"  - No data for {date}")
                    
            except Exception as e:
                print(f"  - Error fetching data for {date}: {e}")
                continue
        
        # Save combined data to a separate sheet
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            combined_df.to_excel(writer, sheet_name='全部数据', index=False)
            
            # Create comprehensive summary sheet with all data
            summary_data = []
            for date in dates:
                date_data = combined_df[combined_df['报告日期'] == date]
                
                # Create a comprehensive summary row with all available columns
                summary_row = {
                    '报告日期': date,
                    '记录数': len(date_data)
                }
                
                # Add statistics for all numeric columns
                numeric_columns = date_data.select_dtypes(include=['number']).columns
                for col in numeric_columns:
                    if not date_data[col].empty:
                        summary_row[f'{col}_平均值'] = date_data[col].mean()
                        summary_row[f'{col}_最大值'] = date_data[col].max()
                        summary_row[f'{col}_最小值'] = date_data[col].min()
                        summary_row[f'{col}_正值数量'] = (date_data[col] > 0).sum()
                        summary_row[f'{col}_负值数量'] = (date_data[col] < 0).sum()
                
                # Add text column information
                text_columns = date_data.select_dtypes(include=['object']).columns
                for col in text_columns:
                    if col != '报告日期':  # Skip report date as we already have it
                        unique_values = date_data[col].nunique()
                        summary_row[f'{col}_唯一值数量'] = unique_values
                
                summary_data.append(summary_row)
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='数据汇总', index=False)
            
            print(f"Summary sheet created with {len(summary_data)} rows and {len(summary_df.columns)} columns")
    
    print(f"\nAll data saved to '{filename}'")
    return filename

# Run the function
save_stock_yjbb_em_to_excel()