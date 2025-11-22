"""
Performance profiling script for stock price analysis
This script profiles both the slow and optimized versions to identify bottlenecks
"""

import cProfile
import pstats
import io
import time
import psutil
import os
import pandas as pd
import numpy as np
from memory_profiler import memory_usage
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
    calculate_advanced_metrics_parallel,
    optimize_memory_usage
)

def profile_function(func, *args, **kwargs):
    """Profile a function using cProfile"""
    pr = cProfile.Profile()
    pr.enable()
    
    start_time = time.time()
    result = func(*args, **kwargs)
    end_time = time.time()
    
    pr.disable()
    
    # Get profiling results
    s = io.StringIO()
    ps = pstats.Stats(pr, stream=s).sort_stats('cumulative')
    ps.print_stats(10)  # Top 10 functions
    
    return result, end_time - start_time, s.getvalue()

def memory_profile_function(func, *args, **kwargs):
    """Profile memory usage of a function"""
    def wrapper():
        return func(*args, **kwargs)
    
    mem_usage = memory_usage(wrapper, interval=0.1)
    result = func(*args, **kwargs)
    
    return result, max(mem_usage) - min(mem_usage)

def compare_performance():
    """Compare performance between slow and optimized versions"""
    print("Performance Comparison: Slow vs Optimized")
    print("=" * 50)
    
    # Test parameters
    n_stocks = 50
    n_days = 500
    
    results = {
        'function': [],
        'slow_time': [],
        'fast_time': [],
        'speedup': []
    }
    
    # Generate data for both versions
    print("1. Generating sample data...")
    df_slow = generate_slow(n_stocks, n_days)
    df_fast = generate_fast(n_stocks, n_days)
    
    # Test moving averages
    print("\n2. Testing Moving Averages...")
    _, slow_time, slow_profile = profile_function(calculate_moving_averages_slow, df_slow.copy())
    _, fast_time, fast_profile = profile_function(calculate_moving_averages_fast, df_fast.copy())
    
    results['function'].append('Moving Averages')
    results['slow_time'].append(slow_time)
    results['fast_time'].append(fast_time)
    results['speedup'].append(slow_time / fast_time)
    
    print(f"Slow version: {slow_time:.2f}s")
    print(f"Fast version: {fast_time:.2f}s")
    print(f"Speedup: {slow_time/fast_time:.1f}x")
    
    # Test volatility calculation
    print("\n3. Testing Volatility Calculation...")
    df_slow_ma = calculate_moving_averages_slow(df_slow.copy())
    df_fast_ma = calculate_moving_averages_fast(df_fast.copy())
    
    _, slow_time, _ = profile_function(calculate_volatility_slow, df_slow_ma.copy())
    _, fast_time, _ = profile_function(calculate_volatility_fast, df_fast_ma.copy())
    
    results['function'].append('Volatility Calculation')
    results['slow_time'].append(slow_time)
    results['fast_time'].append(fast_time)
    results['speedup'].append(slow_time / fast_time)
    
    print(f"Slow version: {slow_time:.2f}s")
    print(f"Fast version: {fast_time:.2f}s")
    print(f"Speedup: {slow_time/fast_time:.1f}x")
    
    # Test trading signals
    print("\n4. Testing Trading Signals...")
    df_slow_vol = calculate_volatility_slow(df_slow_ma.copy())
    df_fast_vol = calculate_volatility_fast(df_fast_ma.copy())
    
    _, slow_time, _ = profile_function(find_trading_signals_slow, df_slow_vol.copy())
    _, fast_time, _ = profile_function(find_trading_signals_fast, df_fast_vol.copy())
    
    results['function'].append('Trading Signals')
    results['slow_time'].append(slow_time)
    results['fast_time'].append(fast_time)
    results['speedup'].append(slow_time / fast_time)
    
    print(f"Slow version: {slow_time:.2f}s")
    print(f"Fast version: {fast_time:.2f}s")
    print(f"Speedup: {slow_time/fast_time:.1f}x")
    
    # Test portfolio metrics
    print("\n5. Testing Portfolio Metrics...")
    df_slow_signals = find_trading_signals_slow(df_slow_vol.copy())
    df_fast_signals = find_trading_signals_fast(df_fast_vol.copy())
    
    _, slow_time, _ = profile_function(calculate_portfolio_metrics_slow, df_slow_signals.copy())
    _, fast_time, _ = profile_function(calculate_portfolio_metrics_fast, df_fast_signals.copy())
    
    results['function'].append('Portfolio Metrics')
    results['slow_time'].append(slow_time)
    results['fast_time'].append(fast_time)
    results['speedup'].append(slow_time / fast_time)
    
    print(f"Slow version: {slow_time:.2f}s")
    print(f"Fast version: {fast_time:.2f}s")
    print(f"Speedup: {slow_time/fast_time:.1f}x")
    
    # Create results DataFrame
    results_df = pd.DataFrame(results)
    
    # Calculate memory usage
    print("\n6. Memory Usage Comparison...")
    
    # Memory usage for slow version
    slow_memory = df_slow_signals.memory_usage(deep=True).sum() / 1024**2
    
    # Memory usage for optimized version
    df_fast_optimized = optimize_memory_usage(df_fast_signals.copy())
    fast_memory = df_fast_optimized.memory_usage(deep=True).sum() / 1024**2
    
    print(f"Slow version memory: {slow_memory:.2f} MB")
    print(f"Fast version memory: {fast_memory:.2f} MB")
    print(f"Memory reduction: {((slow_memory - fast_memory) / slow_memory * 100):.1f}%")
    
    # Print summary table
    print("\n" + "="*70)
    print("PERFORMANCE SUMMARY")
    print("="*70)
    print(f"{'Function':<20} {'Slow (s)':<10} {'Fast (s)':<10} {'Speedup':<10}")
    print("-" * 70)
    
    total_slow = 0
    total_fast = 0
    
    for _, row in results_df.iterrows():
        print(f"{row['function']:<20} {row['slow_time']:<10.2f} {row['fast_time']:<10.2f} {row['speedup']:<10.1f}x")
        total_slow += row['slow_time']
        total_fast += row['fast_time']
    
    print("-" * 70)
    print(f"{'TOTAL':<20} {total_slow:<10.2f} {total_fast:<10.2f} {total_slow/total_fast:<10.1f}x")
    
    # Save results
    results_df.to_csv('performance_comparison.csv', index=False)
    
    return results_df

def detailed_profiling():
    """Perform detailed profiling of the slow version to identify bottlenecks"""
    print("\nDetailed Profiling of Slow Version")
    print("=" * 40)
    
    # Generate small dataset for detailed profiling
    df = generate_slow(20, 200)
    
    # Profile moving averages in detail
    print("\nProfiling Moving Averages (Top bottlenecks):")
    _, _, profile_output = profile_function(calculate_moving_averages_slow, df.copy())
    print(profile_output)
    
    return profile_output

def create_performance_visualization(results_df):
    """Create visualization of performance comparison"""
    print("\nCreating performance visualization...")
    
    # Create comparison chart
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Execution time comparison
    x = range(len(results_df))
    width = 0.35
    
    ax1.bar([i - width/2 for i in x], results_df['slow_time'], width, 
            label='Slow Version', color='red', alpha=0.7)
    ax1.bar([i + width/2 for i in x], results_df['fast_time'], width, 
            label='Optimized Version', color='green', alpha=0.7)
    
    ax1.set_xlabel('Functions')
    ax1.set_ylabel('Execution Time (seconds)')
    ax1.set_title('Execution Time Comparison')
    ax1.set_xticks(x)
    ax1.set_xticklabels(results_df['function'], rotation=45, ha='right')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Speedup chart
    ax2.bar(results_df['function'], results_df['speedup'], color='blue', alpha=0.7)
    ax2.set_xlabel('Functions')
    ax2.set_ylabel('Speedup Factor')
    ax2.set_title('Performance Improvement (Speedup)')
    ax2.set_xticklabels(results_df['function'], rotation=45, ha='right')
    ax2.grid(True, alpha=0.3)
    
    # Add speedup values on bars
    for i, v in enumerate(results_df['speedup']):
        ax2.text(i, v + 0.1, f'{v:.1f}x', ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig('performance_comparison.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("Performance visualization saved as 'performance_comparison.png'")

def optimization_tips():
    """Print optimization tips and techniques used"""
    print("\n" + "="*60)
    print("OPTIMIZATION TECHNIQUES DEMONSTRATED")
    print("="*60)
    
    tips = [
        "1. VECTORIZATION with NumPy and Pandas:",
        "   - Replace loops with vectorized operations",
        "   - Use pandas.rolling() instead of manual calculations",
        "   - Use groupby().transform() for group operations",
        "",
        "2. MEMORY OPTIMIZATION:",
        "   - Convert float64 to float32 where precision allows",
        "   - Use categorical data types for strings",
        "   - Pre-allocate arrays when possible",
        "",
        "3. PANDAS OPTIMIZATION:",
        "   - Use .loc/.iloc for indexing instead of chained operations",
        "   - Avoid iterrows() and apply() when vectorized alternatives exist",
        "   - Use efficient aggregation methods",
        "",
        "4. PARALLEL PROCESSING:",
        "   - Use multiprocessing for CPU-intensive tasks",
        "   - Split data by logical groups (e.g., by symbol)",
        "   - Consider Dask for very large datasets",
        "",
        "5. ALGORITHM IMPROVEMENTS:",
        "   - Use built-in pandas methods (pct_change, rolling, etc.)",
        "   - Minimize data copying with inplace operations",
        "   - Sort data once and reuse",
        "",
        "6. PROFILING AND MONITORING:",
        "   - Use cProfile to identify bottlenecks",
        "   - Monitor memory usage with memory_profiler",
        "   - Profile with realistic data sizes"
    ]
    
    for tip in tips:
        print(tip)

def main():
    """Main profiling function"""
    print("Stock Price Analysis - Performance Profiling")
    print("=" * 50)
    
    # Compare performance
    results_df = compare_performance()
    
    # Detailed profiling
    detailed_profiling()
    
    # Create visualization
    create_performance_visualization(results_df)
    
    # Print optimization tips
    optimization_tips()
    
    print(f"\nProfiling complete! Check the generated files:")
    print("- performance_comparison.csv")
    print("- performance_comparison.png")

if __name__ == "__main__":
    main()