#!/usr/bin/env python3
"""
Generic script to process any receiver data including DIAG files
Automatically detects and processes receivers with DIAG directories
"""

import os
import sys
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path
from datetime import datetime
import argparse

# Import the existing telemetry analyzer for ARES processing
from telemetry_analyzer import TelemetryAnalyzer

def find_receivers_with_diag(base_path):
    """Find all receivers that have DIAG directories"""
    receivers = []
    base_path = Path(base_path)
    
    # Look for receiver directories
    for item in base_path.iterdir():
        if item.is_dir():
            # Check if it has a DIAG subdirectory
            diag_path = item / "DIAG"
            if diag_path.exists() and diag_path.is_dir():
                # Check if DIAG has CSV files
                diag_files = list(diag_path.glob("*.CSV")) + list(diag_path.glob("*.csv"))
                if diag_files:
                    receivers.append({
                        'name': item.name,
                        'path': item,
                        'diag_path': diag_path,
                        'diag_files': len(diag_files)
                    })
    
    return receivers

def process_diag_data(diag_folder, receiver_name, output_dir):
    """Process and combine DIAG data files for a receiver"""
    print(f"\nProcessing DIAG data for {receiver_name}")
    print(f"  DIAG folder: {diag_folder}")
    
    diag_path = Path(diag_folder)
    
    # Find all DIAG CSV files (handle both uppercase and lowercase extensions)
    diag_files = sorted(set(list(diag_path.glob("*.CSV")) + list(diag_path.glob("*.csv"))))
    if not diag_files:
        print(f"  No DIAG files found")
        return None
    
    print(f"  Found {len(diag_files)} DIAG files")
    
    # Combine all DIAG files
    all_diag_data = []
    for diag_file in diag_files:
        try:
            df = pd.read_csv(diag_file)
            # Check if it has the expected columns
            required_cols = ['Date', 'Time', 'Temp', 'Vin', 'Vmain']
            if not all(col in df.columns for col in required_cols):
                print(f"    Warning: {diag_file.name} missing required columns, skipping")
                continue
            
            df['source_file'] = diag_file.name
            all_diag_data.append(df)
            print(f"    Loaded {diag_file.name}: {len(df)} records")
        except Exception as e:
            print(f"    Warning: Could not read {diag_file.name}: {e}")
    
    if not all_diag_data:
        print(f"  No valid DIAG data could be loaded")
        return None
    
    # Combine all dataframes
    combined_diag = pd.concat(all_diag_data, ignore_index=True)
    
    # Parse datetime
    combined_diag['datetime'] = pd.to_datetime(
        combined_diag['Date'] + ' ' + combined_diag['Time'],
        format='%Y-%m-%d %H:%M:%S',
        errors='coerce'
    )
    
    # Remove rows with invalid datetime
    combined_diag = combined_diag.dropna(subset=['datetime'])
    
    # Sort by datetime
    combined_diag = combined_diag.sort_values('datetime')
    
    print(f"\n  Combined DIAG data:")
    print(f"    Total records: {len(combined_diag)}")
    if len(combined_diag) > 0:
        print(f"    Date range: {combined_diag['datetime'].min()} to {combined_diag['datetime'].max()}")
        print(f"    Temperature range: {combined_diag['Temp'].min():.1f}°C to {combined_diag['Temp'].max():.1f}°C")
        print(f"    Vin range: {combined_diag['Vin'].min():.2f}V to {combined_diag['Vin'].max():.2f}V")
        print(f"    Vmain range: {combined_diag['Vmain'].min():.2f}V to {combined_diag['Vmain'].max():.2f}V")
    
    # Save combined DIAG data
    output_file = output_dir / f"{receiver_name}_diag_combined.csv"
    combined_diag.to_csv(output_file, index=False)
    print(f"  Saved combined DIAG data to: {output_file.name}")
    
    return combined_diag

def generate_diag_plots(diag_df, receiver_name, output_dir):
    """Generate diagnostic plots for temperature and voltage with dropout detection"""
    print(f"  Generating DIAG visualizations for {receiver_name}...")
    
    # Sort by datetime to ensure proper gap detection
    diag_df = diag_df.sort_values('datetime')
    
    # Detect dropouts (gaps > 10 minutes)
    dropout_threshold = pd.Timedelta(minutes=10)
    diag_df['time_diff'] = diag_df['datetime'].diff()
    dropouts = []
    
    for idx in diag_df.index:
        if pd.notna(diag_df.loc[idx, 'time_diff']) and diag_df.loc[idx, 'time_diff'] > dropout_threshold:
            # Get the index position for iloc
            idx_pos = diag_df.index.get_loc(idx)
            dropout_start = diag_df['datetime'].iloc[idx_pos-1] if idx_pos > 0 else diag_df['datetime'].iloc[0]
            dropout_end = diag_df.loc[idx, 'datetime']
            dropout_duration = diag_df.loc[idx, 'time_diff']
            dropouts.append({
                'start': dropout_start,
                'end': dropout_end,
                'duration': dropout_duration,
                'duration_str': str(dropout_duration).split('.')[0]
            })
    
    if dropouts:
        print(f"  Detected {len(dropouts)} dropout period(s):")
        for i, dropout in enumerate(dropouts, 1):
            print(f"    Dropout {i}: {dropout['start'].strftime('%Y-%m-%d %H:%M')} to {dropout['end'].strftime('%Y-%m-%d %H:%M')} ({dropout['duration_str']})")
    
    # Create subplot figure with 3 rows
    fig = make_subplots(
        rows=3, cols=1,
        subplot_titles=[
            'Temperature Over Time',
            'Input Voltage (Vin) Over Time',
            'Main Voltage (Vmain) Over Time'
        ],
        vertical_spacing=0.08,
        specs=[[{"secondary_y": False}],
               [{"secondary_y": False}],
               [{"secondary_y": False}]]
    )
    
    # Add temperature plot
    fig.add_trace(
        go.Scatter(
            x=diag_df['datetime'],
            y=diag_df['Temp'],
            mode='lines',
            name='Temperature',
            line=dict(color='red', width=1.5),
            hovertemplate='<b>%{x|%Y-%m-%d %H:%M}</b><br>Temperature: %{y:.2f}°C<extra></extra>'
        ),
        row=1, col=1
    )
    
    # Add Vin plot
    fig.add_trace(
        go.Scatter(
            x=diag_df['datetime'],
            y=diag_df['Vin'],
            mode='lines',
            name='Input Voltage',
            line=dict(color='blue', width=1.5),
            hovertemplate='<b>%{x|%Y-%m-%d %H:%M}</b><br>Vin: %{y:.2f}V<extra></extra>'
        ),
        row=2, col=1
    )
    
    # Add Vmain plot
    fig.add_trace(
        go.Scatter(
            x=diag_df['datetime'],
            y=diag_df['Vmain'],
            mode='lines',
            name='Main Voltage',
            line=dict(color='green', width=1.5),
            hovertemplate='<b>%{x|%Y-%m-%d %H:%M}</b><br>Vmain: %{y:.2f}V<extra></extra>'
        ),
        row=3, col=1
    )
    
    # Add dropout shading to all subplots
    if dropouts:
        # Get y-axis ranges for shading
        temp_min, temp_max = diag_df['Temp'].min(), diag_df['Temp'].max()
        vin_min, vin_max = diag_df['Vin'].min(), diag_df['Vin'].max()
        vmain_min, vmain_max = diag_df['Vmain'].min(), diag_df['Vmain'].max()
        
        # Add padding to shading
        temp_padding = (temp_max - temp_min) * 0.1
        vin_padding = (vin_max - vin_min) * 0.1
        vmain_padding = (vmain_max - vmain_min) * 0.1
        
        for i, dropout in enumerate(dropouts):
            # Add shaded regions to all three plots
            for row, (y_min, y_max, padding) in enumerate([
                (temp_min, temp_max, temp_padding),
                (vin_min, vin_max, vin_padding),
                (vmain_min, vmain_max, vmain_padding)
            ], 1):
                fig.add_shape(
                    type="rect",
                    x0=dropout['start'], x1=dropout['end'],
                    y0=y_min - padding, y1=y_max + padding,
                    fillcolor="red",
                    opacity=0.15,
                    layer="below",
                    line_width=0,
                    row=row, col=1
                )
            
            # Add annotation for first few dropouts
            if i < 3:  # Show annotations for first 3 dropouts to avoid clutter
                fig.add_annotation(
                    x=dropout['start'] + (dropout['end'] - dropout['start']) / 2,
                    y=temp_max,
                    text=f"Gap {i+1}<br>{dropout['duration_str']}",
                    showarrow=True,
                    arrowhead=2,
                    arrowsize=1,
                    arrowwidth=1,
                    arrowcolor="red",
                    ax=0,
                    ay=-25,
                    bgcolor="white",
                    bordercolor="red",
                    borderwidth=1,
                    opacity=0.9,
                    font=dict(size=9, color="red"),
                    row=1, col=1
                )
    
    # Calculate statistics
    temp_mean = diag_df['Temp'].mean()
    temp_std = diag_df['Temp'].std()
    vin_mean = diag_df['Vin'].mean()
    vin_std = diag_df['Vin'].std()
    vmain_mean = diag_df['Vmain'].mean()
    vmain_std = diag_df['Vmain'].std()
    
    # Add statistics annotations
    temp_stats = f"μ={temp_mean:.1f}°C, σ={temp_std:.1f}°C, Range: {diag_df['Temp'].min():.1f}-{diag_df['Temp'].max():.1f}°C"
    vin_stats = f"μ={vin_mean:.2f}V, σ={vin_std:.3f}V, Range: {diag_df['Vin'].min():.2f}-{diag_df['Vin'].max():.2f}V"
    vmain_stats = f"μ={vmain_mean:.2f}V, σ={vmain_std:.3f}V, Range: {diag_df['Vmain'].min():.2f}-{diag_df['Vmain'].max():.2f}V"
    
    # Add dropout info to temperature stats
    if dropouts:
        temp_stats += f" | {len(dropouts)} gap(s)"
    
    # Update axes
    fig.update_yaxes(title_text="Temperature (°C)", row=1, col=1)
    fig.update_yaxes(title_text="Voltage (V)", row=2, col=1)
    fig.update_yaxes(title_text="Voltage (V)", row=3, col=1)
    
    # Only label x-axis on bottom plot
    fig.update_xaxes(title_text="", row=1, col=1)
    fig.update_xaxes(title_text="", row=2, col=1)
    fig.update_xaxes(title_text="Date/Time", row=3, col=1)
    
    # Update layout
    fig.update_layout(
        title={
            'text': f"{receiver_name.upper()} Environmental Diagnostics<br><sub>Temperature and Voltage Monitoring</sub>",
            'x': 0.5,
            'xanchor': 'center'
        },
        height=900,
        showlegend=False,
        hovermode='x unified',
        margin=dict(t=100, b=50),
        annotations=[
            dict(x=0.02, y=0.95, xref='paper', yref='paper', 
                 text=f"<b>Temperature:</b> {temp_stats}", 
                 showarrow=False, font=dict(size=10), xanchor='left'),
            dict(x=0.02, y=0.62, xref='paper', yref='paper', 
                 text=f"<b>Input Voltage:</b> {vin_stats}", 
                 showarrow=False, font=dict(size=10), xanchor='left'),
            dict(x=0.02, y=0.29, xref='paper', yref='paper', 
                 text=f"<b>Main Voltage:</b> {vmain_stats}", 
                 showarrow=False, font=dict(size=10), xanchor='left')
        ]
    )
    
    # Save plot
    output_file = output_dir / f"{receiver_name}_diagnostics.html"
    fig.write_html(str(output_file))
    print(f"  Generated diagnostic plots: {output_file.name}")
    
    # Generate daily summary statistics
    daily_stats = diag_df.groupby(diag_df['datetime'].dt.date).agg({
        'Temp': ['mean', 'min', 'max', 'std'],
        'Vin': ['mean', 'min', 'max', 'std'],
        'Vmain': ['mean', 'min', 'max', 'std']
    }).round(3)
    
    # Flatten column names
    daily_stats.columns = ['_'.join(col).strip() for col in daily_stats.columns.values]
    daily_stats.reset_index(inplace=True)
    daily_stats.rename(columns={'datetime': 'Date'}, inplace=True)
    
    # Save daily statistics
    stats_file = output_dir / f"{receiver_name}_diag_daily_stats.csv"
    daily_stats.to_csv(stats_file, index=False)
    print(f"  Saved daily statistics: {stats_file.name}")
    
    return fig

def process_ares_data(receiver_path, receiver_name, output_dir):
    """Process ARES data if available"""
    ares_path = receiver_path / "ARES"
    
    if not ares_path.exists():
        print(f"  No ARES directory found for {receiver_name}")
        return False
    
    # Check for already processed ARES file
    processed_file = output_dir / f"{receiver_name}_ares_processed.csv"
    
    if processed_file.exists():
        print(f"  Using existing ARES processed file: {processed_file.name}")
        
        # Run telemetry analyzer on it
        try:
            analyzer = TelemetryAnalyzer(processed_file, receiver_name.upper())
            analyzer.load_data()
            analyzer.identify_tags()
            analyzer.calculate_daily_stats()
            analyzer.calculate_hourly_stats()
            
            # Generate ARES report
            print(f"  Generating ARES analysis report...")
            analyzer.generate_html_report(output_dir)
            return True
        except Exception as e:
            print(f"  Error processing ARES data: {e}")
            return False
    else:
        print(f"  No processed ARES file found. Please run telemetry analyzer first.")
        print(f"  Expected file: {processed_file}")
        return False

def create_combined_report(receiver_name, has_ares, has_diag, output_dir):
    """Create a combined HTML report"""
    print(f"  Creating combined report for {receiver_name}...")
    
    report_title = f"{receiver_name.upper()} Complete Analysis Report"
    
    # Build sections based on available data
    sections = []
    
    if has_diag:
        diag_file = output_dir / f"{receiver_name}_diag_combined.csv"
        if diag_file.exists():
            diag_df = pd.read_csv(diag_file)
            diag_df['datetime'] = pd.to_datetime(diag_df['datetime'])
            
            sections.append(f"""
            <div class="section">
                <h2>Environmental Diagnostics (DIAG)</h2>
                <p>Temperature and voltage monitoring over the data collection period.</p>
                <iframe src="{receiver_name}_diagnostics.html"></iframe>
            </div>
            """)
    
    if has_ares:
        sections.append(f"""
        <div class="section">
            <h2>Telemetry Analysis (ARES)</h2>
            <p>Fish detection patterns and receiver performance metrics.</p>
            <iframe src="{receiver_name.upper()}_analysis_report.html"></iframe>
        </div>
        """)
    
    # List available data files
    data_files = []
    file_patterns = [
        (f"{receiver_name}_ares_processed.csv", "ARES Processed Data"),
        (f"{receiver_name}_diag_combined.csv", "DIAG Combined Data"),
        (f"{receiver_name}_diag_daily_stats.csv", "DIAG Daily Statistics"),
        (f"{receiver_name.upper()}_summary_stats.csv", "ARES Summary Statistics"),
        (f"{receiver_name.upper()}_tag_summary.csv", "Tag Summary")
    ]
    
    for filename, description in file_patterns:
        if (output_dir / filename).exists():
            data_files.append(f'<li><a href="{filename}">{description} (CSV)</a></li>')
    
    # Generate HTML
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{report_title}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            h1 {{ color: #2c3e50; }}
            h2 {{ color: #34495e; border-bottom: 2px solid #3498db; padding-bottom: 5px; }}
            .summary {{ background: #ecf0f1; padding: 15px; border-radius: 5px; margin: 20px 0; }}
            .section {{ margin: 30px 0; }}
            iframe {{ width: 100%; height: 600px; border: 1px solid #ddd; }}
        </style>
    </head>
    <body>
        <h1>{report_title}</h1>
        <div class="summary">
            <h3>Report Summary</h3>
            <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p><strong>Receiver:</strong> {receiver_name.upper()}</p>
            <p>This report combines all available data for this receiver.</p>
        </div>
        
        {''.join(sections)}
        
        <div class="section">
            <h2>Data Files</h2>
            <ul>
                {''.join(data_files)}
            </ul>
        </div>
    </body>
    </html>
    """
    
    combined_report = output_dir / f"{receiver_name}_complete_report.html"
    with open(combined_report, 'w') as f:
        f.write(html_content)
    print(f"  Generated combined report: {combined_report.name}")

def main():
    """Main processing function"""
    parser = argparse.ArgumentParser(description='Process receiver data with DIAG integration')
    parser.add_argument('--path', type=str, help='Path to data folder (default: current directory/data_folder)')
    parser.add_argument('--receiver', type=str, help='Specific receiver to process (e.g., rx8)')
    parser.add_argument('--output', type=str, help='Output directory for reports')
    
    args = parser.parse_args()
    
    print("="*60)
    print("Receiver Data Processing with DIAG Integration")
    print("="*60)
    
    # Set up paths
    base_dir = Path.cwd()
    
    if args.path:
        data_path = Path(args.path)
    else:
        # Try common locations
        if (base_dir / "data_folder").exists():
            data_path = base_dir / "data_folder"
        elif (base_dir / "testing").exists():
            data_path = base_dir / "testing"
        else:
            data_path = base_dir
    
    print(f"\nSearching for receivers in: {data_path}")
    
    # Find receivers with DIAG data
    receivers = find_receivers_with_diag(data_path)
    
    # Also check subdirectories one level deep
    for subdir in data_path.iterdir():
        if subdir.is_dir() and subdir.name not in ['reports', '__pycache__']:
            sub_receivers = find_receivers_with_diag(subdir)
            receivers.extend(sub_receivers)
    
    if not receivers:
        print("\nNo receivers with DIAG directories found!")
        print("Make sure your data structure has receiver folders with DIAG subdirectories.")
        return
    
    print(f"\nFound {len(receivers)} receiver(s) with DIAG data:")
    for rx in receivers:
        print(f"  - {rx['name']}: {rx['diag_files']} DIAG files")
    
    # Filter by specific receiver if requested
    if args.receiver:
        receivers = [rx for rx in receivers if rx['name'].lower() == args.receiver.lower()]
        if not receivers:
            print(f"\nReceiver '{args.receiver}' not found or has no DIAG data!")
            return
    
    # Process each receiver
    for rx in receivers:
        print("\n" + "="*40)
        print(f"Processing {rx['name'].upper()}")
        print("="*40)
        
        # Set output directory
        if args.output:
            output_dir = Path(args.output)
        else:
            # Default to reports folder in the same directory as the receiver
            output_dir = rx['path'].parent / "reports"
        
        output_dir.mkdir(parents=True, exist_ok=True)
        print(f"Output directory: {output_dir}")
        
        # Process DIAG data
        diag_df = process_diag_data(rx['diag_path'], rx['name'], output_dir)
        has_diag = diag_df is not None
        
        if has_diag:
            generate_diag_plots(diag_df, rx['name'], output_dir)
        
        # Process ARES data if available
        has_ares = process_ares_data(rx['path'], rx['name'], output_dir)
        
        # Create combined report
        if has_diag or has_ares:
            create_combined_report(rx['name'], has_ares, has_diag, output_dir)
        
        print(f"\nCompleted processing for {rx['name'].upper()}")
    
    print("\n" + "="*60)
    print("Processing Complete!")
    print("="*60)

if __name__ == "__main__":
    main()