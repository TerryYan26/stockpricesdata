"""
Simplified performance profiling script for stock price analysis
"""

import time
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Import both versions
from stock_analysis_slow import (
    generate_sample_data as generate_slow,
    calculate_moving_averages_slow,
    calculate_volatility_slow,
    find_trading_signals_slow,
    calculate_portfolio_metrics_slow
)

from stock_analysis_optimized import (
    generate_sample_data as generate_fast,
    calculate_moving_averages_fast,
    calculate_volatility_fast,
    find_trading_signals_fast,
    calculate_portfolio_metrics_fast,
    optimize_memory_usage
)

def time_function(func, *args, **kwargs):
    """Time a function execution"""
    start_time = time.time()
    result = func(*args, **kwargs)
    end_time = time.time()
    return result, end_time - start_time

def main():
    """Main profiling function"""
    print("Stock Price Analysis - Performance Comparison")
    print("=" * 55)
    
    # Test parameters
    n_stocks = 50
    n_days = 500
    
    print(f"Testing with {n_stocks} stocks over {n_days} days")
    print("=" * 55)
    
    # Generate data for both versions
    print("Generating sample data...")
    df_slow = generate_slow(n_stocks, n_days)
    df_fast = generate_fast(n_stocks, n_days)
    
    results = []
    
    # Test 1: Moving Averages
    print("\n1. Moving Averages Calculation:")
    print("-" * 35)
    _, slow_time = time_function(calculate_moving_averages_slow, df_slow.copy())
    _, fast_time = time_function(calculate_moving_averages_fast, df_fast.copy())
    speedup = slow_time / fast_time
    
    print(f"Slow version:  {slow_time:8.2f} seconds")
    print(f"Fast version:  {fast_time:8.2f} seconds")
    print(f"Speedup:       {speedup:8.1f}x faster")
    
    results.append({
        'Function': 'Moving Averages',
        'Slow_Time': slow_time,
        'Fast_Time': fast_time,
        'Speedup': speedup
    })
    
    # Test 2: Volatility Calculation
    print("\n2. Volatility Calculation:")
    print("-" * 35)
    df_slow_ma = calculate_moving_averages_slow(df_slow.copy())
    df_fast_ma = calculate_moving_averages_fast(df_fast.copy())
    
    _, slow_time = time_function(calculate_volatility_slow, df_slow_ma.copy())
    _, fast_time = time_function(calculate_volatility_fast, df_fast_ma.copy())
    speedup = slow_time / fast_time
    
    print(f"Slow version:  {slow_time:8.2f} seconds")
    print(f"Fast version:  {fast_time:8.2f} seconds")
    print(f"Speedup:       {speedup:8.1f}x faster")
    
    results.append({
        'Function': 'Volatility Calculation',
        'Slow_Time': slow_time,
        'Fast_Time': fast_time,
        'Speedup': speedup
    })
    
    # Test 3: Trading Signals
    print("\n3. Trading Signals:")
    print("-" * 35)
    df_slow_vol = calculate_volatility_slow(df_slow_ma.copy())
    df_fast_vol = calculate_volatility_fast(df_fast_ma.copy())
    
    _, slow_time = time_function(find_trading_signals_slow, df_slow_vol.copy())
    _, fast_time = time_function(find_trading_signals_fast, df_fast_vol.copy())
    speedup = slow_time / fast_time
    
    print(f"Slow version:  {slow_time:8.2f} seconds")
    print(f"Fast version:  {fast_time:8.2f} seconds")
    print(f"Speedup:       {speedup:8.1f}x faster")
    
    results.append({
        'Function': 'Trading Signals',
        'Slow_Time': slow_time,
        'Fast_Time': fast_time,
        'Speedup': speedup
    })
    
    # Test 4: Portfolio Metrics
    print("\n4. Portfolio Metrics:")
    print("-" * 35)
    df_slow_signals = find_trading_signals_slow(df_slow_vol.copy())
    df_fast_signals = find_trading_signals_fast(df_fast_vol.copy())
    
    _, slow_time = time_function(calculate_portfolio_metrics_slow, df_slow_signals.copy())
    _, fast_time = time_function(calculate_portfolio_metrics_fast, df_fast_signals.copy())
    speedup = slow_time / fast_time
    
    print(f"Slow version:  {slow_time:8.2f} seconds")
    print(f"Fast version:  {fast_time:8.2f} seconds")
    print(f"Speedup:       {speedup:8.1f}x faster")
    
    results.append({
        'Function': 'Portfolio Metrics',
        'Slow_Time': slow_time,
        'Fast_Time': fast_time,
        'Speedup': speedup
    })
    
    # Calculate totals
    total_slow = sum(r['Slow_Time'] for r in results)
    total_fast = sum(r['Fast_Time'] for r in results)
    total_speedup = total_slow / total_fast
    
    # Print summary
    print("\n" + "=" * 65)
    print("PERFORMANCE SUMMARY")
    print("=" * 65)
    print(f"{'Function':<20} {'Slow (s)':<10} {'Fast (s)':<10} {'Speedup':<15}")
    print("-" * 65)
    
    for result in results:
        print(f"{result['Function']:<20} {result['Slow_Time']:<10.2f} "
              f"{result['Fast_Time']:<10.2f} {result['Speedup']:<15.1f}x")
    
    print("-" * 65)
    print(f"{'TOTAL':<20} {total_slow:<10.2f} {total_fast:<10.2f} {total_speedup:<15.1f}x")
    print("=" * 65)
    
    # Memory comparison
    print("\n5. Memory Usage Comparison:")
    print("-" * 35)
    slow_memory = df_slow_signals.memory_usage(deep=True).sum() / 1024**2
    df_fast_optimized = optimize_memory_usage(df_fast_signals.copy())
    fast_memory = df_fast_optimized.memory_usage(deep=True).sum() / 1024**2
    memory_reduction = ((slow_memory - fast_memory) / slow_memory * 100)
    
    print(f"Slow version:  {slow_memory:8.2f} MB")
    print(f"Fast version:  {fast_memory:8.2f} MB")
    print(f"Reduction:     {memory_reduction:8.1f}%")
    
    # Save results
    results_df = pd.DataFrame(results)
    results_df.to_csv('performance_results.csv', index=False)
    
    # Create simple visualization
    plt.figure(figsize=(12, 8))
    
    # Subplot 1: Execution times
    plt.subplot(2, 2, 1)
    functions = [r['Function'] for r in results]
    slow_times = [r['Slow_Time'] for r in results]
    fast_times = [r['Fast_Time'] for r in results]
    
    x = np.arange(len(functions))
    width = 0.35
    
    plt.bar(x - width/2, slow_times, width, label='Slow Version', color='red', alpha=0.7)
    plt.bar(x + width/2, fast_times, width, label='Optimized Version', color='green', alpha=0.7)
    
    plt.xlabel('Functions')
    plt.ylabel('Execution Time (seconds)')
    plt.title('Execution Time Comparison')
    plt.xticks(x, [f.replace(' ', '\n') for f in functions], fontsize=8)
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Subplot 2: Speedup factors
    plt.subplot(2, 2, 2)
    speedups = [r['Speedup'] for r in results]
    bars = plt.bar(functions, speedups, color='blue', alpha=0.7)
    
    plt.xlabel('Functions')
    plt.ylabel('Speedup Factor')
    plt.title('Performance Improvement')
    plt.xticks(rotation=45, ha='right', fontsize=8)
    plt.grid(True, alpha=0.3)
    
    # Add values on bars
    for bar, speedup in zip(bars, speedups):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                f'{speedup:.1f}x', ha='center', va='bottom', fontsize=8)
    
    # Subplot 3: Total comparison
    plt.subplot(2, 2, 3)
    categories = ['Total Slow', 'Total Fast']
    times = [total_slow, total_fast]
    colors = ['red', 'green']
    
    bars = plt.bar(categories, times, color=colors, alpha=0.7)
    plt.ylabel('Total Time (seconds)')
    plt.title('Overall Performance')
    plt.grid(True, alpha=0.3)
    
    for bar, time_val in zip(bars, times):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                f'{time_val:.1f}s', ha='center', va='bottom')
    
    # Subplot 4: Memory usage
    plt.subplot(2, 2, 4)
    memory_categories = ['Slow Version', 'Optimized Version']
    memory_values = [slow_memory, fast_memory]
    colors = ['red', 'green']
    
    bars = plt.bar(memory_categories, memory_values, color=colors, alpha=0.7)
    plt.ylabel('Memory Usage (MB)')
    plt.title('Memory Usage Comparison')
    plt.grid(True, alpha=0.3)
    
    for bar, mem_val in zip(bars, memory_values):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                f'{mem_val:.1f}MB', ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig('performance_comparison.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print(f"\nResults saved to:")
    print(f"- performance_results.csv")
    print(f"- performance_comparison.png")
    
    print(f"\nKey Optimization Techniques Used:")
    print(f"✓ Vectorization with NumPy and Pandas")
    print(f"✓ Efficient pandas operations (groupby, transform)")
    print(f"✓ Memory optimization (data type conversion)")
    print(f"✓ Algorithm improvements (built-in methods)")
    print(f"✓ Elimination of nested loops")

if __name__ == "__main__":
    main()