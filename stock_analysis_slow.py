"""
Slow stock price data analysis script - BEFORE optimization
This script demonstrates common performance bottlenecks in data analysis
"""

import pandas as pd
import numpy as np
import time
import random
from datetime import datetime, timedelta
import matplotlib.pyplot as plt

def generate_sample_data(n_stocks=100, n_days=1000):
    """Generate sample stock price data"""
    print(f"Generating sample data for {n_stocks} stocks over {n_days} days...")
    
    data = []
    start_date = datetime(2020, 1, 1)
    
    for stock_id in range(n_stocks):
        stock_symbol = f"STOCK_{stock_id:03d}"
        base_price = random.uniform(10, 200)
        
        for day in range(n_days):
            date = start_date + timedelta(days=day)
            
            # Simulate price movement with some randomness
            price_change = random.uniform(-0.05, 0.05)
            price = base_price * (1 + price_change)
            base_price = price
            
            volume = random.randint(1000, 1000000)
            
            data.append({
                'symbol': stock_symbol,
                'date': date,
                'price': price,
                'volume': volume
            })
    
    return pd.DataFrame(data)

def calculate_moving_averages_slow(df):
    """SLOW: Calculate moving averages using loops - PERFORMANCE BOTTLENECK"""
    print("Calculating moving averages (slow method)...")
    start_time = time.time()
    
    results = []
    
    # Group by symbol - inefficient way
    symbols = df['symbol'].unique()
    
    for symbol in symbols:
        symbol_data = df[df['symbol'] == symbol].copy()
        symbol_data = symbol_data.sort_values('date')
        
        # Calculate moving averages using loops - VERY SLOW
        ma_5 = []
        ma_20 = []
        ma_50 = []
        
        for i in range(len(symbol_data)):
            # 5-day moving average
            if i >= 4:
                ma_5_val = sum(symbol_data.iloc[i-4:i+1]['price']) / 5
            else:
                ma_5_val = symbol_data.iloc[i]['price']
            ma_5.append(ma_5_val)
            
            # 20-day moving average
            if i >= 19:
                ma_20_val = sum(symbol_data.iloc[i-19:i+1]['price']) / 20
            else:
                ma_20_val = symbol_data.iloc[i]['price']
            ma_20.append(ma_20_val)
            
            # 50-day moving average
            if i >= 49:
                ma_50_val = sum(symbol_data.iloc[i-49:i+1]['price']) / 50
            else:
                ma_50_val = symbol_data.iloc[i]['price']
            ma_50.append(ma_50_val)
        
        symbol_data['ma_5'] = ma_5
        symbol_data['ma_20'] = ma_20
        symbol_data['ma_50'] = ma_50
        
        results.append(symbol_data)
    
    final_df = pd.concat(results, ignore_index=True)
    
    end_time = time.time()
    print(f"Moving averages calculation took: {end_time - start_time:.2f} seconds")
    
    return final_df

def calculate_volatility_slow(df):
    """SLOW: Calculate volatility using inefficient methods"""
    print("Calculating volatility (slow method)...")
    start_time = time.time()
    
    results = []
    symbols = df['symbol'].unique()
    
    for symbol in symbols:
        symbol_data = df[df['symbol'] == symbol].copy()
        symbol_data = symbol_data.sort_values('date')
        
        # Calculate daily returns inefficiently
        daily_returns = []
        for i in range(1, len(symbol_data)):
            prev_price = symbol_data.iloc[i-1]['price']
            curr_price = symbol_data.iloc[i]['price']
            return_val = (curr_price - prev_price) / prev_price
            daily_returns.append(return_val)
        
        # Add first day with 0 return
        daily_returns.insert(0, 0)
        symbol_data['daily_return'] = daily_returns
        
        # Calculate rolling volatility using loops
        volatility_20 = []
        for i in range(len(symbol_data)):
            if i >= 19:
                returns_window = symbol_data.iloc[i-19:i+1]['daily_return'].tolist()
                vol = np.std(returns_window) * np.sqrt(252)  # Annualized
            else:
                vol = 0
            volatility_20.append(vol)
        
        symbol_data['volatility_20'] = volatility_20
        results.append(symbol_data)
    
    final_df = pd.concat(results, ignore_index=True)
    
    end_time = time.time()
    print(f"Volatility calculation took: {end_time - start_time:.2f} seconds")
    
    return final_df

def find_trading_signals_slow(df):
    """SLOW: Find trading signals using inefficient loops"""
    print("Finding trading signals (slow method)...")
    start_time = time.time()
    
    signals = []
    symbols = df['symbol'].unique()
    
    for symbol in symbols:
        symbol_data = df[df['symbol'] == symbol].copy()
        symbol_data = symbol_data.sort_values('date')
        
        for i in range(len(symbol_data)):
            row = symbol_data.iloc[i]
            
            # Golden cross signal (MA5 crosses above MA20)
            signal = 'HOLD'
            if i > 0:
                prev_row = symbol_data.iloc[i-1]
                
                # Check for golden cross
                if (row['ma_5'] > row['ma_20'] and 
                    prev_row['ma_5'] <= prev_row['ma_20']):
                    signal = 'BUY'
                
                # Check for death cross
                elif (row['ma_5'] < row['ma_20'] and 
                      prev_row['ma_5'] >= prev_row['ma_20']):
                    signal = 'SELL'
            
            signals.append(signal)
    
    df['signal'] = signals
    
    end_time = time.time()
    print(f"Signal calculation took: {end_time - start_time:.2f} seconds")
    
    return df

def calculate_portfolio_metrics_slow(df):
    """SLOW: Calculate portfolio-level metrics inefficiently"""
    print("Calculating portfolio metrics (slow method)...")
    start_time = time.time()
    
    # Calculate equal-weighted portfolio returns by date
    dates = sorted(df['date'].unique())
    portfolio_returns = []
    
    for date in dates:
        date_data = df[df['date'] == date]
        
        # Calculate average return for this date (inefficient)
        total_return = 0
        count = 0
        for _, row in date_data.iterrows():
            total_return += row['daily_return']
            count += 1
        
        if count > 0:
            avg_return = total_return / count
        else:
            avg_return = 0
        
        portfolio_returns.append({
            'date': date,
            'portfolio_return': avg_return
        })
    
    portfolio_df = pd.DataFrame(portfolio_returns)
    
    # Calculate cumulative returns inefficiently
    cumulative_returns = []
    cumulative = 1.0
    
    for _, row in portfolio_df.iterrows():
        cumulative *= (1 + row['portfolio_return'])
        cumulative_returns.append(cumulative - 1)
    
    portfolio_df['cumulative_return'] = cumulative_returns
    
    end_time = time.time()
    print(f"Portfolio metrics calculation took: {end_time - start_time:.2f} seconds")
    
    return portfolio_df

def main():
    """Main function to run the slow analysis"""
    print("Starting slow stock price analysis...")
    total_start = time.time()
    
    # Generate sample data
    df = generate_sample_data(n_stocks=50, n_days=500)  # Smaller dataset for demo
    
    # Calculate moving averages (slow)
    df = calculate_moving_averages_slow(df)
    
    # Calculate volatility (slow)
    df = calculate_volatility_slow(df)
    
    # Find trading signals (slow)
    df = find_trading_signals_slow(df)
    
    # Calculate portfolio metrics (slow)
    portfolio_df = calculate_portfolio_metrics_slow(df)
    
    # Save results
    df.to_csv('stock_analysis_results_slow.csv', index=False)
    portfolio_df.to_csv('portfolio_results_slow.csv', index=False)
    
    total_end = time.time()
    print(f"\nTotal execution time: {total_end - total_start:.2f} seconds")
    print("Analysis complete. Results saved to CSV files.")
    
    # Display sample results
    print("\nSample results:")
    print(df.head(10))
    print(f"\nTotal signals generated: {len(df[df['signal'] != 'HOLD'])}")

if __name__ == "__main__":
    main()