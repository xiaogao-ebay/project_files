"""
Analysis script to compute week-over-week changes and contribution to growth (CTG)
for export transaction data.
"""
import pandas as pd
import numpy as np
from pathlib import Path


def load_data(filepath='data/transactions_sample.csv'):
    """Load transaction data from CSV."""
    df = pd.read_csv(filepath)
    df['RETAIL_WK_END_DATE'] = pd.to_datetime(df['RETAIL_WK_END_DATE'])
    return df


def compute_week_over_week_changes(df):
    """
    Compute week-over-week changes for transactions_count and gmv_usd.
    
    Returns a dataframe with current week, prior week, and delta metrics.
    """
    # Sort by date to ensure proper ordering
    df = df.sort_values('RETAIL_WK_END_DATE')
    
    # Define grouping dimensions (all except date and metrics)
    dimensions = ['VERTICAL', 'C2C_B2C', 'SHIPPING_PROGRAM', 
                  'SHIP_FROM_COUNTRY', 'ORDER_VALUE_BUCKET', 'SHIP_TO_COUNTRY']
    
    # Group by dimensions and date
    grouped = df.groupby(dimensions + ['RETAIL_WK_END_DATE']).agg({
        'transactions_count': 'sum',
        'gmv_usd': 'sum'
    }).reset_index()
    
    # Sort by dimensions and date for proper shift operation
    grouped = grouped.sort_values(dimensions + ['RETAIL_WK_END_DATE'])
    
    # Calculate prior week values by shifting within each dimension group
    grouped['prior_transactions_count'] = grouped.groupby(dimensions)['transactions_count'].shift(1)
    grouped['prior_gmv_usd'] = grouped.groupby(dimensions)['gmv_usd'].shift(1)
    
    # Calculate deltas (changes)
    grouped['delta_transactions'] = grouped['transactions_count'] - grouped['prior_transactions_count']
    grouped['delta_gmv_usd'] = grouped['gmv_usd'] - grouped['prior_gmv_usd']
    
    # Calculate percentage changes
    grouped['pct_change_transactions'] = (
        grouped['delta_transactions'] / grouped['prior_transactions_count'] * 100
    ).replace([np.inf, -np.inf], np.nan)
    
    grouped['pct_change_gmv_usd'] = (
        grouped['delta_gmv_usd'] / grouped['prior_gmv_usd'] * 100
    ).replace([np.inf, -np.inf], np.nan)
    
    return grouped


def compute_contribution_to_growth(df):
    """
    Compute contribution to growth (CTG) for each dimension.
    CTG = Δmetric / Σ|Δmetric|
    """
    # Filter to only rows with valid deltas (where prior week exists)
    valid_df = df[df['prior_transactions_count'].notna()].copy()
    
    if len(valid_df) == 0:
        print("Warning: No valid week-over-week comparisons found.")
        return valid_df
    
    # Calculate total absolute changes across all dimensions
    total_abs_delta_transactions = valid_df['delta_transactions'].abs().sum()
    total_abs_delta_gmv_usd = valid_df['delta_gmv_usd'].abs().sum()
    
    # Calculate CTG for each dimension combination
    valid_df['ctg_transactions'] = (
        valid_df['delta_transactions'] / total_abs_delta_transactions * 100
    ) if total_abs_delta_transactions != 0 else 0
    
    valid_df['ctg_gmv_usd'] = (
        valid_df['delta_gmv_usd'] / total_abs_delta_gmv_usd * 100
    ) if total_abs_delta_gmv_usd != 0 else 0
    
    return valid_df


def identify_drivers_and_draggers(df, metric='ctg_gmv_usd', n=5):
    """
    Identify top N drivers (positive contributors) and draggers (negative contributors).
    """
    # Filter valid CTG values
    valid_df = df[df[metric].notna()].copy()
    
    # Sort by CTG
    sorted_df = valid_df.sort_values(metric, ascending=False)
    
    # Top drivers (positive contributors)
    drivers = sorted_df.head(n)
    
    # Top draggers (negative contributors)
    draggers = sorted_df.tail(n).sort_values(metric)
    
    return drivers, draggers


def format_summary_row(row, dimensions):
    """Format a summary row for display."""
    dim_values = ' | '.join([f"{dim}={row[dim]}" for dim in dimensions])
    return (
        f"{dim_values}\n"
        f"  Week: {row['RETAIL_WK_END_DATE'].strftime('%Y-%m-%d')} | "
        f"Trans: {row['transactions_count']:,.0f} (Δ{row['delta_transactions']:+,.0f}, "
        f"{row['pct_change_transactions']:+.1f}%) | "
        f"GMV: ${row['gmv_usd']:,.2f} (Δ${row['delta_gmv_usd']:+,.2f}, "
        f"{row['pct_change_gmv_usd']:+.1f}%) | "
        f"CTG: {row['ctg_gmv_usd']:+.2f}%"
    )


def main():
    """Main analysis workflow."""
    print("=" * 80)
    print("EXPORT TRANSACTION ANALYSIS - Week-over-Week & Contribution to Growth")
    print("=" * 80)
    
    # Load data
    print("\n1. Loading data from 'data/transactions_sample.csv'...")
    df = load_data()
    print(f"   Loaded {len(df):,} records")
    print(f"   Date range: {df['RETAIL_WK_END_DATE'].min()} to {df['RETAIL_WK_END_DATE'].max()}")
    
    # Compute week-over-week changes
    print("\n2. Computing week-over-week changes...")
    df_wow = compute_week_over_week_changes(df)
    valid_comparisons = df_wow['prior_transactions_count'].notna().sum()
    print(f"   Found {valid_comparisons:,} valid week-over-week comparisons")
    
    # Compute contribution to growth
    print("\n3. Computing contribution to growth (CTG)...")
    df_ctg = compute_contribution_to_growth(df_wow)
    print(f"   Computed CTG for {len(df_ctg):,} dimension combinations")
    
    # Save to both parquet and CSV for compatibility
    print(f"\n4. Saving results...")
    
    # Try to save as parquet if pyarrow is available
    try:
        output_parquet = 'data/ctg_summary.parquet'
        df_ctg.to_parquet(output_parquet, index=False)
        print(f"   Saved {len(df_ctg):,} rows to '{output_parquet}'")
    except ImportError:
        print("   Note: pyarrow not available, skipping parquet output")
    
    # Always save as CSV for maximum compatibility
    output_csv = 'data/ctg_summary.csv'
    df_ctg.to_csv(output_csv, index=False)
    print(f"   Saved {len(df_ctg):,} rows to '{output_csv}'")
    
    # Identify and display top drivers and draggers
    dimensions = ['VERTICAL', 'C2C_B2C', 'SHIPPING_PROGRAM', 
                  'SHIP_FROM_COUNTRY', 'ORDER_VALUE_BUCKET', 'SHIP_TO_COUNTRY']
    
    print("\n" + "=" * 80)
    print("TOP 5 GROWTH DRIVERS (Positive Contributors)")
    print("=" * 80)
    drivers, draggers = identify_drivers_and_draggers(df_ctg, metric='ctg_gmv_usd', n=5)
    
    for idx, (_, row) in enumerate(drivers.iterrows(), 1):
        print(f"\n#{idx}")
        print(format_summary_row(row, dimensions))
    
    print("\n" + "=" * 80)
    print("TOP 5 GROWTH DRAGGERS (Negative Contributors)")
    print("=" * 80)
    
    for idx, (_, row) in enumerate(draggers.iterrows(), 1):
        print(f"\n#{idx}")
        print(format_summary_row(row, dimensions))
    
    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)
    
    # Summary statistics
    print(f"\nTotal CTG (GMV) - Drivers: {drivers['ctg_gmv_usd'].sum():+.2f}%")
    print(f"Total CTG (GMV) - Draggers: {draggers['ctg_gmv_usd'].sum():+.2f}%")
    print(f"\nTotal Delta GMV: ${df_ctg['delta_gmv_usd'].sum():+,.2f}")
    print(f"Total Delta Transactions: {df_ctg['delta_transactions'].sum():+,.0f}")


if __name__ == "__main__":
    main()
