"""
Usage Examples for Financial Transactions Summary Tool

This module demonstrates how to use the data_loader module
to load, validate, clean, and process financial transaction data.
"""

import sys
import os
import logging

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.data_loader import (
    load_config,
    load_raw_data,
    validate_data,
    clean_data,
    load_transaction_data,
    save_processed_data,
    load_processed_data
)

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def example_1_basic_loading():
    """
    Example 1: Basic data loading from CSV file
    """
    print("\n" + "="*60)
    print("Example 1: Basic Data Loading")
    print("="*60)
    
    # Load raw data directly
    file_path = 'data/raw/financial_transactions.csv'
    df = load_raw_data(file_path)
    
    if df is not None:
        print(f"\n✓ Successfully loaded {len(df)} transactions")
        print(f"  Columns: {list(df.columns)}")
        print(f"  Date range: {df['date'].min()} to {df['date'].max()}")
        print(f"  Total amount: ${df['amount'].sum():,.2f}")
    else:
        print("\n✗ Failed to load data")


def example_2_data_validation():
    """
    Example 2: Validate loaded data
    """
    print("\n" + "="*60)
    print("Example 2: Data Validation")
    print("="*60)
    
    # Load raw data
    file_path = 'data/raw/financial_transactions.csv'
    df = load_raw_data(file_path)
    
    if df is not None:
        # Validate the data
        validation_result = validate_data(df)
        
        print(f"\nValidation Status: {'✓ PASSED' if validation_result['is_valid'] else '✗ FAILED'}")
        print(f"\nSummary Statistics:")
        summary = validation_result['summary']
        print(f"  Total transactions: {summary['total_transactions']:,}")
        print(f"  Unique customers: {summary['unique_customers']:,}")
        print(f"  Total amount: ${summary['total_amount']:,.2f}")
        print(f"  Date range: {summary['date_range']['start']} to {summary['date_range']['end']}")
        print(f"  Transaction types: {summary['transaction_types']}")
        
        if validation_result['issues']:
            print(f"\n⚠ Validation Issues Found ({len(validation_result['issues'])}):")
            for i, issue in enumerate(validation_result['issues'], 1):
                print(f"  {i}. {issue}")
        else:
            print("\n✓ No validation issues found")


def example_3_data_cleaning():
    """
    Example 3: Clean and preprocess data
    """
    print("\n" + "="*60)
    print("Example 3: Data Cleaning")
    print("="*60)
    
    # Load raw data
    file_path = 'data/raw/financial_transactions.csv'
    df_raw = load_raw_data(file_path)
    
    if df_raw is not None:
        print(f"\nBefore cleaning:")
        print(f"  Total records: {len(df_raw):,}")
        print(f"  Duplicate transaction IDs: {df_raw['transaction_id'].duplicated().sum()}")
        print(f"  Missing values: {df_raw.isnull().sum().sum()}")
        print(f"  Non-positive amounts: {(df_raw['amount'] <= 0).sum()}")
        
        # Clean the data
        df_cleaned = clean_data(df_raw)
        
        print(f"\nAfter cleaning:")
        print(f"  Total records: {len(df_cleaned):,}")
        print(f"  Records removed: {len(df_raw) - len(df_cleaned):,}")
        print(f"  Duplicate transaction IDs: {df_cleaned['transaction_id'].duplicated().sum()}")
        print(f"  Missing critical fields: {df_cleaned[['transaction_id', 'date', 'amount']].isnull().sum().sum()}")
        print(f"  Non-positive amounts: {(df_cleaned['amount'] <= 0).sum()}")


def example_4_config_based_loading():
    """
    Example 4: Load data using configuration file
    """
    print("\n" + "="*60)
    print("Example 4: Configuration-Based Loading")
    print("="*60)
    
    # Load configuration
    config = load_config('config/config.yaml')
    if config:
        print("\n✓ Configuration loaded successfully")
        print(f"  Raw data path: {config['data']['raw_data_path']}")
        print(f"  Date format: {config['analysis']['date_format']}")
    
    # Load transaction data using configuration
    df = load_transaction_data('config/config.yaml')
    
    if df is not None:
        print(f"\n✓ Successfully loaded and processed {len(df):,} transactions")
        print(f"  Columns: {list(df.columns)}")
        print(f"  Date range: {df['date'].min()} to {df['date'].max()}")
        print(f"  Unique customers: {df['customer_id'].nunique():,}")
        print(f"  Transaction types: {df['type'].value_counts().to_dict()}")


def example_5_save_and_load_processed():
    """
    Example 5: Save and reload processed data
    """
    print("\n" + "="*60)
    print("Example 5: Save and Load Processed Data")
    print("="*60)
    
    # Load and process data
    df = load_transaction_data('config/config.yaml')
    
    if df is not None:
        # Save processed data
        output_path = 'data/processed'
        success = save_processed_data(df, output_path, 'processed_transactions.csv')
        
        if success:
            print(f"\n✓ Processed data saved successfully")
            
            # Load it back
            file_path = os.path.join(output_path, 'processed_transactions.csv')
            df_loaded = load_processed_data(file_path)
            
            if df_loaded is not None:
                print(f"✓ Processed data loaded successfully")
                print(f"  Records: {len(df_loaded):,}")
                print(f"  Columns match: {list(df.columns) == list(df_loaded.columns)}")
                print(f"  Data matches: {df.equals(df_loaded)}")


def example_6_data_exploration():
    """
    Example 6: Explore loaded data
    """
    print("\n" + "="*60)
    print("Example 6: Data Exploration")
    print("="*60)
    
    # Load processed data
    df = load_transaction_data('config/config.yaml')
    
    if df is not None:
        print("\nData Overview:")
        print(df.head(10).to_string())
        
        print("\n\nData Statistics:")
        print(df.describe())
        
        print("\n\nTransaction Type Distribution:")
        type_counts = df['type'].value_counts()
        for trans_type, count in type_counts.items():
            percentage = (count / len(df)) * 100
            print(f"  {trans_type.capitalize()}: {count:,} ({percentage:.1f}%)")
        
        print("\n\nTop 10 Customers by Transaction Count:")
        top_customers = df['customer_id'].value_counts().head(10)
        for customer_id, count in top_customers.items():
            print(f"  Customer {customer_id}: {count:,} transactions")
        
        print("\n\nMonthly Transaction Summary:")
        df['year_month'] = df['date'].dt.to_period('M')
        monthly_summary = df.groupby('year_month').agg({
            'amount': ['sum', 'mean', 'count']
        })
        print(monthly_summary.head(12))


def main():
    """
    Run all usage examples
    """
    print("\n" + "="*60)
    print("Financial Transactions Summary Tool - Usage Examples")
    print("="*60)
    
    try:
        example_1_basic_loading()
        example_2_data_validation()
        example_3_data_cleaning()
        example_4_config_based_loading()
        example_5_save_and_load_processed()
        example_6_data_exploration()
        
        print("\n" + "="*60)
        print("All examples completed successfully!")
        print("="*60 + "\n")
        
    except Exception as e:
        logger.error(f"Error running examples: {e}", exc_info=True)
        print(f"\n✗ Error: {e}")


if __name__ == "__main__":
    main()