import pandas as pd
import os
from datetime import datetime
from pathlib import Path

def parse_filename_date(filename):
    """Extract date from filename like AR250721 -> 2025-07-21"""
    # Remove extension if present
    base_name = filename.replace('.csv', '').replace('AR', '')
    
    # Parse YYMMDD format
    if len(base_name) == 6:
        year = '20' + base_name[0:2]
        month = base_name[2:4]
        day = base_name[4:6]
        return datetime.strptime(f"{year}-{month}-{day}", "%Y-%m-%d")
    return None

def process_receiver_data(base_dir):
    """Process CSV files for Rx3 and Rx10 receivers separately"""
    
    base_path = Path(base_dir)
    results = {}
    
    # Process each receiver directory
    for receiver in ['Rx3', 'Rx10']:
        receiver_path = base_path / receiver
        
        if not receiver_path.exists():
            print(f"Warning: {receiver_path} does not exist")
            continue
            
        # Get all CSV files
        csv_files = list(receiver_path.glob('AR*.csv'))
        
        # Sort files by date extracted from filename
        file_dates = []
        for file in csv_files:
            date = parse_filename_date(file.name)
            if date:
                file_dates.append((date, file))
        
        # Sort by date
        file_dates.sort(key=lambda x: x[0])
        
        print(f"\nProcessing {receiver}:")
        print(f"Found {len(file_dates)} CSV files")
        
        # Read and concatenate all CSV files in chronological order
        dfs = []
        for date, file_path in file_dates:
            print(f"  Reading {file_path.name} (Date: {date.strftime('%Y-%m-%d')})")
            try:
                # Read CSV with proper column names
                df = pd.read_csv(file_path, header=0)
                
                # Add source file column for tracking
                df['source_file'] = file_path.name
                df['file_date'] = date.strftime('%Y-%m-%d')
                
                dfs.append(df)
            except Exception as e:
                print(f"    Error reading {file_path.name}: {e}")
        
        if dfs:
            # Concatenate all dataframes
            combined_df = pd.concat(dfs, ignore_index=True)
            results[receiver] = combined_df
            
            # Save combined data to CSV
            output_file = base_path / f"{receiver}_combined.csv"
            combined_df.to_csv(output_file, index=False)
            print(f"  Saved combined data to {output_file}")
            
            # Print summary statistics
            print(f"\n  {receiver} Summary:")
            print(f"    Total records: {len(combined_df)}")
            print(f"    Date range: {file_dates[0][0].strftime('%Y-%m-%d')} to {file_dates[-1][0].strftime('%Y-%m-%d')}")
            print(f"    Columns: {', '.join(combined_df.columns[:10])}...")
            
            # Basic data analysis
            if 'Code' in combined_df.columns:
                print(f"    Unique codes detected: {combined_df['Code'].nunique()}")
            if 'Power' in combined_df.columns:
                power_col = pd.to_numeric(combined_df['Power'], errors='coerce')
                print(f"    Power range: {power_col.min():.1f} to {power_col.max():.1f} dBm")
            if 'Freq' in combined_df.columns:
                freq_col = pd.to_numeric(combined_df['Freq'], errors='coerce')
                print(f"    Frequency range: {freq_col.min():.3f} to {freq_col.max():.3f} MHz")
    
    return results

def analyze_data(results):
    """Perform additional analysis on the concatenated data"""
    
    print("\n" + "="*50)
    print("COMPARATIVE ANALYSIS")
    print("="*50)
    
    for receiver, df in results.items():
        print(f"\n{receiver} Detailed Analysis:")
        
        # Clean column names (remove leading/trailing spaces)
        df.columns = df.columns.str.strip()
        
        # Parse time if available
        if 'Time' in df.columns:
            try:
                # Create datetime column combining Date and Time
                df['datetime'] = pd.to_datetime(df['Date'] + ' ' + df['Time'], 
                                               format='%y-%m-%d %H:%M:%S.%f', 
                                               errors='coerce')
                
                # Detection rate over time
                if not df['datetime'].isna().all():
                    df['hour'] = df['datetime'].dt.hour
                    hourly_counts = df.groupby('hour').size()
                    print(f"\n  Detections by hour of day:")
                    print(f"    Peak hours: {hourly_counts.nlargest(3).to_dict()}")
                    print(f"    Quiet hours: {hourly_counts.nsmallest(3).to_dict()}")
            except Exception as e:
                print(f"  Could not parse datetime: {e}")
        
        # Analyze protocols
        if 'Protocol' in df.columns:
            protocol_counts = df['Protocol'].value_counts()
            print(f"\n  Protocol distribution:")
            for protocol, count in protocol_counts.head(5).items():
                print(f"    {protocol}: {count} ({count/len(df)*100:.1f}%)")
        
        # Analyze antenna usage
        if 'Antenna' in df.columns:
            antenna_counts = df['Antenna'].value_counts()
            print(f"\n  Antenna usage:")
            for antenna, count in antenna_counts.items():
                print(f"    Antenna {antenna}: {count} ({count/len(df)*100:.1f}%)")
        
        # Code frequency analysis
        if 'Code' in df.columns:
            code_counts = df['Code'].value_counts()
            print(f"\n  Top 10 most frequent codes:")
            for code, count in code_counts.head(10).items():
                print(f"    Code {code}: {count} detections")

if __name__ == "__main__":
    # Set the base directory
    base_dir = r"C:\Users\jgran\Downloads\dean miller"
    
    print("Starting receiver data processing...")
    print(f"Base directory: {base_dir}")
    
    # Process the data
    results = process_receiver_data(base_dir)
    
    # Perform additional analysis
    if results:
        analyze_data(results)
    
    print("\nProcessing complete!")