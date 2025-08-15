"""
Quick script to verify antenna distribution in the data
"""

import pandas as pd
from pathlib import Path

def check_antenna_distribution(file_path, receiver_name):
    """Check antenna distribution in the data"""
    print(f"\n{receiver_name} Antenna Analysis:")
    print("="*50)
    
    # Load data
    df = pd.read_csv(file_path)
    
    # Check if Antenna column exists
    if 'Antenna' not in df.columns:
        print(f"No Antenna column found in {receiver_name}")
        return
    
    # Get antenna distribution
    antenna_counts = df['Antenna'].value_counts()
    total_detections = len(df)
    
    print(f"Total detections: {total_detections:,}")
    print(f"\nAntenna Distribution:")
    
    for antenna, count in antenna_counts.items():
        if pd.notna(antenna):
            percentage = (count / total_detections) * 100
            print(f"  Antenna {int(antenna)}: {count:,} detections ({percentage:.1f}%)")
    
    # Check for null values
    null_count = df['Antenna'].isna().sum()
    if null_count > 0:
        print(f"  NULL/Missing: {null_count:,} detections ({(null_count/total_detections)*100:.1f}%)")
    
    # Show unique antenna values
    unique_antennas = df['Antenna'].dropna().unique()
    print(f"\nUnique antenna values: {sorted([int(a) for a in unique_antennas])}")

# Check both receivers
base_dir = Path(r"C:\Users\jgran\Downloads\dean miller")

for receiver in ['Rx3', 'Rx10']:
    data_file = base_dir / f"{receiver}_combined_filtered.csv"
    if data_file.exists():
        check_antenna_distribution(data_file, receiver)
    else:
        print(f"File not found: {data_file}")

print("\n" + "="*50)
print("Antenna verification complete!")