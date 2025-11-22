"""
Optimized stock price data analysis script - AFTER optimization
This script demonstrates performance optimization techniques including:
- Vectorization with NumPy and Pandas
- Efficient pandas operations
- Parallel processing
- Memory optimization
"""

import pandas as pd
import numpy as np
import time
import random
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from multiprocessing import Pool, cpu_count
import warnings
warnings.filterwarnings('ignore')

def generate_sample_data(n_stocks=100, n_days=1000):
    """Generate sample stock price data - OPTIMIZED"""
    print(f"Generating sample data for {n_stocks} stocks over {n_days} days...")
    
    # Vectorized data generation
    np.random.seed(42)  # For reproducible results
    
    # Create date range once
    start_date = datetime(2020, 1, 1)
    dates = pd.date_range(start=start_date, periods=n_days, freq='D')
    
    # Pre-allocate arrays for better memory efficiency
    data_size = n_stocks * n_days
    symbols = np.repeat([f"STOCK_{i:03d}" for i in range(n_stocks)], n_days)
    dates_expanded = np.tile(dates, n_stocks)
    
    # Vectorized price generation with random walks
    base_prices = np.random.uniform(10, 200, n_stocks)
    price_changes = np.random.normal(0, 0.02, data_size).reshape(n_stocks, n_days)
    
    # Calculate cumulative price movements vectorized
    prices = []
    for i in range(n_stocks):
        stock_prices = base_prices[i] * np.cumprod(1 + price_changes[i])
        prices.extend(stock_prices)
    
    volumes = np.random.randint(1000, 1000000, data_size)
    
    # Create DataFrame in one operation
    df = pd.DataFrame({
        'symbol': symbols,
        'date': dates_expanded,
        'price': prices,
        'volume': volumes
    })
    
    return df

def calculate_moving_averages_fast(df):
    """FAST: Calculate moving averages using vectorized pandas operations"""
    print("Calculating moving averages (optimized method)...")
    start_time = time.time()
    
    # Sort once for all symbols
    df = df.sort_values(['symbol', 'date'])
    
    # Vectorized moving averages using pandas rolling window
    df['ma_5'] = df.groupby('symbol')['price'].transform(lambda x: x.rolling(window=5, min_periods=1).mean())
    df['ma_20'] = df.groupby('symbol')['price'].transform(lambda x: x.rolling(window=20, min_periods=1).mean())
    df['ma_50'] = df.groupby('symbol')['price'].transform(lambda x: x.rolling(window=50, min_periods=1).mean())
    
    end_time = time.time()
    print(f"Moving averages calculation took: {end_time - start_time:.2f} seconds")
    
    return df

def calculate_volatility_fast(df):
    """FAST: Calculate volatility using vectorized operations"""
    print("Calculating volatility (optimized method)...")
    start_time = time.time()
    
    # Vectorized daily returns calculation
    df['daily_return'] = df.groupby('symbol')['price'].transform(lambda x: x.pct_change().fillna(0))
    
    # Vectorized rolling volatility (20-day)
    df['volatility_20'] = df.groupby('symbol')['daily_return'].transform(
        lambda x: x.rolling(window=20, min_periods=1).std() * np.sqrt(252)
    )
    
    end_time = time.time()
    print(f"Volatility calculation took: {end_time - start_time:.2f} seconds")
    
    return df

def find_trading_signals_fast(df):
    """FAST: Find trading signals using vectorized operations"""
    print("Finding trading signals (optimized method)...")
    start_time = time.time()
    
    # Vectorized signal calculation
    df['ma_5_prev'] = df.groupby('symbol')['ma_5'].shift(1)
    df['ma_20_prev'] = df.groupby('symbol')['ma_20'].shift(1)
    
    # Vectorized conditions for signals
    golden_cross = (df['ma_5'] > df['ma_20']) & (df['ma_5_prev'] <= df['ma_20_prev'])
    death_cross = (df['ma_5'] < df['ma_20']) & (df['ma_5_prev'] >= df['ma_20_prev'])
    
    # Vectorized signal assignment
    df['signal'] = 'HOLD'
    df.loc[golden_cross, 'signal'] = 'BUY'
    df.loc[death_cross, 'signal'] = 'SELL'
    
    # Clean up temporary columns
    df.drop(['ma_5_prev', 'ma_20_prev'], axis=1, inplace=True)
    
    end_time = time.time()
    print(f"Signal calculation took: {end_time - start_time:.2f} seconds")
    
    return df

def calculate_portfolio_metrics_fast(df):
    """FAST: Calculate portfolio-level metrics using vectorized operations"""
    print("Calculating portfolio metrics (optimized method)...")
    start_time = time.time()
    
    # Vectorized portfolio calculations
    portfolio_df = df.groupby('date').agg({
        'daily_return': 'mean'  # Equal-weighted portfolio return
    }).reset_index()
    
    portfolio_df.rename(columns={'daily_return': 'portfolio_return'}, inplace=True)
    
    # Vectorized cumulative returns
    portfolio_df['cumulative_return'] = (1 + portfolio_df['portfolio_return']).cumprod() - 1
    
    end_time = time.time()
    print(f"Portfolio metrics calculation took: {end_time - start_time:.2f} seconds")
    
    return portfolio_df

def process_symbol_parallel(symbol_data):
    """Helper function for parallel processing of individual symbols"""
    symbol, data = symbol_data
    
    # Sort by date
    data = data.sort_values('date')
    
    # Calculate additional metrics for this symbol
    data['price_change'] = data['price'].pct_change()
    data['volume_ma'] = data['volume'].rolling(window=10, min_periods=1).mean()
    
    # Calculate RSI (Relative Strength Index)
    delta = data['price'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14, min_periods=1).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14, min_periods=1).mean()
    rs = gain / loss
    data['rsi'] = 100 - (100 / (1 + rs))
    
    return data

def calculate_advanced_metrics_parallel(df):
    """PARALLEL: Calculate advanced metrics using multiprocessing"""
    print("Calculating advanced metrics using parallel processing...")
    start_time = time.time()
    
    # Split data by symbol for parallel processing
    symbol_groups = list(df.groupby('symbol'))
    
    # Use multiprocessing for parallel calculation
    n_processes = min(cpu_count(), len(symbol_groups))
    print(f"Using {n_processes} processes for parallel computation...")
    
    with Pool(n_processes) as pool:
        results = pool.map(process_symbol_parallel, symbol_groups)
    
    # Combine results
    df_enhanced = pd.concat(results, ignore_index=True)
    
    end_time = time.time()
    print(f"Advanced metrics calculation took: {end_time - start_time:.2f} seconds")
    
    return df_enhanced

def calculate_correlation_matrix_fast(df):
    """FAST: Calculate correlation matrix using vectorized operations"""
    print("Calculating correlation matrix...")
    start_time = time.time()
    
    # Pivot to get symbols as columns and dates as rows
    price_pivot = df.pivot(index='date', columns='symbol', values='daily_return')
    
    # Vectorized correlation calculation
    correlation_matrix = price_pivot.corr()
    
    end_time = time.time()
    print(f"Correlation matrix calculation took: {end_time - start_time:.2f} seconds")
    
    return correlation_matrix

def optimize_memory_usage(df):
    """Optimize memory usage by converting data types"""
    print("Optimizing memory usage...")
    
    # Convert float64 to float32 where appropriate
    float_cols = df.select_dtypes(include=['float64']).columns
    df[float_cols] = df[float_cols].astype('float32')
    
    # Convert object columns to category where appropriate
    if 'symbol' in df.columns:
        df['symbol'] = df['symbol'].astype('category')
    if 'signal' in df.columns:
        df['signal'] = df['signal'].astype('category')
    
    return df

def profile_performance(func, *args, **kwargs):
    """Profile function performance"""
    start_time = time.time()
    result = func(*args, **kwargs)
    end_time = time.time()
    print(f"{func.__name__} took: {end_time - start_time:.2f} seconds")
    return result

def main():
    """Main function to run the optimized analysis"""
    print("Starting optimized stock price analysis...")
    total_start = time.time()
    
    # Generate sample data
    df = generate_sample_data(n_stocks=100, n_days=1000)  # Larger dataset
    print(f"Generated data shape: {df.shape}")
    
    # Optimize memory usage
    df = optimize_memory_usage(df)
    
    # Calculate moving averages (fast)
    df = profile_performance(calculate_moving_averages_fast, df)
    
    # Calculate volatility (fast)
    df = profile_performance(calculate_volatility_fast, df)
    
    # Find trading signals (fast)
    df = profile_performance(find_trading_signals_fast, df)
    
    # Calculate advanced metrics using parallel processing
    df = profile_performance(calculate_advanced_metrics_parallel, df)
    
    # Calculate portfolio metrics (fast)
    portfolio_df = profile_performance(calculate_portfolio_metrics_fast, df)
    
    # Calculate correlation matrix
    correlation_matrix = profile_performance(calculate_correlation_matrix_fast, df)
    
    # Save results
    df.to_csv('stock_analysis_results_optimized.csv', index=False)
    portfolio_df.to_csv('portfolio_results_optimized.csv', index=False)
    correlation_matrix.to_csv('correlation_matrix.csv')
    
    total_end = time.time()
    print(f"\nTotal execution time: {total_end - total_start:.2f} seconds")
    print("Optimized analysis complete. Results saved to CSV files.")
    
    # Display sample results and performance metrics
    print("\nSample results:")
    print(df.head(10))
    print(f"\nTotal signals generated: {len(df[df['signal'] != 'HOLD'])}")
    print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    # Performance summary
    print("\nOptimization Summary:")
    print("- Used vectorized pandas operations instead of loops")
    print("- Implemented parallel processing for advanced metrics")
    print("- Optimized memory usage with appropriate data types")
    print("- Used efficient groupby operations")
    print("- Leveraged NumPy for mathematical computations")

if __name__ == "__main__":
    main()