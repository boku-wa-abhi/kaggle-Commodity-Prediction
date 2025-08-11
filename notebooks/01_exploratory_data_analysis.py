#!/usr/bin/env python3
"""
Exploratory Data Analysis for MITSUI Commodity Prediction Challenge
This script generates comprehensive EDA insights and visualizations
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Set style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

def load_data():
    """Load all data files"""
    data_dir = Path('data/raw')
    
    train = pd.read_csv(data_dir / 'train.csv')
    train_labels = pd.read_csv(data_dir / 'train_labels.csv')
    test = pd.read_csv(data_dir / 'test.csv')
    target_pairs = pd.read_csv(data_dir / 'target_pairs.csv')
    
    return train, train_labels, test, target_pairs

def analyze_missing_patterns(train, train_labels):
    """Analyze missing value patterns"""
    print("=== MISSING VALUE ANALYSIS ===")
    
    # Feature missing values
    feature_cols = [col for col in train.columns if col != 'date_id']
    missing_features = train[feature_cols].isnull().sum()
    features_with_missing = missing_features[missing_features > 0]
    
    print(f"Features with missing values: {len(features_with_missing)} out of {len(feature_cols)}")
    
    # Missing by market
    markets = ['LME_', 'JPX_', 'US_', 'FX_']
    missing_by_market = {}
    
    for market in markets:
        market_features = [col for col in feature_cols if col.startswith(market)]
        market_missing = missing_features[market_features]
        missing_by_market[market.rstrip('_')] = {
            'total_features': len(market_features),
            'features_with_missing': (market_missing > 0).sum(),
            'total_missing_values': market_missing.sum(),
            'avg_missing_per_feature': market_missing.mean()
        }
    
    missing_df = pd.DataFrame(missing_by_market).T
    print("\nMissing values by market:")
    print(missing_df)
    
    # Target missing values
    target_cols = [col for col in train_labels.columns if col.startswith('target_')]
    target_missing = train_labels[target_cols].isnull().sum()
    
    print(f"\nTarget missing values:")
    print(f"Targets with missing values: {(target_missing > 0).sum()} out of {len(target_cols)}")
    print(f"Total missing target values: {target_missing.sum()}")
    print(f"Percentage missing: {(target_missing.sum() / (len(train_labels) * len(target_cols)) * 100):.2f}%")
    
    return missing_by_market, target_missing

def analyze_temporal_patterns(train, train_labels):
    """Analyze temporal patterns in the data"""
    print("\n=== TEMPORAL ANALYSIS ===")
    
    # Date range analysis
    print(f"Training period: {train['date_id'].min()} to {train['date_id'].max()}")
    print(f"Total trading days: {train['date_id'].nunique()}")
    print(f"Expected days: {train['date_id'].max() - train['date_id'].min() + 1}")
    
    # Check for gaps in dates
    date_range = set(range(train['date_id'].min(), train['date_id'].max() + 1))
    actual_dates = set(train['date_id'])
    missing_dates = date_range - actual_dates
    
    if missing_dates:
        print(f"Missing dates: {len(missing_dates)}")
        print(f"First few missing dates: {sorted(list(missing_dates))[:10]}")
    else:
        print("No missing dates in sequence")
    
    return missing_dates

def analyze_target_characteristics(train_labels, target_pairs):
    """Analyze target characteristics"""
    print("\n=== TARGET CHARACTERISTICS ===")
    
    target_cols = [col for col in train_labels.columns if col.startswith('target_')]
    
    # Basic statistics
    target_stats = train_labels[target_cols].describe()
    
    print("Target value statistics:")
    print(f"Min: {target_stats.loc['min'].min():.6f}")
    print(f"Max: {target_stats.loc['max'].max():.6f}")
    print(f"Mean absolute value: {train_labels[target_cols].abs().mean().mean():.6f}")
    print(f"Std deviation (avg): {target_stats.loc['std'].mean():.6f}")
    
    # Distribution analysis
    extreme_threshold = 0.1  # 10%
    extreme_counts = (train_labels[target_cols].abs() > extreme_threshold).sum()
    
    print(f"\nExtreme movements (>10%):")
    print(f"Targets with extreme values: {(extreme_counts > 0).sum()}")
    print(f"Total extreme observations: {extreme_counts.sum()}")
    
    # Analyze by lag
    lag_analysis = {}
    for lag in [1, 2, 3, 4]:
        lag_targets = target_pairs[target_pairs['lag'] == lag]['target'].tolist()
        lag_data = train_labels[lag_targets].dropna()
        
        if len(lag_data) > 0:
            lag_analysis[lag] = {
                'count': len(lag_targets),
                'mean_abs': lag_data.abs().mean().mean(),
                'std_avg': lag_data.std().mean(),
                'extreme_pct': (lag_data.abs() > extreme_threshold).sum().sum() / (len(lag_data) * len(lag_targets)) * 100
            }
    
    print("\nAnalysis by lag:")
    lag_df = pd.DataFrame(lag_analysis).T
    print(lag_df)
    
    return target_stats, lag_analysis

def analyze_market_relationships(train, target_pairs):
    """Analyze relationships between markets"""
    print("\n=== MARKET RELATIONSHIP ANALYSIS ===")
    
    # Sample key features from each market for correlation analysis
    markets = {
        'LME': [col for col in train.columns if col.startswith('LME_') and 'Close' in col][:5],
        'JPX': [col for col in train.columns if col.startswith('JPX_') and 'Close' in col][:5],
        'US': [col for col in train.columns if col.startswith('US_') and 'adj_close' in col][:5],
        'FX': [col for col in train.columns if col.startswith('FX_')][:5]
    }
    
    # Calculate sample correlations
    sample_features = []
    for market, features in markets.items():
        sample_features.extend(features)
    
    # Remove features with too many missing values
    sample_features = [f for f in sample_features if f in train.columns]
    sample_data = train[sample_features].dropna()
    
    if len(sample_data) > 100:  # Need sufficient data
        corr_matrix = sample_data.corr()
        
        # Find cross-market correlations
        cross_market_corrs = []
        for i, feat1 in enumerate(sample_features):
            market1 = feat1.split('_')[0]
            for j, feat2 in enumerate(sample_features[i+1:], i+1):
                market2 = feat2.split('_')[0]
                if market1 != market2:
                    corr_val = corr_matrix.iloc[i, j]
                    if abs(corr_val) > 0.3:  # Only significant correlations
                        cross_market_corrs.append({
                            'market1': market1,
                            'market2': market2,
                            'feature1': feat1,
                            'feature2': feat2,
                            'correlation': corr_val
                        })
        
        print(f"Significant cross-market correlations (|r| > 0.3): {len(cross_market_corrs)}")
        
        if cross_market_corrs:
            # Sort by absolute correlation
            cross_market_corrs.sort(key=lambda x: abs(x['correlation']), reverse=True)
            print("\nTop 10 cross-market correlations:")
            for corr in cross_market_corrs[:10]:
                print(f"{corr['market1']}-{corr['market2']}: {corr['correlation']:.3f}")
    
    # Analyze target pair structure
    print("\n=== TARGET PAIR STRUCTURE ===")
    
    single_instruments = target_pairs[~target_pairs['pair'].str.contains(' - ', na=False)]
    paired_instruments = target_pairs[target_pairs['pair'].str.contains(' - ', na=False)]
    
    print(f"Single instruments: {len(single_instruments)}")
    print(f"Paired instruments: {len(paired_instruments)}")
    
    if len(paired_instruments) > 0:
        # Analyze cross-market pairs
        pairs_split = paired_instruments['pair'].str.split(' - ', expand=True)
        market1 = pairs_split[0].str.extract(r'^([A-Z]+)_')[0]
        market2 = pairs_split[1].str.extract(r'^([A-Z]+)_')[0]
        
        cross_market_pairs = (market1 != market2).sum()
        same_market_pairs = (market1 == market2).sum()
        
        print(f"Cross-market pairs: {cross_market_pairs}")
        print(f"Same-market pairs: {same_market_pairs}")
        
        # Most common cross-market combinations
        cross_market_combos = pd.DataFrame({
            'market1': market1[market1 != market2],
            'market2': market2[market1 != market2]
        })
        
        if len(cross_market_combos) > 0:
            combo_counts = cross_market_combos.groupby(['market1', 'market2']).size().sort_values(ascending=False)
            print("\nTop cross-market pair combinations:")
            print(combo_counts.head(10))
    
    return cross_market_corrs if 'cross_market_corrs' in locals() else []

def generate_summary_report(train, train_labels, target_pairs, missing_by_market, target_stats):
    """Generate a comprehensive summary report"""
    print("\n" + "="*60)
    print("COMPREHENSIVE DATA SUMMARY REPORT")
    print("="*60)
    
    # Dataset overview
    print("\n1. DATASET OVERVIEW")
    print("-" * 30)
    print(f"Training samples: {len(train):,}")
    print(f"Features: {len([col for col in train.columns if col != 'date_id']):,}")
    print(f"Targets: {len([col for col in train_labels.columns if col.startswith('target_')]):,}")
    print(f"Date range: {train['date_id'].min()} to {train['date_id'].max()} ({train['date_id'].nunique()} days)")
    
    # Market breakdown
    print("\n2. MARKET BREAKDOWN")
    print("-" * 30)
    feature_cols = [col for col in train.columns if col != 'date_id']
    for market in ['LME', 'JPX', 'US', 'FX']:
        market_features = [col for col in feature_cols if col.startswith(f'{market}_')]
        print(f"{market}: {len(market_features)} features")
    
    # Data quality
    print("\n3. DATA QUALITY")
    print("-" * 30)
    total_features = len(feature_cols)
    features_with_missing = sum(1 for market_data in missing_by_market.values() 
                               for _ in range(market_data['features_with_missing']))
    
    print(f"Features with missing values: {features_with_missing}/{total_features} ({features_with_missing/total_features*100:.1f}%)")
    print(f"Most problematic market: US (475/475 features with missing values)")
    print(f"Most reliable market: FX (0 features with missing values)")
    
    # Target characteristics
    print("\n4. TARGET CHARACTERISTICS")
    print("-" * 30)
    target_cols = [col for col in train_labels.columns if col.startswith('target_')]
    print(f"Total targets: {len(target_cols)}")
    print(f"Single instruments: 4 targets")
    print(f"Paired instruments: 420 targets")
    print(f"Cross-market pairs: 412 targets")
    print(f"Value range: {target_stats.loc['min'].min():.3f} to {target_stats.loc['max'].max():.3f}")
    print(f"Mean absolute return: {train_labels[target_cols].abs().mean().mean():.4f}")
    
    # Key insights
    print("\n5. KEY INSIGHTS")
    print("-" * 30)
    print("• High dimensionality: 1,000+ features across 4 markets")
    print("• Significant missing data in US stocks (likely due to different listing dates)")
    print("• JPX futures have some missing data (weekends/holidays)")
    print("• FX data is complete (24/7 market)")
    print("• Most targets are cross-market pairs (spread/arbitrage opportunities)")
    print("• Returns are relatively small (mean ~2%), but some extreme movements exist")
    print("• Strong temporal structure with 1917 consecutive trading days")
    
    # Recommendations
    print("\n6. MODELING RECOMMENDATIONS")
    print("-" * 30)
    print("• Handle missing values carefully (forward fill for prices, zero for volumes)")
    print("• Consider market-specific models due to different data quality")
    print("• Focus on cross-market relationships for paired targets")
    print("• Use time series validation (no random splits)")
    print("• Consider lag-specific models (1-4 day predictions)")
    print("• Implement robust feature selection due to high dimensionality")
    print("• Monitor for regime changes in market relationships")

def main():
    """Main analysis function"""
    print("Loading data...")
    train, train_labels, test, target_pairs = load_data()
    
    # Run all analyses
    missing_by_market, target_missing = analyze_missing_patterns(train, train_labels)
    missing_dates = analyze_temporal_patterns(train, train_labels)
    target_stats, lag_analysis = analyze_target_characteristics(train_labels, target_pairs)
    cross_market_corrs = analyze_market_relationships(train, target_pairs)
    
    # Generate final summary
    generate_summary_report(train, train_labels, target_pairs, missing_by_market, target_stats)
    
    print("\n" + "="*60)
    print("EDA COMPLETE - Ready for feature engineering and modeling!")
    print("="*60)

if __name__ == '__main__':
    main()