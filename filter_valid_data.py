import pandas as pd
import sys
from pathlib import Path

def filter_valid_data(input_file, output_file=None):
    """
    Filter out rows that aren't valid data based on Protocol column.
    Removes rows where Protocol is null, blank, or 'N/a'.
    
    Parameters:
    input_file: Path to the input CSV file
    output_file: Optional path for output file. If not provided, will create one automatically.
    
    Returns:
    Path to the output file
    """
    
    input_path = Path(input_file)
    
    # Check if input file exists
    if not input_path.exists():
        print(f"Error: Input file '{input_file}' does not exist.")
        return None
    
    # Generate output filename if not provided
    if output_file is None:
        output_file = input_path.parent / f"{input_path.stem}_filtered.csv"
    else:
        output_file = Path(output_file)
    
    print(f"Processing: {input_path.name}")
    print(f"Output will be saved to: {output_file.name}")
    
    try:
        # Read the CSV file
        df = pd.read_csv(input_path)
        
        # Clean column names (remove leading/trailing spaces)
        df.columns = df.columns.str.strip()
        
        # Get initial row count
        initial_rows = len(df)
        print(f"Initial row count: {initial_rows:,}")
        
        # Check if Protocol column exists
        if 'Protocol' not in df.columns:
            print("Warning: 'Protocol' column not found in the file.")
            print("Available columns:", ', '.join(df.columns))
            return None
        
        # Count different types of invalid data
        null_count = df['Protocol'].isna().sum()
        na_count = (df['Protocol'] == 'N/a').sum()
        blank_count = (df['Protocol'].astype(str).str.strip() == '').sum()
        
        print(f"\nInvalid data found:")
        print(f"  - Null/NaN values: {null_count:,}")
        print(f"  - 'N/a' values: {na_count:,}")
        print(f"  - Blank values: {blank_count:,}")
        
        # Filter out invalid rows
        # Keep rows where Protocol is not null, not 'N/a', and not blank
        valid_data = df[
            df['Protocol'].notna() & 
            (df['Protocol'] != 'N/a') & 
            (df['Protocol'].astype(str).str.strip() != '')
        ]
        
        # Get filtered row count
        filtered_rows = len(valid_data)
        removed_rows = initial_rows - filtered_rows
        
        print(f"\nFiltering results:")
        print(f"  - Valid data rows: {filtered_rows:,}")
        print(f"  - Removed rows: {removed_rows:,}")
        print(f"  - Retention rate: {filtered_rows/initial_rows*100:.1f}%")
        
        # Save filtered data to new file
        valid_data.to_csv(output_file, index=False)
        print(f"\nFiltered data saved to: {output_file}")
        
        # Show sample of protocols in filtered data
        if 'Protocol' in valid_data.columns:
            protocol_counts = valid_data['Protocol'].value_counts()
            print(f"\nProtocols in filtered data:")
            for protocol, count in protocol_counts.head().items():
                print(f"  - {protocol}: {count:,} ({count/filtered_rows*100:.1f}%)")
        
        return output_file
        
    except Exception as e:
        print(f"Error processing file: {e}")
        return None

def process_multiple_files(file_pattern=None, directory=None):
    """
    Process multiple files matching a pattern.
    
    Parameters:
    file_pattern: Glob pattern for files to process (e.g., "*_combined.csv")
    directory: Directory to search in (defaults to current directory)
    """
    
    if directory is None:
        directory = Path.cwd()
    else:
        directory = Path(directory)
    
    if file_pattern is None:
        file_pattern = "*_combined.csv"
    
    # Find matching files
    files = list(directory.glob(file_pattern))
    
    if not files:
        print(f"No files found matching pattern '{file_pattern}' in {directory}")
        return
    
    print(f"Found {len(files)} file(s) to process\n")
    print("="*60)
    
    results = []
    for file in files:
        output = filter_valid_data(file)
        if output:
            results.append(output)
        print("="*60)
    
    print(f"\nProcessing complete!")
    print(f"Successfully filtered {len(results)} file(s)")
    
    return results

if __name__ == "__main__":
    # Check if file was provided as command line argument
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else None
        filter_valid_data(input_file, output_file)
    else:
        # If no arguments, process the combined files in the current directory
        print("No input file specified.")
        print("Processing all *_combined.csv files in the current directory...\n")
        
        base_dir = r"C:\Users\jgran\Downloads\dean miller"
        process_multiple_files("*_combined.csv", base_dir)