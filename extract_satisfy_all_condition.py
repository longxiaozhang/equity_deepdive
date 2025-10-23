import pandas as pd

def find_stocks_with_all_conditions():
    try:
        # Read the B.csv file
        df = pd.read_csv("B.csv", encoding="utf-8-sig")
        print(f"Total records in B.csv: {len(df)}")
        
        # Group by stock code and name to analyze each stock
        grouped_stocks = df.groupby(['股票代码', '股票名称'])
        
        # List to store stocks that meet all three conditions
        stocks_meeting_all_conditions = []
        
        # Check each stock
        for (stock_code, stock_name), stock_data in grouped_stocks:
            # Check if stock has all required fields with valid data
            if not stock_data.empty:
                # Convert data to numeric for comparison
                # Handle 净利润同比增长率
                stock_data['净利润同比增长率_numeric'] = (
                    stock_data['净利润同比增长率']
                    .astype(str)
                    .str.replace('%', '')
                    .str.replace(',', '')
                    .str.replace('--', '0')
                    .apply(lambda x: '-' + x[1:] if x.startswith('-') else x)
                    .astype(float)
                )
                
                # Handle 净资产收益率
                stock_data['净资产收益率_numeric'] = (
                    stock_data['净资产收益率']
                    .astype(str)
                    .str.replace('%', '')
                    .str.replace(',', '')
                    .str.replace('--', '0')
                    .apply(lambda x: '-' + x[1:] if x.startswith('-') else x)
                    .astype(float)
                )
                
                # Handle 每股经营现金流
                stock_data['每股经营现金流_numeric'] = (
                    stock_data['每股经营现金流']
                    .astype(str)
                    .str.replace(',', '')
                    .str.replace('--', '0')
                    .apply(lambda x: '-' + x[1:] if x.startswith('-') else x)
                    .astype(float)
                )
                
                # Check all three conditions for each year of this stock
                condition1 = stock_data['净利润同比增长率_numeric'] > 20  # Net profit growth > 20%
                condition2 = stock_data['净资产收益率_numeric'] > 10       # ROE > 10%
                condition3 = stock_data['每股经营现金流_numeric'] > 1       # Operating cash flow > 1
                
                # Find years where ALL three conditions are met
                all_conditions_met = condition1 & condition2 & condition3
                met_data = stock_data[all_conditions_met]
                
                # If there are years where all conditions are met, add to result
                if not met_data.empty:
                    print(f"Stock {stock_code} {stock_name} meets all conditions in {len(met_data)} years")
                    stocks_meeting_all_conditions.append(met_data)
        
        # Save results to a separate sheet/file
        if stocks_meeting_all_conditions:
            # Combine all qualified data
            all_qualified_df = pd.concat(stocks_meeting_all_conditions, ignore_index=True)
            
            # Save to a new CSV file
            all_qualified_df.to_csv("stocks_meeting_all_conditions.csv", index=False, encoding="utf-8-sig")
            print(f"\nFound {len(stocks_meeting_all_conditions)} stocks meeting all three conditions")
            print("Saved to 'stocks_meeting_all_conditions.csv'")
            
            # Display summary
            summary = all_qualified_df.groupby(['股票代码', '股票名称']).size().reset_index(name='years_meeting_all_conditions')
            print("\nSummary of stocks meeting all conditions:")
            print(summary)
            
            # Save summary to CSV as well
            summary.to_csv("stocks_meeting_all_conditions_summary.csv", index=False, encoding="utf-8-sig")
            print("Summary saved to 'stocks_meeting_all_conditions_summary.csv'")
            
            return all_qualified_df
        else:
            print("No stocks found meeting all three conditions simultaneously")
            return pd.DataFrame()
            
    except FileNotFoundError:
        print("Error: B.csv file not found. Please run the main script first to generate B.csv")
        return pd.DataFrame()
    except Exception as e:
        print(f"Error processing data: {e}")
        return pd.DataFrame()

# Alternative version that adds a new sheet to an existing Excel file
def add_sheet_to_excel():
    try:
        # Read the B.csv file
        df = pd.read_csv("B.csv", encoding="utf-8-sig")
        print(f"Total records in B.csv: {len(df)}")
        
        # Group by stock code and name to analyze each stock
        grouped_stocks = df.groupby(['股票代码', '股票名称'])
        
        # List to store stocks that meet all three conditions
        stocks_meeting_all_conditions = []
        
        # Check each stock
        for (stock_code, stock_name), stock_data in grouped_stocks:
            # Check if stock has all required fields with valid data
            if not stock_data.empty:
                # Convert data to numeric for comparison
                # Handle 净利润同比增长率
                stock_data['净利润同比增长率_numeric'] = (
                    stock_data['净利润同比增长率']
                    .astype(str)
                    .str.replace('%', '')
                    .str.replace(',', '')
                    .str.replace('--', '0')
                    .apply(lambda x: '-' + x[1:] if x.startswith('-') else x)
                    .astype(float)
                )
                
                # Handle 净资产收益率
                stock_data['净资产收益率_numeric'] = (
                    stock_data['净资产收益率']
                    .astype(str)
                    .str.replace('%', '')
                    .str.replace(',', '')
                    .str.replace('--', '0')
                    .apply(lambda x: '-' + x[1:] if x.startswith('-') else x)
                    .astype(float)
                )
                
                # Handle 每股经营现金流
                stock_data['每股经营现金流_numeric'] = (
                    stock_data['每股经营现金流']
                    .astype(str)
                    .str.replace(',', '')
                    .str.replace('--', '0')
                    .apply(lambda x: '-' + x[1:] if x.startswith('-') else x)
                    .astype(float)
                )
                
                # Check all three conditions for each year of this stock
                condition1 = stock_data['净利润同比增长率_numeric'] > 20  # Net profit growth > 20%
                condition2 = stock_data['净资产收益率_numeric'] > 10       # ROE > 10%
                condition3 = stock_data['每股经营现金流_numeric'] > 1       # Operating cash flow > 1
                
                # Find years where ALL three conditions are met
                all_conditions_met = condition1 & condition2 & condition3
                met_data = stock_data[all_conditions_met]
                
                # If there are years where all conditions are met, add to result
                if not met_data.empty:
                    print(f"Stock {stock_code} {stock_name} meets all conditions in {len(met_data)} years")
                    stocks_meeting_all_conditions.append(met_data)
        
        # Save results with all sheets
        if stocks_meeting_all_conditions:
            # Combine all qualified data
            all_qualified_df = pd.concat(stocks_meeting_all_conditions, ignore_index=True)
            
            # Create Excel file with multiple sheets
            with pd.ExcelWriter('stock_analysis_results.xlsx', engine='openpyxl') as writer:
                # Original B.csv data
                df.to_excel(writer, sheet_name='Qualified_Stocks', index=False)
                
                # Stocks meeting all conditions
                all_qualified_df.to_excel(writer, sheet_name='All_Conditions_Met', index=False)
                
                # Summary sheet
                summary = all_qualified_df.groupby(['股票代码', '股票名称']).size().reset_index(name='years_meeting_all_conditions')
                summary.to_excel(writer, sheet_name='Summary', index=False)
            
            print(f"\nFound {len(stocks_meeting_all_conditions)} stocks meeting all three conditions")
            print("Results saved to 'stock_analysis_results.xlsx' with multiple sheets")
            
            return all_qualified_df
        else:
            print("No stocks found meeting all three conditions simultaneously")
            return pd.DataFrame()
            
    except FileNotFoundError:
        print("Error: B.csv file not found. Please run the main script first to generate B.csv")
        return pd.DataFrame()
    except Exception as e:
        print(f"Error processing data: {e}")
        return pd.DataFrame()

# Run the analysis
if __name__ == "__main__":
    print("Analyzing B.csv for stocks meeting all three conditions...")
    result = find_stocks_with_all_conditions()
    
    print("\n" + "="*50)
    print("Alternative: Creating Excel file with multiple sheets...")
    result_excel = add_sheet_to_excel()