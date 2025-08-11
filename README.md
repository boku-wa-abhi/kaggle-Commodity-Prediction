# MITSUI&CO. Commodity Prediction Challenge

## Overview

This project is designed for the **MITSUI&CO. Commodity Prediction Challenge** on Kaggle. The goal is to develop a robust machine learning model for accurate and stable prediction of commodity prices using historical data from multiple financial markets including LME (London Metal Exchange), JPX (Japan Exchange Group), US Stock markets, and Forex markets.

## Competition Details

- **Competition**: [MITSUI&CO. Commodity Prediction Challenge](https://www.kaggle.com/competitions/mitsui-commodity-prediction-challenge)
- **Objective**: Predict commodity prices with accuracy and consistency
- **Targets**: 424 different target configurations
- **Evaluation Metric**: Sharpe Ratio variant (rewards accuracy and stability)
- **Data Sources**: LME, JPX, US Stock, and Forex markets

## Project Structure

```
mitsui_commodity_prediction/
│
├── data/
│   ├── raw/                # Original downloaded data
│   ├── processed/          # Cleaned and transformed data
│   ├── external/           # Any supplementary data sources
│
├── notebooks/
│   ├── 01_exploration.ipynb      # Exploratory Data Analysis
│   ├── 02_feature_engineering.ipynb  # Feature Engineering
│   ├── 03_modeling.ipynb         # Model Training and Evaluation
│   ├── 04_evaluation.ipynb       # Final Evaluation and Submission
│
├── src/
│   ├── __init__.py
│   ├── data_preprocessing.py      # Data cleaning and preprocessing
│   ├── feature_engineering.py    # Feature creation and selection
│   ├── modeling.py               # Model training and evaluation
│   ├── evaluation.py             # Model evaluation and submission
│
├── reports/
│   ├── plans.md                  # High-level project plan
│   ├── step_readme.md            # Step-by-step execution guide
│
├── scripts/
│   ├── download_data.sh          # Script to download and unzip dataset
│
├── requirements.txt              # Python dependencies
├── README.md                     # This file
```

## Quick Start

### 1. Environment Setup

```bash
# Clone the repository (if applicable)
git clone <repository-url>
cd mitsui_commodity_prediction

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Kaggle API Setup

1. Download your `kaggle.json` API token from [Kaggle Account Settings](https://www.kaggle.com/account)
2. Place it in the appropriate location:
   - Linux/Mac: `~/.kaggle/kaggle.json`
   - Windows: `C:\Users\{username}\.kaggle\kaggle.json`
3. Set permissions: `chmod 600 ~/.kaggle/kaggle.json`

### 3. Download Data

```bash
# Make script executable and run
chmod +x scripts/download_data.sh
./scripts/download_data.sh
```

### 4. Run the Pipeline

Follow the detailed instructions in [`reports/step_readme.md`](reports/step_readme.md) for a complete step-by-step guide.

## Key Features

### Data Processing
- **Multi-market data integration**: LME, JPX, US Stock, Forex
- **Robust preprocessing**: Missing value handling, outlier detection
- **Time-series validation**: Proper temporal splitting to prevent data leakage

### Feature Engineering
- **Time-based features**: Calendar effects, market sessions
- **Technical indicators**: RSI, MACD, Bollinger Bands
- **Cross-market features**: Spreads, correlations, relative strength
- **Lag and rolling features**: Historical patterns and volatility

### Modeling
- **Multiple algorithms**: Linear models, Random Forest, Gradient Boosting
- **Advanced models**: LightGBM, XGBoost, CatBoost
- **Multi-target handling**: Simultaneous prediction of 424 targets
- **Ensemble methods**: Model averaging, stacking, blending

### Evaluation
- **Sharpe ratio optimization**: Focus on risk-adjusted returns
- **Time-series cross-validation**: Robust validation strategy
- **Comprehensive analysis**: Feature importance, prediction stability

## Dependencies

See [`requirements.txt`](requirements.txt) for the complete list. Key dependencies include:

- **Data Processing**: pandas, numpy
- **Machine Learning**: scikit-learn, xgboost, lightgbm, catboost
- **Visualization**: matplotlib, seaborn
- **Development**: jupyter, kaggle

## Documentation

- **[Project Plan](reports/plans.md)**: High-level strategy and roadmap
- **[Execution Guide](reports/step_readme.md)**: Detailed step-by-step instructions
- **Notebooks**: Interactive analysis and modeling workflows

## Results and Submission

The final model predictions will be saved in the `submissions/` directory in the format required by Kaggle. The evaluation focuses on:

1. **Accuracy**: Precise commodity price predictions
2. **Stability**: Consistent performance across different market conditions
3. **Risk Management**: Optimized Sharpe ratio for risk-adjusted returns

## Contributing

This project follows standard data science best practices:

1. **Reproducibility**: All random seeds are set for consistent results
2. **Modularity**: Code is organized into reusable modules
3. **Documentation**: Comprehensive documentation and comments
4. **Version Control**: Git-friendly structure with appropriate `.gitignore`

## License

This project is for educational and competition purposes. Please refer to the Kaggle competition terms and conditions for data usage guidelines.

## Acknowledgments

- **MITSUI&CO.**: For sponsoring this challenging and educational competition
- **Kaggle**: For providing the platform and infrastructure
- **Community**: For sharing insights and best practices

## Contact

For questions or suggestions regarding this implementation, please refer to the competition discussion forums on Kaggle.

---

**Note**: This project structure is designed to be comprehensive yet flexible. Adapt the components as needed based on your specific approach and findings during the competition.