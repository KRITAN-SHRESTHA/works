

# Financial Transactions Summary Tool

## How to run
1. Create virtual env:
   ```bash
   python -m venv venv
   source venv/bin/activate    # mac/linux
   venv\Scripts\activate       # windows
   pip install -r requirements.txt




## Folder Structure

```
financial-transactions-summary-tool/
├── config/                      # Configuration files
│   └── config.yaml             # Main configuration settings
├── data/                        # Data directory
│   ├── raw/                    # Raw data files
│   │   └── financial_transactions.csv
│   └── processed/              # Processed data files
├── src/                         # Source code modules
│   ├── __init__.py
│   ├── data_loader.py          # Data loading utilities
│   ├── analysis.py             # Analysis functions
│   ├── visualizations.py       # Visualization functions
│   └── utils.py                # Utility functions
├── tests/                       # Unit tests
│   ├── __init__.py
│   ├── test_data_loader.py
│   ├── test_analysis.py
│   ├── test_visualizations.py
│   ├── test_utils.py
│   └── test_examples.py
├── examples/                    # Usage examples
│   └── usage_examples.py
├── notebooks/                   # Jupyter notebooks (optional)
├── outputs/                     # Generated outputs
│   ├── reports/                # Analysis reports
│   └── figures/                # Visualization outputs
├── main.py                      # Main entry point
├── requirements.txt             # Python dependencies
├── README.md                    # Project documentation
└── .gitignore                   # Git ignore rules
```



## Install dependencies:
pip install -r requirements.txt

## Run the main script:
python main.py

## Run tests: 
pytest tests/



## Usage

Run the main analysis:
```bash
python main.py
```

See [examples/usage_examples.py](examples/usage_examples.py) for more usage examples. 