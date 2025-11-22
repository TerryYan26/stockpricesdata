"""
Complete Stock Price Analysis Optimization Demonstration
========================================================

This script demonstrates the complete process of optimizing a slow data analysis script.
It shows before/after comparisons and explains each optimization technique.
"""

import time
import pandas as pd
import numpy as np

def demonstrate_optimization_techniques():
    """Demonstrate specific optimization techniques with examples"""
    
    print("🚀 STOCK PRICE DATA ANALYSIS OPTIMIZATION DEMO")
    print("=" * 55)
    
    # Create sample data for demonstrations
    n_stocks = 20
    n_days = 100
    
    # Generate sample data
    dates = pd.date_range('2023-01-01', periods=n_days)
    data = []
    
    for stock_id in range(n_stocks):
        for day, date in enumerate(dates):
            data.append({
                'symbol': f'STOCK_{stock_id:02d}',
                'date': date,
                'price': 100 + np.random.randn() * 5 + day * 0.1,
                'volume': np.random.randint(1000, 100000)
            })
    
    df = pd.DataFrame(data)
    print(f"Sample dataset: {len(df)} rows, {len(df.columns)} columns")
    print(f"Stocks: {n_stocks}, Days: {n_days}")
    
    print("\n" + "=" * 55)
    print("OPTIMIZATION TECHNIQUE 1: LOOP ELIMINATION")
    print("=" * 55)
    
    # Demonstration 1: Moving Average Calculation
    print("\n📊 Moving Average Calculation:")
    print("-" * 35)
    
    # SLOW METHOD: Using loops
    def calculate_ma_slow(group_data):
        ma_values = []
        for i in range(len(group_data)):
            if i >= 4:
                ma_val = group_data.iloc[i-4:i+1]['price'].mean()
            else:
                ma_val = group_data.iloc[i]['price']
            ma_values.append(ma_val)
        return ma_values
    
    start_time = time.time()
    df_slow = df.copy()
    for symbol in df_slow['symbol'].unique():
        mask = df_slow['symbol'] == symbol
        symbol_data = df_slow[mask].sort_values('date')
        df_slow.loc[mask, 'ma_5_slow'] = calculate_ma_slow(symbol_data)
    slow_time = time.time() - start_time
    
    # FAST METHOD: Using pandas vectorization
    start_time = time.time()
    df_fast = df.copy().sort_values(['symbol', 'date'])
    df_fast['ma_5_fast'] = df_fast.groupby('symbol')['price'].transform(
        lambda x: x.rolling(window=5, min_periods=1).mean()
    )
    fast_time = time.time() - start_time
    
    print(f"❌ SLOW (loops):        {slow_time:.4f} seconds")
    print(f"✅ FAST (vectorized):   {fast_time:.4f} seconds")
    print(f"🎯 Speedup:             {slow_time/fast_time:.1f}x faster")
    
    print("\n" + "=" * 55)
    print("OPTIMIZATION TECHNIQUE 2: MEMORY EFFICIENCY")
    print("=" * 55)
    
    print("\n💾 Memory Usage Optimization:")
    print("-" * 35)
    
    # Before optimization
    df_memory_heavy = df.copy()
    memory_before = df_memory_heavy.memory_usage(deep=True).sum() / 1024**2
    
    # After optimization
    df_memory_optimized = df.copy()
    df_memory_optimized['symbol'] = df_memory_optimized['symbol'].astype('category')
    df_memory_optimized['price'] = df_memory_optimized['price'].astype('float32')
    df_memory_optimized['volume'] = df_memory_optimized['volume'].astype('int32')
    memory_after = df_memory_optimized.memory_usage(deep=True).sum() / 1024**2
    
    print(f"❌ Before optimization:  {memory_before:.2f} MB")
    print(f"✅ After optimization:   {memory_after:.2f} MB")
    print(f"🎯 Memory reduction:     {((memory_before-memory_after)/memory_before*100):.1f}%")
    
    print("\n" + "=" * 55)
    print("OPTIMIZATION TECHNIQUE 3: VECTORIZED OPERATIONS")
    print("=" * 55)
    
    print("\n📈 Daily Returns Calculation:")
    print("-" * 35)
    
    # SLOW METHOD: Manual calculation
    start_time = time.time()
    returns_slow = []
    for symbol in df['symbol'].unique():
        symbol_data = df[df['symbol'] == symbol].sort_values('date')
        symbol_returns = [0]  # First day has no return
        for i in range(1, len(symbol_data)):
            prev_price = symbol_data.iloc[i-1]['price']
            curr_price = symbol_data.iloc[i]['price']
            ret = (curr_price - prev_price) / prev_price
            symbol_returns.append(ret)
        returns_slow.extend(symbol_returns)
    slow_time = time.time() - start_time
    
    # FAST METHOD: Vectorized calculation
    start_time = time.time()
    df_sorted = df.sort_values(['symbol', 'date'])
    returns_fast = df_sorted.groupby('symbol')['price'].pct_change().fillna(0).tolist()
    fast_time = time.time() - start_time
    
    print(f"❌ SLOW (manual loops):  {slow_time:.4f} seconds")
    print(f"✅ FAST (pct_change):    {fast_time:.4f} seconds")
    print(f"🎯 Speedup:              {slow_time/fast_time:.1f}x faster")
    
    print("\n" + "=" * 55)
    print("OPTIMIZATION TECHNIQUE 4: EFFICIENT AGGREGATION")
    print("=" * 55)
    
    print("\n📊 Portfolio Metrics Calculation:")
    print("-" * 35)
    
    # Add returns to dataframe
    df_with_returns = df.sort_values(['symbol', 'date'])
    df_with_returns['daily_return'] = df_with_returns.groupby('symbol')['price'].pct_change().fillna(0)
    
    # SLOW METHOD: Manual aggregation
    start_time = time.time()
    portfolio_returns_slow = []
    for date in df_with_returns['date'].unique():
        date_data = df_with_returns[df_with_returns['date'] == date]
        avg_return = date_data['daily_return'].sum() / len(date_data)
        portfolio_returns_slow.append(avg_return)
    slow_time = time.time() - start_time
    
    # FAST METHOD: Vectorized aggregation
    start_time = time.time()
    portfolio_fast = df_with_returns.groupby('date')['daily_return'].mean().tolist()
    fast_time = time.time() - start_time
    
    print(f"❌ SLOW (manual agg):    {slow_time:.4f} seconds")
    print(f"✅ FAST (groupby):       {fast_time:.4f} seconds")
    print(f"🎯 Speedup:              {slow_time/fast_time:.1f}x faster")
    
    print("\n" + "=" * 55)
    print("OPTIMIZATION SUMMARY")
    print("=" * 55)
    
    optimization_tips = [
        "\n🔧 KEY OPTIMIZATION TECHNIQUES:",
        "",
        "1. 🚫 ELIMINATE LOOPS:",
        "   • Replace for/while loops with vectorized operations",
        "   • Use pandas.rolling(), groupby(), transform()",
        "   • Leverage NumPy's broadcasting capabilities",
        "",
        "2. 💾 OPTIMIZE MEMORY:",
        "   • Use appropriate data types (float32 vs float64)",
        "   • Convert strings to categorical data",
        "   • Use chunking for very large datasets",
        "",
        "3. ⚡ VECTORIZE OPERATIONS:",
        "   • Use pandas built-in methods (pct_change, diff, etc.)",
        "   • Apply NumPy functions to entire arrays",
        "   • Avoid apply() when vectorized alternatives exist",
        "",
        "4. 🎯 EFFICIENT ALGORITHMS:",
        "   • Use groupby() for group operations",
        "   • Sort data once, reuse multiple times",
        "   • Cache intermediate results",
        "",
        "5. 🔄 PARALLEL PROCESSING:",
        "   • Use multiprocessing for independent operations",
        "   • Consider Dask for distributed computing",
        "   • Utilize all available CPU cores",
        "",
        "6. 📊 PROFILING & MONITORING:",
        "   • Use cProfile to identify bottlenecks",
        "   • Monitor memory usage with memory_profiler",
        "   • Benchmark different approaches"
    ]
    
    for tip in optimization_tips:
        print(tip)
    
    print("\n" + "=" * 55)
    print("NEXT STEPS")
    print("=" * 55)
    
    next_steps = [
        "\n📋 TO APPLY THESE OPTIMIZATIONS:",
        "",
        "1. 🔍 PROFILE YOUR CODE:",
        "   python -m cProfile your_script.py",
        "",
        "2. 🎯 IDENTIFY BOTTLENECKS:",
        "   • Look for functions taking most time",
        "   • Check for nested loops",
        "   • Monitor memory usage patterns",
        "",
        "3. 🚀 OPTIMIZE STEP BY STEP:",
        "   • Start with biggest time consumers",
        "   • Test each optimization individually",
        "   • Measure improvement after each change",
        "",
        "4. ✅ VALIDATE RESULTS:",
        "   • Ensure optimized code produces same results",
        "   • Test with different data sizes",
        "   • Monitor for any accuracy issues",
        "",
        "📁 EXAMPLE FILES IN THIS PROJECT:",
        "   • stock_analysis_slow.py      (Before optimization)",
        "   • stock_analysis_optimized.py (After optimization)", 
        "   • simple_profiler.py          (Performance comparison)",
        "   • performance_results.csv     (Benchmark results)"
    ]
    
    for step in next_steps:
        print(step)

if __name__ == "__main__":
    demonstrate_optimization_techniques()