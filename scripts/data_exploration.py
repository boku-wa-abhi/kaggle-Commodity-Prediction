#!/usr/bin/env python3
"""
Data Exploration Script for MITSUI Commodity Prediction Challenge
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

def main():
    # Set up paths
    data_dir = Path('data/raw')
    
    # Load the main data files
    print('=== DATASET OVERVIEW ===')
    train = pd.read_csv(data_dir / 'train.csv')
    train_labels = pd.read_csv(data_dir / 'train_labels.csv')
    test = pd.read_csv(data_dir / 'test.csv')
    target_pairs = pd.read_csv(data_dir / 'target_pairs.csv')
    
    print(f'Train shape: {train.shape}')
    print(f'Train labels shape: {train_labels.shape}')
    print(f'Test shape: {test.shape}')
    print(f'Target pairs shape: {target_pairs.shape}')
    
    print('\n=== DATE RANGE ANALYSIS ===')
    print(f'Train date range: {train["date_id"].min()} to {train["date_id"].max()}')
    print(f'Train labels date range: {train_labels["date_id"].min()} to {train_labels["date_id"].max()}')
    print(f'Test date range: {test["date_id"].min()} to {test["date_id"].max()}')
    print(f'Total unique dates in train: {train["date_id"].nunique()}')
    
    print('\n=== FEATURE ANALYSIS ===')
    feature_cols = [col for col in train.columns if col != 'date_id']
    print(f'Total features: {len(feature_cols)}')
    
    # Group features by market
    lme_features = [col for col in feature_cols if col.startswith('LME_')]
    jpx_features = [col for col in feature_cols if col.startswith('JPX_')]
    us_features = [col for col in feature_cols if col.startswith('US_')]
    fx_features = [col for col in feature_cols if col.startswith('FX_')]
    
    print(f'LME features: {len(lme_features)}')
    print(f'JPX features: {len(jpx_features)}')
    print(f'US features: {len(us_features)}')
    print(f'FX features: {len(fx_features)}')
    
    print('\n=== SAMPLE FEATURES BY MARKET ===')
    print('LME features (first 10):', lme_features[:10])
    print('JPX features (first 10):', jpx_features[:10])
    print('US features (first 10):', us_features[:10])
    print('FX features (first 10):', fx_features[:10])
    
    print('\n=== TARGET ANALYSIS ===')
    target_cols = [col for col in train_labels.columns if col.startswith('target_')]
    print(f'Total targets: {len(target_cols)}')
    
    # Check missing values in targets
    missing_targets = train_labels[target_cols].isnull().sum()
    print(f'Targets with missing values: {(missing_targets > 0).sum()}')
    print(f'Max missing values in any target: {missing_targets.max()}')
    print(f'Percentage of missing values: {(missing_targets.sum() / (len(train_labels) * len(target_cols)) * 100):.2f}%')
    
    print('\n=== TARGET PAIRS BREAKDOWN ===')
    print('Target types (first 10):')
    print(target_pairs['target'].head(10).to_string())
    
    print('\nLag distribution:')
    print(target_pairs['lag'].value_counts().sort_index())
    
    print('\n=== MISSING VALUES ANALYSIS ===')
    # Check missing values in features
    missing_features = train[feature_cols].isnull().sum()
    features_with_missing = missing_features[missing_features > 0]
    print(f'Features with missing values: {len(features_with_missing)}')
    
    if len(features_with_missing) > 0:
        print('\nTop 10 features with most missing values:')
        print(features_with_missing.sort_values(ascending=False).head(10))
        
        # Analyze missing patterns by market
        lme_missing = missing_features[[col for col in missing_features.index if col.startswith('LME_')]]
        jpx_missing = missing_features[[col for col in missing_features.index if col.startswith('JPX_')]]
        us_missing = missing_features[[col for col in missing_features.index if col.startswith('US_')]]
        fx_missing = missing_features[[col for col in missing_features.index if col.startswith('FX_')]]
        
        print(f'\nMissing values by market:')
        print(f'LME: {(lme_missing > 0).sum()} features with missing values')
        print(f'JPX: {(jpx_missing > 0).sum()} features with missing values')
        print(f'US: {(us_missing > 0).sum()} features with missing values')
        print(f'FX: {(fx_missing > 0).sum()} features with missing values')
    
    print('\n=== BASIC STATISTICS ===')
    # Sample some key statistics
    print('Train data date distribution:')
    print(f'First date: {train["date_id"].min()}')
    print(f'Last date: {train["date_id"].max()}')
    print(f'Date gaps: {train["date_id"].nunique()} unique dates out of {train["date_id"].max() - train["date_id"].min() + 1} possible')
    
    # Check for any obvious data quality issues
    print('\n=== DATA QUALITY CHECKS ===')
    print(f'Duplicate rows in train: {train.duplicated().sum()}')
    print(f'Duplicate rows in train_labels: {train_labels.duplicated().sum()}')
    print(f'Date alignment: train and labels have same dates: {set(train["date_id"]) == set(train_labels["date_id"])}')
    
if __name__ == '__main__':
    main()