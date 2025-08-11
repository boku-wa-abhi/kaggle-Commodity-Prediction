#!/usr/bin/env python3
"""
Target Analysis Script for MITSUI Commodity Prediction Challenge
"""

import pandas as pd
import numpy as np
from pathlib import Path

def main():
    # Load data
    data_dir = Path('data/raw')
    target_pairs = pd.read_csv(data_dir / 'target_pairs.csv')
    train_labels = pd.read_csv(data_dir / 'train_labels.csv')
    
    print('=== TARGET PAIRS DETAILED ANALYSIS ===')
    print(f'Total targets: {len(target_pairs)}')
    
    # Analyze the pair column structure
    print('\n=== PAIR STRUCTURE ANALYSIS ===')
    
    # Count single instruments vs pairs
    single_instruments = target_pairs[~target_pairs['pair'].str.contains(' - ', na=False)]
    paired_instruments = target_pairs[target_pairs['pair'].str.contains(' - ', na=False)]
    
    print(f'Single instruments: {len(single_instruments)}')
    print(f'Paired instruments: {len(paired_instruments)}')
    
    print('\n=== SINGLE INSTRUMENT BREAKDOWN ===')
    if len(single_instruments) > 0:
        # Extract market prefixes for single instruments
        single_markets = single_instruments['pair'].str.extract(r'^([A-Z]+)_')[0].value_counts()
        print('Single instruments by market:')
        print(single_markets)
        
        print('\nSample single instruments:')
        print(single_instruments[['target', 'lag', 'pair']].head(10).to_string(index=False))
    
    print('\n=== PAIRED INSTRUMENT BREAKDOWN ===')
    if len(paired_instruments) > 0:
        # Split pairs and analyze
        pairs_split = paired_instruments['pair'].str.split(' - ', expand=True)
        pairs_split.columns = ['instrument1', 'instrument2']
        
        # Extract market prefixes
        market1 = pairs_split['instrument1'].str.extract(r'^([A-Z]+)_')[0]
        market2 = pairs_split['instrument2'].str.extract(r'^([A-Z]+)_')[0]
        
        # Cross-market pairs
        cross_market = market1 != market2
        same_market = market1 == market2
        
        print(f'Cross-market pairs: {cross_market.sum()}')
        print(f'Same-market pairs: {same_market.sum()}')
        
        print('\nCross-market pair combinations:')
        cross_market_combos = pd.DataFrame({
            'market1': market1[cross_market],
            'market2': market2[cross_market]
        })
        cross_market_counts = cross_market_combos.groupby(['market1', 'market2']).size().reset_index(name='count')
        print(cross_market_counts.to_string(index=False))
        
        print('\nSample paired instruments:')
        print(paired_instruments[['target', 'lag', 'pair']].head(10).to_string(index=False))
    
    print('\n=== LAG ANALYSIS BY INSTRUMENT TYPE ===')
    print('Lag distribution for single instruments:')
    if len(single_instruments) > 0:
        print(single_instruments['lag'].value_counts().sort_index())
    
    print('\nLag distribution for paired instruments:')
    if len(paired_instruments) > 0:
        print(paired_instruments['lag'].value_counts().sort_index())
    
    print('\n=== TARGET STATISTICS ===')
    target_cols = [col for col in train_labels.columns if col.startswith('target_')]
    
    # Calculate basic statistics for targets
    target_stats = train_labels[target_cols].describe()
    
    print('Target value ranges:')
    print(f'Min value across all targets: {train_labels[target_cols].min().min():.6f}')
    print(f'Max value across all targets: {train_labels[target_cols].max().max():.6f}')
    print(f'Mean absolute value: {train_labels[target_cols].abs().mean().mean():.6f}')
    
    # Check for extreme values
    extreme_threshold = 0.1  # 10% return
    extreme_counts = (train_labels[target_cols].abs() > extreme_threshold).sum()
    print(f'\nTargets with extreme values (>10%): {(extreme_counts > 0).sum()}')
    
    if (extreme_counts > 0).sum() > 0:
        print('Top 10 targets with most extreme values:')
        print(extreme_counts.sort_values(ascending=False).head(10))
    
    print('\n=== MISSING VALUE PATTERNS ===')
    missing_by_target = train_labels[target_cols].isnull().sum()
    
    print(f'Targets with no missing values: {(missing_by_target == 0).sum()}')
    print(f'Targets with some missing values: {(missing_by_target > 0).sum()}')
    
    if (missing_by_target > 0).sum() > 0:
        print('\nMissing value distribution:')
        missing_ranges = pd.cut(missing_by_target[missing_by_target > 0], 
                               bins=[0, 50, 100, 200, 500, 1000], 
                               labels=['1-50', '51-100', '101-200', '201-500', '500+'])
        print(missing_ranges.value_counts())
    
    print('\n=== CORRELATION ANALYSIS SAMPLE ===')
    # Sample correlation analysis for first 20 targets (to avoid memory issues)
    sample_targets = target_cols[:20]
    sample_data = train_labels[sample_targets].dropna()
    
    if len(sample_data) > 0:
        corr_matrix = sample_data.corr()
        
        # Find highly correlated pairs
        high_corr_threshold = 0.8
        high_corr_pairs = []
        
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                corr_val = corr_matrix.iloc[i, j]
                if abs(corr_val) > high_corr_threshold:
                    high_corr_pairs.append({
                        'target1': corr_matrix.columns[i],
                        'target2': corr_matrix.columns[j],
                        'correlation': corr_val
                    })
        
        if high_corr_pairs:
            print(f'High correlation pairs (|r| > {high_corr_threshold}) in sample:')
            for pair in high_corr_pairs[:10]:  # Show top 10
                print(f"{pair['target1']} - {pair['target2']}: {pair['correlation']:.3f}")
        else:
            print(f'No high correlations (|r| > {high_corr_threshold}) found in sample')
    
    print('\n=== INSTRUMENT TYPE MAPPING ===')
    # Map targets back to their instrument types
    target_to_pair = dict(zip(target_pairs['target'], target_pairs['pair']))
    
    # Categorize by instrument type
    lme_targets = [t for t in target_cols if target_to_pair.get(t, '').startswith('LME_')]
    jpx_targets = [t for t in target_cols if target_to_pair.get(t, '').startswith('JPX_')]
    us_targets = [t for t in target_cols if target_to_pair.get(t, '').startswith('US_')]
    fx_targets = [t for t in target_cols if target_to_pair.get(t, '').startswith('FX_')]
    cross_market_targets = [t for t in target_cols if ' - ' in target_to_pair.get(t, '') and 
                           target_to_pair.get(t, '').split(' - ')[0].split('_')[0] != 
                           target_to_pair.get(t, '').split(' - ')[1].split('_')[0]]
    
    print(f'LME-based targets: {len(lme_targets)}')
    print(f'JPX-based targets: {len(jpx_targets)}')
    print(f'US-based targets: {len(us_targets)}')
    print(f'FX-based targets: {len(fx_targets)}')
    print(f'Cross-market targets: {len(cross_market_targets)}')
    
if __name__ == '__main__':
    main()