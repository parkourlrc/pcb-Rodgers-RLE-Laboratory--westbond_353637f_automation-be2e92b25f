"""
Utility functions for reading and processing CSV files.
"""
import csv
from typing import List, Dict, Any, Optional

def read_csv_file(file_path: str, delimiter: str = ',', has_header: bool = True) -> List[Dict[str, Any]]:
    """
    Read a CSV file and return its contents as a list of dictionaries.
    
    Args:
        file_path (str): Path to the CSV file
        delimiter (str, optional): The delimiter used in the CSV file. Defaults to ','.
        has_header (bool, optional): Whether the CSV file has a header row. Defaults to True.
    
    Returns:
        List[Dict[str, Any]]: A list of dictionaries where each dictionary represents a row
                             with column headers as keys and row values as values.
                             If has_header is False, keys will be column indices (0-based).
    
    Raises:
        FileNotFoundError: If the specified file does not exist
        csv.Error: If there are issues parsing the CSV file
    """
    try:
        with open(file_path, 'r', newline='', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile, delimiter=delimiter)
            
            # Get header row if it exists
            headers = next(reader) if has_header else None
            
            # Read all rows
            rows = []
            for row in reader:
                if has_header:
                    # Create dictionary with header keys
                    row_dict = {headers[i]: value for i, value in enumerate(row)}
                else:
                    # Create dictionary with column indices as keys
                    row_dict = {i: value for i, value in enumerate(row)}
                rows.append(row_dict)
                
            return rows
            
    except FileNotFoundError:
        raise FileNotFoundError(f"CSV file not found: {file_path}")
    except csv.Error as e:
        raise csv.Error(f"Error reading CSV file: {str(e)}") 