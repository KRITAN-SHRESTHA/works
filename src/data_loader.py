"""
Data Loader Module for Financial Transactions Summary Tool

This module provides functionality to load, validate, and preprocess
financial transaction data from CSV files.
"""

import pandas as pd
import numpy as np
import logging
import os
from pathlib import Path
from typing import Optional, Dict, Any
import yaml

# Set up logger
logger = logging.getLogger(__name__)


def load_config(config_path: str = 'config/config.yaml') -> Optional[Dict[str, Any]]:
    """
    Load configuration from YAML file.

    Args:
        config_path (str): Path to configuration file

    Returns:
        dict: Configuration dictionary, or None if loading fails
    """
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logger.info(f"Configuration loaded from {config_path}")
        return config
    except FileNotFoundError:
        logger.error(f"Configuration file not found: {config_path}")
        return None
    except yaml.YAMLError as e:
        logger.error(f"Error parsing configuration file: {e}")
        return None


def load_raw_data(file_path: str, date_format: str = "%Y-%m-%d") -> Optional[pd.DataFrame]:
    """
    Load raw financial transaction data from CSV file.

    Args:
        file_path (str): Path to the CSV file containing transaction data
        date_format (str): Format string for parsing dates (default: "%Y-%m-%d")

    Returns:
        pd.DataFrame: DataFrame containing transaction data, or None if loading fails
    """
    try:
        if not os.path.exists(file_path):
            logger.error(f"Data file not found: {file_path}")
            return None

        logger.info(f"Loading data from {file_path}")
        df = pd.read_csv(file_path)

        # Parse date column if it exists
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'], format=date_format, errors='coerce')
            logger.info(f"Parsed date column with format: {date_format}")

        logger.info(f"Successfully loaded {len(df)} transactions")
        return df

    except Exception as e:
        logger.error(f"Error loading data from {file_path}: {e}", exc_info=True)
        return None


def validate_data(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Validate the loaded transaction data.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data

    Returns:
        dict: Dictionary containing validation results with keys:
            - is_valid (bool): Whether data passes validation
            - issues (list): List of validation issues found
            - summary (dict): Summary statistics
    """
    issues = []
    summary = {}

    if df is None or df.empty:
        issues.append("DataFrame is None or empty")
        return {
            'is_valid': False,
            'issues': issues,
            'summary': summary
        }

    # Check required columns
    required_columns = ['transaction_id', 'date', 'customer_id', 'amount', 'type']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        issues.append(f"Missing required columns: {missing_columns}")

    # Check for missing values
    missing_counts = df.isnull().sum()
    if missing_counts.any():
        missing_info = missing_counts[missing_counts > 0].to_dict()
        issues.append(f"Missing values found: {missing_info}")

    # Check for duplicate transaction IDs
    if 'transaction_id' in df.columns:
        duplicates = df['transaction_id'].duplicated().sum()
        if duplicates > 0:
            issues.append(f"Found {duplicates} duplicate transaction IDs")

    # Check for invalid amounts
    if 'amount' in df.columns:
        invalid_amounts = (df['amount'] <= 0).sum()
        if invalid_amounts > 0:
            issues.append(f"Found {invalid_amounts} transactions with non-positive amounts")

    # Check for invalid transaction types
    if 'type' in df.columns:
        valid_types = ['credit', 'debit', 'transfer']
        invalid_types = df[~df['type'].isin(valid_types)]['type'].unique()
        if len(invalid_types) > 0:
            issues.append(f"Found invalid transaction types: {list(invalid_types)}")

    # Generate summary statistics
    summary = {
        'total_transactions': len(df),
        'date_range': {
            'start': df['date'].min() if 'date' in df.columns else None,
            'end': df['date'].max() if 'date' in df.columns else None
        },
        'unique_customers': df['customer_id'].nunique() if 'customer_id' in df.columns else 0,
        'total_amount': df['amount'].sum() if 'amount' in df.columns else 0,
        'transaction_types': df['type'].value_counts().to_dict() if 'type' in df.columns else {}
    }

    is_valid = len(issues) == 0

    logger.info(f"Data validation {'passed' if is_valid else 'failed'}")
    if issues:
        logger.warning(f"Validation issues found: {issues}")

    return {
        'is_valid': is_valid,
        'issues': issues,
        'summary': summary
    }


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and preprocess the transaction data.

    Args:
        df (pd.DataFrame): Raw transaction DataFrame

    Returns:
        pd.DataFrame: Cleaned DataFrame
    """
    if df is None or df.empty:
        logger.warning("Cannot clean empty DataFrame")
        return df

    logger.info("Cleaning transaction data...")
    df_cleaned = df.copy()

    # Remove duplicate transaction IDs (keep first occurrence)
    if 'transaction_id' in df_cleaned.columns:
        initial_count = len(df_cleaned)
        df_cleaned = df_cleaned.drop_duplicates(subset=['transaction_id'], keep='first')
        removed = initial_count - len(df_cleaned)
        if removed > 0:
            logger.info(f"Removed {removed} duplicate transactions")

    # Remove rows with missing critical fields
    critical_fields = ['transaction_id', 'date', 'amount']
    initial_count = len(df_cleaned)
    df_cleaned = df_cleaned.dropna(subset=critical_fields)
    removed = initial_count - len(df_cleaned)
    if removed > 0:
        logger.info(f"Removed {removed} transactions with missing critical fields")

    # Remove transactions with non-positive amounts
    if 'amount' in df_cleaned.columns:
        initial_count = len(df_cleaned)
        df_cleaned = df_cleaned[df_cleaned['amount'] > 0]
        removed = initial_count - len(df_cleaned)
        if removed > 0:
            logger.info(f"Removed {removed} transactions with non-positive amounts")

    # Standardize transaction type (lowercase)
    if 'type' in df_cleaned.columns:
        df_cleaned['type'] = df_cleaned['type'].str.lower().str.strip()

    # Fill missing descriptions with empty string
    if 'description' in df_cleaned.columns:
        df_cleaned['description'] = df_cleaned['description'].fillna('')

    logger.info(f"Data cleaning complete. Final record count: {len(df_cleaned)}")
    return df_cleaned


def load_transaction_data(config_path: str = 'config/config.yaml') -> Optional[pd.DataFrame]:
    """
    Main function to load and process transaction data using configuration.

    This function:
    1. Loads configuration from YAML file
    2. Loads raw data from CSV
    3. Validates the data
    4. Cleans the data
    5. Returns processed DataFrame

    Args:
        config_path (str): Path to configuration file

    Returns:
        pd.DataFrame: Processed transaction DataFrame, or None if loading fails
    """
    # Load configuration
    config = load_config(config_path)
    if config is None:
        logger.error("Failed to load configuration")
        return None

    # Get data path from config
    data_config = config.get('data', {})
    raw_data_path = data_config.get('raw_data_path', 'data/raw/financial_transactions.csv')
    date_format = config.get('analysis', {}).get('date_format', '%Y-%m-%d')

    # Load raw data
    df = load_raw_data(raw_data_path, date_format)
    if df is None:
        logger.error("Failed to load raw data")
        return None

    # Validate data
    validation_result = validate_data(df)
    if not validation_result['is_valid']:
        logger.warning("Data validation found issues, but proceeding with cleaning")

    # Clean data
    df_cleaned = clean_data(df)

    if df_cleaned is None or df_cleaned.empty:
        logger.error("Data cleaning resulted in empty DataFrame")
        return None

    logger.info("Transaction data loaded and processed successfully")
    return df_cleaned


def save_processed_data(df: pd.DataFrame, output_path: str, filename: str = 'processed_transactions.csv') -> bool:
    """
    Save processed data to CSV file.

    Args:
        df (pd.DataFrame): DataFrame to save
        output_path (str): Directory path to save the file
        filename (str): Name of the output file

    Returns:
        bool: True if save was successful, False otherwise
    """
    try:
        # Create output directory if it doesn't exist
        Path(output_path).mkdir(parents=True, exist_ok=True)

        # Construct full file path
        file_path = os.path.join(output_path, filename)

        # Save DataFrame
        df.to_csv(file_path, index=False)
        logger.info(f"Processed data saved to {file_path}")
        return True

    except Exception as e:
        logger.error(f"Error saving processed data: {e}", exc_info=True)
        return False


def load_processed_data(file_path: str) -> Optional[pd.DataFrame]:
    """
    Load previously processed transaction data from CSV file.

    Args:
        file_path (str): Path to the processed CSV file

    Returns:
        pd.DataFrame: DataFrame containing processed transaction data, or None if loading fails
    """
    try:
        if not os.path.exists(file_path):
            logger.error(f"Processed data file not found: {file_path}")
            return None

        logger.info(f"Loading processed data from {file_path}")
        df = pd.read_csv(file_path)

        # Parse date column if it exists
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'], errors='coerce')

        logger.info(f"Successfully loaded {len(df)} processed transactions")
        return df

    except Exception as e:
        logger.error(f"Error loading processed data from {file_path}: {e}", exc_info=True)
        return None

