#!/usr/bin/env python3
"""
Unified VHF Telemetry Analysis System
Processes ARES, ORI, and DIAG data from receiver exports
"""

import os
import sys
import json
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Import existing analyzer components
from telemetry_analyzer import TelemetryAnalyzer

class UnifiedTelemetryAnalyzer:
    """Main unified analysis system"""
    
    def __init__(self):
        self.project_path = None
        self.project_name = None
        self.receivers = []
        self.config = {}
        self.results = {}
        self.base_dir = Path.cwd()
        self.data_folder = self.base_dir / 'data_folder'
        
    def run(self):
        """Main entry point - interactive CLI"""
        self.show_header()
        self.check_data_folder()
        
        while True:
            choice = self.show_main_menu()
            
            if choice == '1':
                self.analyze_new_project()
            elif choice == '2':
                self.reanalyze_existing()
            elif choice == '3':
                self.view_reports()
            elif choice == '4':
                self.show_help()
            elif choice == '5':
                print("\nGoodbye!")
                sys.exit(0)
            else:
                print("\nInvalid choice. Please try again.")
    
    def show_header(self):
        """Display application header"""
        print("\n" + "="*60)
        print("     VHF TELEMETRY ANALYSIS SYSTEM")
        print("     Unified ARES/ORI/DIAG Processor")
        print("="*60)
    
    def check_data_folder(self):
        """Check if data_folder exists, create if needed"""
        if not self.data_folder.exists():
            print(f"\nData folder not found: {self.data_folder}")
            sys.stdout.flush()  # Force output
            create = input("Would you like to create it? [Y/n]: ").strip().lower()
            if create != 'n':
                try:
                    self.data_folder.mkdir(parents=True, exist_ok=True)
                    print(f"Created: {self.data_folder}")
                except Exception as e:
                    print(f"Error creating folder: {e}")
            else:
                print("Note: You'll need to specify full paths for data analysis.")
        else:
            print(f"\nData folder found: {self.data_folder}")
        sys.stdout.flush()  # Force output
    
    def show_main_menu(self):
        """Display main menu and get choice"""
        print("\nMain Menu:")
        print("1. Analyze new data export")
        print("2. Re-analyze existing project")
        print("3. View previous reports")
        print("4. Help & Documentation")
        print("5. Exit")
        sys.stdout.flush()  # Force output before input
        return input("\nSelect option [1-5]: ").strip()
    
    def analyze_new_project(self):
        """Process a new data export"""
        print("\n" + "-"*40)
        print("NEW PROJECT SETUP")
        print("-"*40)
        
        # Get project name
        self.project_name = input("\nEnter project name (or press Enter for auto): ").strip()
        if not self.project_name:
            self.project_name = f"project_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Get data path
        while True:
            print("\nEnter path to data folder:")
            print("  - Relative path (e.g., 'sample_project' or './my_data')")
            print("  - Full path (e.g., 'C:\\telemetry\\project1')")
            print("  - Press Enter to browse data_folder")
            
            data_path = input("\nPath: ").strip()
            
            # If empty, show what's in data_folder
            if not data_path:
                if self.data_folder.exists():
                    projects = [d for d in self.data_folder.iterdir() if d.is_dir()]
                    if projects:
                        print(f"\nAvailable projects in {self.data_folder}:")
                        for i, proj in enumerate(projects, 1):
                            print(f"  {i}. {proj.name}")
                        selection = input("\nSelect project number (or press Enter to specify path): ").strip()
                        if selection.isdigit():
                            idx = int(selection) - 1
                            if 0 <= idx < len(projects):
                                data_path = projects[idx]
                            else:
                                print("Invalid selection.")
                                continue
                        else:
                            continue
                    else:
                        print(f"\nNo projects found in {self.data_folder}")
                        continue
                else:
                    print("Data folder doesn't exist. Please specify a path.")
                    continue
            
            # Convert to Path object
            if not isinstance(data_path, Path):
                data_path = Path(data_path)
            
            # Handle relative paths
            if not data_path.is_absolute():
                # First check if it's relative to current directory
                if (self.base_dir / data_path).exists():
                    data_path = self.base_dir / data_path
                # Then check if it's in data_folder
                elif (self.data_folder / data_path).exists():
                    data_path = self.data_folder / data_path
                else:
                    print(f"Relative path not found: {data_path}")
                    print(f"  Checked: {self.base_dir / data_path}")
                    print(f"  Checked: {self.data_folder / data_path}")
                    continue
            
            # Validate path
            if not data_path.exists():
                print(f"Path does not exist: {data_path}")
                create = input("Create this directory? [y/N]: ").strip().lower()
                if create == 'y':
                    data_path.mkdir(parents=True, exist_ok=True)
                    print(f"Created: {data_path}")
                else:
                    continue
            
            if not data_path.is_dir():
                print(f"Path is not a directory: {data_path}")
                continue
            
            break
        
        self.project_path = data_path
        print(f"\nUsing project path: {self.project_path}")
        
        # Show what's in the directory
        print("\nDirectory contents:")
        items = list(self.project_path.iterdir())
        if items:
            folders = [item for item in items if item.is_dir()]
            files = [item for item in items if item.is_file()]
            
            if folders:
                print("  Folders:")
                for folder in sorted(folders)[:10]:  # Show first 10
                    print(f"    - {folder.name}/")
                if len(folders) > 10:
                    print(f"    ... and {len(folders) - 10} more folders")
            
            if files:
                print(f"  Files: {len(files)} files found")
        else:
            print("  (Empty directory)")
        
        # Discover structure
        print("\nScanning for receivers...")
        self.discover_receivers()
        
        if not self.receivers:
            print("\nNo receivers found! Expected structure:")
            print(f"  {self.project_path.name}/")
            print("    <receiver_name>/     (any folder name)")
            print("      ARES/              (telemetry data)")
            print("      ORI/               (optional - original data)")
            print("      DIAG/              (optional - diagnostics)")
            print("    <another_receiver>/")
            print("      ARES/")
            print("      ...")
            print("\nNote: A folder is recognized as a receiver if it contains")
            print("      at least one of: ARES/, ORI/, or DIAG/ subfolders")
            print("\nExample valid names: Rx3, Rx10, Station_A, North_Tower, etc.")
            return
        
        # Display found receivers
        print(f"\nFound {len(self.receivers)} receiver(s):")
        for rx in self.receivers:
            ares_count = len(rx['ares_files'])
            ori_count = len(rx['ori_files'])
            diag_count = len(rx['diag_files'])
            print(f"  [OK] {rx['name']} (ARES: {ares_count} files, ORI: {ori_count} files, DIAG: {diag_count} files)")
        
        # Process all?
        process_all = input("\nProcess all receivers? [Y/n]: ").strip().lower()
        if process_all == 'n':
            self.select_receivers()
        
        # Select data types
        self.select_data_types()
        
        # Set default config values
        self.config['generate_combined'] = True
        self.config['generate_diagnostics'] = True
        self.config['normalize_frequency'] = True
        self.config['frequency_tolerance'] = 3.0
        
        # Configure options
        if input("\nConfigure advanced options? [y/N]: ").strip().lower() == 'y':
            self.configure_advanced_options()
        
        # Process data
        print("\n" + "="*60)
        print("PROCESSING DATA")
        print("="*60)
        self.process_all_receivers()
        
        # Generate reports
        print("\n" + "="*60)
        print("GENERATING REPORTS")
        print("="*60)
        self.generate_all_reports()
        
        # Save project config
        self.save_project_config()
        
        print("\n" + "="*60)
        print("[OK] ANALYSIS COMPLETE!")
        print("="*60)
        print(f"\nReports saved to: {self.get_reports_path()}")
        
        if input("\nOpen reports folder? [Y/n]: ").strip().lower() != 'n':
            os.startfile(str(self.get_reports_path()))
    
    def discover_receivers(self):
        """Auto-detect receivers and data structure"""
        self.receivers = []
        
        for item in self.project_path.iterdir():
            if item.is_dir():
                # Check if this folder contains ARES, ORI, or DIAG subfolders
                has_ares = (item / 'ARES').exists()
                has_ori = (item / 'ORI').exists()
                has_diag = (item / 'DIAG').exists()
                
                # If it has at least one of these folders, it's a receiver
                if has_ares or has_ori or has_diag:
                    receiver_info = {
                        'name': item.name,
                        'path': item,
                        'ares_files': [],
                        'ori_files': [],
                        'diag_files': [],
                        'process': True
                    }
                    
                    # Check ARES folder
                    if has_ares:
                        ares_path = item / 'ARES'
                        receiver_info['ares_files'] = sorted(list(ares_path.glob('*.csv')))
                    
                    # Check ORI folder
                    if has_ori:
                        ori_path = item / 'ORI'
                        receiver_info['ori_files'] = sorted(list(ori_path.glob('*.csv')))
                    
                    # Check DIAG folder
                    if has_diag:
                        diag_path = item / 'DIAG'
                        receiver_info['diag_files'] = sorted(list(diag_path.glob('*.csv')))
                    
                    self.receivers.append(receiver_info)
        
        # Sort receivers by name
        self.receivers.sort(key=lambda x: x['name'])
    
    def select_receivers(self):
        """Let user select which receivers to process"""
        print("\nSelect receivers to process:")
        for i, rx in enumerate(self.receivers, 1):
            status = "[x]" if rx['process'] else "[ ]"
            print(f"  {i}. {status} {rx['name']}")
        
        print("\nEnter receiver numbers to toggle (comma-separated), or press Enter to continue:")
        choice = input("> ").strip()
        
        if choice:
            selections = [int(x.strip()) - 1 for x in choice.split(',') if x.strip().isdigit()]
            for idx in selections:
                if 0 <= idx < len(self.receivers):
                    self.receivers[idx]['process'] = not self.receivers[idx]['process']
            
            # Show updated selection
            print("\nUpdated selection:")
            for rx in self.receivers:
                if rx['process']:
                    print(f"  [OK] {rx['name']}")
    
    def select_data_types(self):
        """Let user select which data types to process"""
        self.config['process_ares'] = True
        self.config['process_ori'] = False  # Default off until we know format
        self.config['process_diag'] = True
        
        print("\nSelect data types to process:")
        print(f"  [{'x' if self.config['process_ares'] else ' '}] ARES - Receiver telemetry data")
        print(f"  [{'x' if self.config['process_ori'] else ' '}] ORI - Original data files")
        print(f"  [{'x' if self.config['process_diag'] else ' '}] DIAG - Voltage & temperature diagnostics")
        
        if input("\nModify selections? [y/N]: ").strip().lower() == 'y':
            self.config['process_ares'] = input("  Process ARES? [Y/n]: ").strip().lower() != 'n'
            self.config['process_ori'] = input("  Process ORI? [y/N]: ").strip().lower() == 'y'
            self.config['process_diag'] = input("  Process DIAG? [Y/n]: ").strip().lower() != 'n'
    
    def configure_advanced_options(self):
        """Configure advanced processing options"""
        print("\nAdvanced Options:")
        
        # Frequency normalization
        normalize = input("  Enable frequency normalization? [Y/n]: ").strip().lower()
        self.config['normalize_frequency'] = normalize != 'n'
        
        if self.config['normalize_frequency']:
            tolerance = input("  Frequency tolerance (kHz) [3]: ").strip()
            self.config['frequency_tolerance'] = float(tolerance) if tolerance else 3.0
        
        # Date range filtering
        use_date_filter = input("  Filter by date range? [y/N]: ").strip().lower()
        if use_date_filter == 'y':
            start_date = input("    Start date (YYYY-MM-DD): ").strip()
            end_date = input("    End date (YYYY-MM-DD): ").strip()
            self.config['date_range'] = {'start': start_date, 'end': end_date}
        
        # Report options
        self.config['generate_combined'] = input("  Generate combined report? [Y/n]: ").strip().lower() != 'n'
        self.config['generate_diagnostics'] = input("  Generate diagnostics summary? [Y/n]: ").strip().lower() != 'n'
    
    def process_all_receivers(self):
        """Process all selected receivers"""
        for rx in self.receivers:
            if not rx['process']:
                continue
            
            print(f"\nProcessing {rx['name']}...")
            
            # Process ARES data
            if self.config.get('process_ares', True) and rx['ares_files']:
                self.process_ares_data(rx)
            
            # Process ORI data
            if self.config.get('process_ori', False) and rx['ori_files']:
                self.process_ori_data(rx)
            
            # Process DIAG data
            if self.config.get('process_diag', True) and rx['diag_files']:
                self.process_diag_data(rx)
    
    def process_ares_data(self, receiver):
        """Process ARES telemetry data"""
        print(f"  [OK] Processing ARES data ({len(receiver['ares_files'])} files)...")
        
        # Concatenate all ARES files
        all_data = []
        for csv_file in receiver['ares_files']:
            try:
                df = pd.read_csv(csv_file)
                all_data.append(df)
            except Exception as e:
                print(f"    Warning: Could not read {csv_file.name}: {e}")
        
        if not all_data:
            print(f"    No valid ARES data found for {receiver['name']}")
            return
        
        # Combine all data
        combined_df = pd.concat(all_data, ignore_index=True)
        print(f"    Combined: {len(combined_df):,} total rows")
        
        # Filter invalid data
        combined_df.columns = combined_df.columns.str.strip()
        if 'Protocol' in combined_df.columns:
            valid_data = combined_df[
                combined_df['Protocol'].notna() & 
                (combined_df['Protocol'] != 'N/a') & 
                (combined_df['Protocol'].astype(str).str.strip() != '')
            ]
            print(f"    Filtered: {len(valid_data):,} valid rows ({len(valid_data)/len(combined_df)*100:.1f}%)")
        else:
            valid_data = combined_df
            print(f"    No Protocol column found, using all data")
        
        # Save processed data to files subdirectory
        output_path = self.get_files_path() / f"{receiver['name']}_ares_processed.csv"
        valid_data.to_csv(output_path, index=False)
        
        # Run telemetry analysis
        print(f"    Analyzing telemetry data...")
        analyzer = TelemetryAnalyzer(output_path, receiver['name'])
        report_path = analyzer.generate_html_report(self.get_files_path())
        
        # Store results
        if receiver['name'] not in self.results:
            self.results[receiver['name']] = {}
        self.results[receiver['name']]['ares'] = {
            'total_rows': len(combined_df),
            'valid_rows': len(valid_data),
            'report_path': str(report_path)
        }
    
    def process_ori_data(self, receiver):
        """Process ORI original data"""
        print(f"  [OK] Processing ORI data ({len(receiver['ori_files'])} files)...")
        # TODO: Implement ORI processing once format is known
        print("    ORI processing not yet implemented")
    
    def process_diag_data(self, receiver):
        """Process DIAG diagnostics data"""
        print(f"  [OK] Processing DIAG data ({len(receiver['diag_files'])} files)...")
        
        # Combine all DIAG files chronologically
        all_diag_data = []
        
        for diag_file in sorted(receiver['diag_files']):
            try:
                df = pd.read_csv(diag_file)
                # Add source file for tracking
                df['source_file'] = diag_file.name
                all_diag_data.append(df)
                print(f"    Loaded {diag_file.name}: {len(df)} records")
            except Exception as e:
                print(f"    Warning: Could not read {diag_file.name}: {e}")
        
        if all_diag_data:
            # Combine all dataframes
            combined_diag = pd.concat(all_diag_data, ignore_index=True)
            
            # Parse datetime
            combined_diag['datetime'] = pd.to_datetime(
                combined_diag['Date'] + ' ' + combined_diag['Time'],
                format='%Y-%m-%d %H:%M:%S',
                errors='coerce'
            )
            
            # Sort by datetime
            combined_diag = combined_diag.sort_values('datetime')
            
            # Store diagnostics data
            if receiver['name'] not in self.results:
                self.results[receiver['name']] = {}
            self.results[receiver['name']]['diag'] = combined_diag
            
            print(f"    Combined DIAG data: {len(combined_diag)} total records")
            print(f"    Date range: {combined_diag['datetime'].min()} to {combined_diag['datetime'].max()}")
            
            # Generate diagnostics plots
            self.generate_diagnostic_plots(receiver['name'], combined_diag)
        else:
            print("    No DIAG data found to process")
    
    def generate_diagnostic_plots(self, receiver_name, diag_df):
        """Generate voltage and temperature plots from DIAG data with dropout detection"""
        
        # Check if we have the required columns
        if not all(col in diag_df.columns for col in ['datetime', 'Temp', 'Vin', 'Vmain']):
            print(f"    Warning: Missing required columns in DIAG data")
            return
        
        # Sort by datetime to ensure proper gap detection
        diag_df = diag_df.sort_values('datetime')
        
        # Detect dropouts (gaps > 10 minutes)
        dropout_threshold = pd.Timedelta(minutes=10)
        diag_df['time_diff'] = diag_df['datetime'].diff()
        dropouts = []
        
        for idx, row in diag_df.iterrows():
            if pd.notna(row['time_diff']) and row['time_diff'] > dropout_threshold:
                # Found a dropout period
                dropout_start = diag_df.loc[idx-1, 'datetime'] if idx > 0 else diag_df['datetime'].iloc[0]
                dropout_end = row['datetime']
                dropout_duration = row['time_diff']
                dropouts.append({
                    'start': dropout_start,
                    'end': dropout_end,
                    'duration': dropout_duration,
                    'duration_str': str(dropout_duration).split('.')[0]  # Remove microseconds
                })
        
        if dropouts:
            print(f"    Detected {len(dropouts)} dropout period(s) in DIAG data")
            for i, dropout in enumerate(dropouts, 1):
                print(f"      Dropout {i}: {dropout['start'].strftime('%Y-%m-%d %H:%M')} to {dropout['end'].strftime('%Y-%m-%d %H:%M')} ({dropout['duration_str']})")
        
        # Create subplot figure with 3 rows for Temperature, Vin, and Vmain
        fig = make_subplots(
            rows=3, cols=1,
            subplot_titles=[
                'Temperature Over Time',
                'Input Voltage (Vin) Over Time',
                'Main Voltage (Vmain) Over Time'
            ],
            vertical_spacing=0.1
        )
        
        # Add temperature plot
        fig.add_trace(
            go.Scatter(
                x=diag_df['datetime'],
                y=diag_df['Temp'],
                mode='lines',
                name='Temperature',
                line=dict(color='red', width=1),
                hovertemplate='%{x}<br>Temperature: %{y:.2f}°C<extra></extra>'
            ),
            row=1, col=1
        )
        
        # Add Vin plot
        fig.add_trace(
            go.Scatter(
                x=diag_df['datetime'],
                y=diag_df['Vin'],
                mode='lines',
                name='Vin',
                line=dict(color='blue', width=1),
                hovertemplate='%{x}<br>Vin: %{y:.2f}V<extra></extra>'
            ),
            row=2, col=1
        )
        
        # Add Vmain plot
        fig.add_trace(
            go.Scatter(
                x=diag_df['datetime'],
                y=diag_df['Vmain'],
                mode='lines',
                name='Vmain',
                line=dict(color='green', width=1),
                hovertemplate='%{x}<br>Vmain: %{y:.2f}V<extra></extra>'
            ),
            row=3, col=1
        )
        
        # Add dropout shading to all subplots
        if dropouts:
            # Get y-axis ranges for shading
            temp_min, temp_max = diag_df['Temp'].min(), diag_df['Temp'].max()
            vin_min, vin_max = diag_df['Vin'].min(), diag_df['Vin'].max()
            vmain_min, vmain_max = diag_df['Vmain'].min(), diag_df['Vmain'].max()
            
            # Add a bit of padding to the shading
            temp_padding = (temp_max - temp_min) * 0.1
            vin_padding = (vin_max - vin_min) * 0.1
            vmain_padding = (vmain_max - vmain_min) * 0.1
            
            for dropout in dropouts:
                # Add shaded region for temperature plot
                fig.add_shape(
                    type="rect",
                    x0=dropout['start'], x1=dropout['end'],
                    y0=temp_min - temp_padding, y1=temp_max + temp_padding,
                    fillcolor="red",
                    opacity=0.2,
                    layer="below",
                    line_width=0,
                    row=1, col=1
                )
                
                # Add shaded region for Vin plot
                fig.add_shape(
                    type="rect",
                    x0=dropout['start'], x1=dropout['end'],
                    y0=vin_min - vin_padding, y1=vin_max + vin_padding,
                    fillcolor="red",
                    opacity=0.2,
                    layer="below",
                    line_width=0,
                    row=2, col=1
                )
                
                # Add shaded region for Vmain plot
                fig.add_shape(
                    type="rect",
                    x0=dropout['start'], x1=dropout['end'],
                    y0=vmain_min - vmain_padding, y1=vmain_max + vmain_padding,
                    fillcolor="red",
                    opacity=0.2,
                    layer="below",
                    line_width=0,
                    row=3, col=1
                )
                
                # Add annotation for first dropout only (to avoid clutter)
                if dropout == dropouts[0]:
                    fig.add_annotation(
                        x=dropout['start'] + (dropout['end'] - dropout['start']) / 2,
                        y=temp_max,
                        text=f"Data Gap<br>{dropout['duration_str']}",
                        showarrow=True,
                        arrowhead=2,
                        arrowsize=1,
                        arrowwidth=1,
                        arrowcolor="red",
                        ax=0,
                        ay=-30,
                        bgcolor="white",
                        bordercolor="red",
                        borderwidth=1,
                        font=dict(size=10, color="red"),
                        row=1, col=1
                    )
        
        # Calculate statistics for annotations
        temp_stats = f"Mean: {diag_df['Temp'].mean():.1f}°C, Range: {diag_df['Temp'].min():.1f}-{diag_df['Temp'].max():.1f}°C"
        vin_stats = f"Mean: {diag_df['Vin'].mean():.2f}V, Range: {diag_df['Vin'].min():.2f}-{diag_df['Vin'].max():.2f}V"
        vmain_stats = f"Mean: {diag_df['Vmain'].mean():.2f}V, Range: {diag_df['Vmain'].min():.2f}-{diag_df['Vmain'].max():.2f}V"
        
        # Add dropout info to stats if any were found
        if dropouts:
            dropout_info = f" | {len(dropouts)} dropout(s) detected"
            temp_stats += dropout_info
        
        # Update axes labels
        fig.update_yaxes(title_text="Temperature (°C)", row=1, col=1)
        fig.update_yaxes(title_text="Voltage (V)", row=2, col=1)
        fig.update_yaxes(title_text="Voltage (V)", row=3, col=1)
        fig.update_xaxes(title_text="Date/Time", row=3, col=1)
        
        # Update layout
        fig.update_layout(
            title=f"{receiver_name} - Environmental Diagnostics<br><sub>Temperature and Voltage Monitoring</sub>",
            height=900,
            showlegend=False,
            hovermode='x unified',
            annotations=[
                dict(x=0.5, y=0.93, xref='paper', yref='paper', text=temp_stats, showarrow=False, font=dict(size=10)),
                dict(x=0.5, y=0.60, xref='paper', yref='paper', text=vin_stats, showarrow=False, font=dict(size=10)),
                dict(x=0.5, y=0.27, xref='paper', yref='paper', text=vmain_stats, showarrow=False, font=dict(size=10))
            ]
        )
        
        # Save plot to files subdirectory
        output_path = self.get_files_path() / f"{receiver_name}_diagnostics.html"
        fig.write_html(str(output_path))
        print(f"    Generated diagnostics plot: {output_path.name}")
        
        # Also save combined DIAG data to CSV in files subdirectory
        csv_file = self.get_files_path() / f"{receiver_name}_diag_combined.csv"
        diag_df.to_csv(csv_file, index=False)
        print(f"    Saved combined DIAG data: {csv_file.name}")
    
    def generate_all_reports(self):
        """Generate all configured reports"""
        # Individual reports are already generated during processing
        
        # Generate combined report if requested
        if self.config.get('generate_combined', True):
            self.generate_combined_report()
        
        # Generate diagnostics summary if requested
        if self.config.get('generate_diagnostics', True):
            self.generate_diagnostics_summary()
    
    def generate_combined_report(self):
        """Generate combined HTML report integrating all data types"""
        print("\nGenerating combined reports...")
        
        reports_path = self.get_reports_path()
        files_path = self.get_files_path()
        
        # Generate a combined report for each receiver
        for receiver in self.receivers:
            if not receiver.get('process', False):
                continue
                
            receiver_name = receiver['name']
            print(f"  Creating combined report for {receiver_name}...")
            
            # Check what data types are available for this receiver (in files subdirectory)
            has_ares = (files_path / f"{receiver_name.upper()}_analysis_report.html").exists()
            has_diag = (files_path / f"{receiver_name}_diagnostics.html").exists()
            
            if not has_ares and not has_diag:
                print(f"    No reports found for {receiver_name}, skipping")
                continue
            
            # Build HTML sections
            sections = []
            data_files = []
            
            # Get date range if DIAG data exists
            date_range = "Unknown"
            if has_diag:
                diag_csv = files_path / f"{receiver_name}_diag_combined.csv"
                if diag_csv.exists():
                    try:
                        diag_df = pd.read_csv(diag_csv)
                        if 'datetime' in diag_df.columns:
                            diag_df['datetime'] = pd.to_datetime(diag_df['datetime'])
                            date_range = f"{diag_df['datetime'].min().strftime('%Y-%m-%d')} to {diag_df['datetime'].max().strftime('%Y-%m-%d')}"
                    except:
                        pass
                
                sections.append(f"""
                <div class="section">
                    <h2>Environmental Diagnostics (DIAG)</h2>
                    <p>Temperature and voltage monitoring over the data collection period.</p>
                    <iframe src="files/{receiver_name}_diagnostics.html"></iframe>
                </div>
                """)
            
            if has_ares:
                sections.append(f"""
                <div class="section">
                    <h2>Telemetry Analysis (ARES)</h2>
                    <p>Fish detection patterns and receiver performance metrics.</p>
                    <iframe src="files/{receiver_name.upper()}_analysis_report.html"></iframe>
                </div>
                """)
            
            # List available data files (now in files subdirectory)
            file_patterns = [
                (f"{receiver_name}_ares_processed.csv", "ARES Processed Data"),
                (f"{receiver_name.upper()}_ares_processed.csv", "ARES Processed Data"),
                (f"{receiver_name}_diag_combined.csv", "DIAG Combined Data"),
                (f"{receiver_name}_diag_daily_stats.csv", "DIAG Daily Statistics"),
                (f"{receiver_name.upper()}_summary_stats.csv", "ARES Summary Statistics"),
                (f"{receiver_name.upper()}_tag_summary.csv", "Tag Summary")
            ]
            
            for filename, description in file_patterns:
                if (files_path / filename).exists():
                    data_files.append(f'<li><a href="files/{filename}">{description} (CSV)</a></li>')
            
            # Generate HTML
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>{receiver_name.upper()} Complete Analysis Report</title>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 20px; }}
                    h1 {{ color: #2c3e50; }}
                    h2 {{ color: #34495e; border-bottom: 2px solid #3498db; padding-bottom: 5px; }}
                    .summary {{ background: #ecf0f1; padding: 15px; border-radius: 5px; margin: 20px 0; }}
                    .section {{ margin: 30px 0; }}
                    iframe {{ width: 100%; height: 600px; border: 1px solid #ddd; }}
                    .data-files {{ background: #f8f9fa; padding: 15px; border-radius: 5px; }}
                    .data-files ul {{ list-style-type: none; padding-left: 0; }}
                    .data-files li {{ padding: 5px 0; }}
                    .data-files a {{ color: #3498db; text-decoration: none; }}
                    .data-files a:hover {{ text-decoration: underline; }}
                </style>
            </head>
            <body>
                <h1>{receiver_name.upper()} Receiver - Complete Analysis Report</h1>
                <div class="summary">
                    <h3>Report Summary</h3>
                    <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p><strong>Receiver:</strong> {receiver_name.upper()}</p>
                    <p><strong>Data Period:</strong> {date_range}</p>
                    <p><strong>Data Types:</strong> {', '.join([d for d in ['ARES' if has_ares else '', 'DIAG' if has_diag else ''] if d])}</p>
                    <p>This report combines all available data types for comprehensive analysis.</p>
                </div>
                
                {''.join(sections)}
                
                <div class="section data-files">
                    <h2>Data Files</h2>
                    <ul>
                        {''.join(data_files) if data_files else '<li>No data files found</li>'}
                    </ul>
                </div>
                
                <div style="margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; text-align: center; color: #666;">
                    <small>Generated by VHF Telemetry Analysis System v2.0</small>
                </div>
            </body>
            </html>
            """
            
            # Save combined report
            combined_report_path = reports_path / f"{receiver_name}_complete_report.html"
            with open(combined_report_path, 'w') as f:
                f.write(html_content)
            print(f"    Generated: {combined_report_path.name}")
    
    def generate_diagnostics_summary(self):
        """Generate diagnostics summary report"""
        print("\nGenerating diagnostics summary...")
        # TODO: Implement diagnostics summary
        print("  Diagnostics summary in development")
    
    def get_reports_path(self):
        """Get or create reports directory"""
        reports_path = self.project_path / 'reports'
        reports_path.mkdir(exist_ok=True)
        return reports_path
    
    def get_files_path(self):
        """Get or create files subdirectory within reports"""
        files_path = self.get_reports_path() / 'files'
        files_path.mkdir(exist_ok=True)
        return files_path
    
    def save_project_config(self):
        """Save project configuration for future reference"""
        config_data = {
            'project_name': self.project_name,
            'project_path': str(self.project_path),
            'created': datetime.now().isoformat(),
            'receivers': [rx['name'] for rx in self.receivers if rx['process']],
            'config': self.config,
            'results': self.results
        }
        
        config_path = self.get_reports_path() / 'project_config.json'
        with open(config_path, 'w') as f:
            json.dump(config_data, f, indent=2, default=str)
        
        print(f"\nProject configuration saved to: {config_path}")
    
    def reanalyze_existing(self):
        """Re-analyze an existing project with updated parameters or reprocess data"""
        print("\n" + "-"*40)
        print("RE-ANALYZE EXISTING PROJECT")
        print("-"*40)
        
        # Find existing project configurations in data_folder
        config_files = []
        if self.data_folder.exists():
            config_files = list(self.data_folder.glob("**/project_config.json"))
        
        if not config_files:
            print("\nNo existing projects found.")
            print("Please analyze a new project first.")
            input("\nPress Enter to continue...")
            return
        
        print("\nFound existing projects:")
        valid_configs = []
        
        for config_file in config_files:
            try:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                    valid_configs.append({
                        'file': config_file,
                        'config': config,
                        'name': config.get('project_name', f"Project in {config_file.parent.name}"),
                        'created': config.get('created', config.get('date_processed', 'Unknown')),
                        'receivers': config.get('receivers', []),
                        'path': config_file.parent
                    })
            except Exception as e:
                # Skip unreadable configs silently or add as unnamed project
                valid_configs.append({
                    'file': config_file,
                    'config': None,
                    'name': f"Project in {config_file.parent.name}",
                    'created': 'Unknown',
                    'receivers': [],
                    'path': config_file.parent,
                    'error': str(e)
                })
        
        if not valid_configs:
            print("\nNo valid project configurations found.")
            input("\nPress Enter to continue...")
            return
        
        # Display valid projects
        for i, project in enumerate(valid_configs, 1):
            print(f"\n{i}. {project['name']}")
            print(f"   Location: {project['path']}")
            print(f"   Created: {project['created']}")
            if project['receivers']:
                print(f"   Receivers: {', '.join(project['receivers'])}")
            if 'error' in project:
                print(f"   Note: Config file may be corrupted")
        
        print("\n0. Cancel")
        
        choice = input("\nSelect project to reanalyze [1-{}]: ".format(len(valid_configs))).strip()
        
        if choice == '0':
            return
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(valid_configs):
                selected_project = valid_configs[idx]
                
                if selected_project['config'] is None:
                    print("\nError: Cannot read project configuration.")
                    print("The config file may be corrupted or incomplete.")
                    input("\nPress Enter to continue...")
                    return
                
                # Load project configuration
                full_config = selected_project['config']
                self.config = full_config.get('config', {})
                self.project_name = full_config.get('project_name', selected_project['name'])
                self.project_path = selected_project['path'].parent  # Get parent of reports dir
                self.receivers = []
                
                # Rebuild receivers list from saved config
                for receiver_name in full_config.get('receivers', []):
                    receiver_path = self.project_path / receiver_name
                    
                    # Scan for data files
                    ares_path = receiver_path / 'ARES'
                    ori_path = receiver_path / 'ORI'
                    diag_path = receiver_path / 'DIAG'
                    
                    ares_files = []
                    ori_files = []
                    diag_files = []
                    
                    if ares_path.exists():
                        ares_files = sorted(list(ares_path.glob('*.csv')) + list(ares_path.glob('*.CSV')))
                    
                    if ori_path.exists():
                        ori_files = sorted(list(ori_path.glob('*.csv')) + list(ori_path.glob('*.CSV')))
                    
                    if diag_path.exists():
                        diag_files = sorted(list(diag_path.glob('*.csv')) + list(diag_path.glob('*.CSV')))
                    
                    self.receivers.append({
                        'name': receiver_name,
                        'process': True,
                        'path': receiver_path,
                        'ares_files': ares_files,
                        'ori_files': ori_files,
                        'diag_files': diag_files
                    })
                
                config_file = selected_project['file']
                
                print(f"\nReanalyzing: {selected_project['name']}")
                
                # Options for reanalysis
                print("\nReanalysis Options:")
                print("1. Regenerate all reports with current data")
                print("2. Update visualization parameters")
                print("3. Reprocess raw data files")
                print("4. Add new data files to existing project")
                
                option = input("\nSelect option [1-4]: ").strip()
                
                if option == '1':
                    # Regenerate reports from existing processed data
                    print("\nRegenerating all reports...")
                    self.output_dir = config_file.parent
                    self.project_path = self.output_dir.parent  # Set project path for get_files_path()
                    
                    # Instead of reprocessing, just regenerate visualizations from existing CSVs
                    for receiver in self.receivers:
                        receiver_name = receiver['name']
                        print(f"\n  Regenerating reports for {receiver_name}...")
                        
                        # Check for existing processed ARES data (in files subdirectory)
                        files_dir = self.output_dir / 'files'
                        if not files_dir.exists():
                            files_dir = self.output_dir  # Fallback to old structure
                        
                        ares_processed = files_dir / f"{receiver_name}_ares_processed.csv"
                        if not ares_processed.exists():
                            ares_processed = files_dir / f"{receiver_name.upper()}_ares_processed.csv"
                        
                        if ares_processed.exists():
                            print(f"    Regenerating ARES report from: {ares_processed.name}")
                            analyzer = TelemetryAnalyzer(ares_processed, receiver_name.upper())
                            analyzer.load_data()
                            analyzer.identify_tags()
                            analyzer.calculate_daily_stats()
                            analyzer.calculate_hourly_stats()
                            analyzer.generate_html_report(files_dir)  # Save to files subdirectory
                        
                        # Check for existing DIAG data
                        diag_combined = files_dir / f"{receiver_name}_diag_combined.csv"
                        if diag_combined.exists():
                            print(f"    Regenerating DIAG plots from: {diag_combined.name}")
                            diag_df = pd.read_csv(diag_combined)
                            if 'datetime' in diag_df.columns:
                                diag_df['datetime'] = pd.to_datetime(diag_df['datetime'])
                            self.generate_diagnostic_plots(receiver_name, diag_df)
                    
                    # Generate combined reports
                    self.generate_all_reports()
                    print("\nReports regenerated successfully!")
                    
                elif option == '2':
                    # Update parameters
                    print("\nVisualization parameters update - Feature in development")
                    # TODO: Implement parameter updates
                    
                elif option == '3':
                    # Reprocess raw data
                    print("\nReprocessing raw data files...")
                    self.output_dir = config_file.parent
                    
                    # Process all receivers with their raw data
                    self.process_all_receivers()
                    
                    # Then generate all reports
                    self.generate_all_reports()
                    print("\nData reprocessed and reports generated successfully!")
                    
                elif option == '4':
                    # Add new data
                    print("\nAdding new data files - Feature in development")
                    # TODO: Implement incremental data addition
                
        except (ValueError, IndexError):
            print("Invalid selection")
    
    def view_reports(self):
        """View and open previous reports"""
        print("\n" + "-"*40)
        print("VIEW REPORTS")
        print("-"*40)
        
        # Find all report directories - search in common locations
        possible_paths = []
        
        # Look in data_folder subdirectories
        if self.data_folder.exists():
            possible_paths.extend(self.data_folder.glob("**/reports"))
        
        # Also check if we have a project path set
        if self.project_path and self.project_path.exists():
            reports_path = self.project_path / 'reports'
            if reports_path.exists():
                possible_paths.append(reports_path)
        
        # Remove duplicates and non-existent paths
        possible_paths = list(set(p for p in possible_paths if p.exists()))
        
        if not possible_paths:
            print("\nNo report directories found.")
            print("Please analyze a project first to generate reports.")
            input("\nPress Enter to continue...")
            return
        
        # Look for HTML reports and CSV files in all found paths
        html_reports = []
        csv_files = []
        
        for reports_path in possible_paths:
            # Look for complete reports at top level
            html_reports.extend(reports_path.glob("*_complete_report.html"))
            
            # Look for other reports in files subdirectory
            files_subdir = reports_path / 'files'
            if files_subdir.exists():
                html_reports.extend(files_subdir.glob("*_report.html"))
                html_reports.extend(files_subdir.glob("*_diagnostics.html"))
                csv_files.extend(files_subdir.glob("*_summary*.csv"))
                csv_files.extend(files_subdir.glob("*_combined.csv"))
                csv_files.extend(files_subdir.glob("*_stats.csv"))
            else:
                # Fallback to old structure
                html_reports.extend(reports_path.glob("*_report.html"))
                html_reports.extend(reports_path.glob("*_diagnostics.html"))
                csv_files.extend(reports_path.glob("*_summary*.csv"))
                csv_files.extend(reports_path.glob("*_combined.csv"))
                csv_files.extend(reports_path.glob("*_stats.csv"))
        
        if not html_reports and not csv_files:
            print("\nNo reports found.")
            print("Please analyze a project first to generate reports.")
            input("\nPress Enter to continue...")
            return
        
        print("\nAvailable Reports:")
        
        # Group by directory
        report_dirs = {}
        for report in html_reports + csv_files:
            dir_name = report.parent.name
            if dir_name not in report_dirs:
                report_dirs[dir_name] = {'html': [], 'csv': []}
            
            if report.suffix == '.html':
                report_dirs[dir_name]['html'].append(report)
            else:
                report_dirs[dir_name]['csv'].append(report)
        
        # Display grouped reports
        all_reports = []
        for dir_name, files in report_dirs.items():
            print(f"\n{dir_name}/")
            
            for html_file in sorted(files['html']):
                all_reports.append(html_file)
                print(f"  {len(all_reports)}. [HTML] {html_file.name}")
            
            for csv_file in sorted(files['csv']):
                all_reports.append(csv_file)
                print(f"  {len(all_reports)}. [CSV]  {csv_file.name}")
        
        print("\n0. Return to main menu")
        
        # Get user choice
        choice = input(f"\nSelect report to open [1-{len(all_reports)}]: ").strip()
        
        if choice == '0':
            return
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(all_reports):
                report_file = all_reports[idx]
                
                # Open the file
                import webbrowser
                import subprocess
                import platform
                
                print(f"\nOpening: {report_file.name}")
                
                if report_file.suffix == '.html':
                    # Open HTML in browser
                    webbrowser.open(f'file://{report_file.absolute()}')
                    print("Report opened in web browser")
                else:
                    # Open CSV with default application
                    if platform.system() == 'Windows':
                        os.startfile(str(report_file))
                    elif platform.system() == 'Darwin':  # macOS
                        subprocess.run(['open', str(report_file)])
                    else:  # Linux
                        subprocess.run(['xdg-open', str(report_file)])
                    print("File opened with default application")
                
                # Show file info
                print(f"\nFile location: {report_file}")
                print(f"File size: {report_file.stat().st_size / 1024:.1f} KB")
                
                # For CSV files, show preview
                if report_file.suffix == '.csv':
                    print("\nPreview (first 5 rows):")
                    try:
                        df = pd.read_csv(report_file)
                        print(df.head())
                        print(f"\nTotal rows: {len(df)}")
                        print(f"Columns: {', '.join(df.columns)}")
                    except Exception as e:
                        print(f"Could not preview: {e}")
                
                input("\nPress Enter to continue...")
                
        except (ValueError, IndexError):
            print("Invalid selection")
        except Exception as e:
            print(f"Error opening file: {e}")
            input("\nPress Enter to continue...")
    
    def show_help(self):
        """Show help and documentation"""
        print("\n" + "-"*40)
        print("HELP & DOCUMENTATION")
        print("-"*40)
        print("""
Expected Directory Structure:
  your_data_folder/
    <receiver_name>/     # Any folder name (e.g., Rx3, Station_A, North_Tower)
      ARES/              # Telemetry data
        *.csv            # Daily CSV files
      ORI/               # Original data (optional)
        *.csv
      DIAG/              # Diagnostics (optional)
        voltage.csv      # Voltage measurements
        temperature.csv  # Temperature measurements
    <another_receiver>/  # Another receiver
      ARES/
      ORI/
      DIAG/

Processing Steps:
1. Place your data in the structure above
2. Run this script and select 'Analyze new data export'
3. Point to your data folder
4. Select which receivers and data types to process
5. Reports will be generated in a 'reports' folder

For more information, see docs/UNIFIED_INGESTION_DESIGN.md
        """)
        input("\nPress Enter to continue...")


def main():
    """Main entry point"""
    try:
        analyzer = UnifiedTelemetryAnalyzer()
        analyzer.run()
    except KeyboardInterrupt:
        print("\n\nAnalysis cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()