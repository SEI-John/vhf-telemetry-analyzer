# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview
VHF Telemetry Data Analysis System for processing fish tracking receiver data. Analyzes ARES telemetry, ORI original data, and DIAG diagnostics from multiple receivers to track fish movement patterns and validate receiver functionality.

## Commands

### Setup Environment
```bash
pip install pandas numpy plotly
```

### Run Analysis
```bash
# Recommended: Interactive unified analyzer
python unified_telemetry_analyzer.py

# Alternative: Manual 3-step process
python process_receiver_data.py        # Step 1: Combine daily CSV files
python filter_valid_data.py           # Step 2: Filter valid data
python telemetry_analyzer.py           # Step 3: Generate HTML reports
```

### Verify Data
```bash
python verify_antenna_data.py         # Check antenna distribution
```

## Architecture and Data Flow

### Data Structure
The system expects receiver data organized as:
```
data_folder/
└── <project_name>/
    └── <receiver_name>/      # Any folder name (e.g., rx3, Station_A)
        ├── ARES/            # Telemetry CSV files (AR*.csv)
        ├── ORI/             # Original data files (optional)
        └── DIAG/            # Diagnostic files (DG*.CSV)
```

### Processing Pipeline
1. **Data Discovery**: `UnifiedTelemetryAnalyzer` auto-discovers receivers by looking for ARES/ORI/DIAG subfolders
2. **Data Concatenation**: Combines daily CSV files (AR/DG format) in chronological order
3. **Validation**: Filters rows where Protocol column is valid (not null/'N/a')
4. **Tag Identification**: Normalizes frequencies (±3 kHz tolerance) and creates unique tag IDs (frequency_code)
5. **Analysis**: Generates statistics and visualizations using `TelemetryAnalyzer` class
6. **Report Generation**: Creates interactive HTML reports with Plotly charts

### Key Components
- `unified_telemetry_analyzer.py`: Main interactive CLI, orchestrates all processing
- `telemetry_analyzer.py`: Core analysis engine (TelemetryAnalyzer class), generates reports
- `process_receiver_data.py`: Concatenates daily CSV files from receiver folders
- `filter_valid_data.py`: Validates and cleans concatenated data
- `process_receiver_with_diag.py`: Handles diagnostic data processing

### Data Processing Details
- **CSV Naming**: Files follow AR/DG + YYMMDD format (e.g., AR250721.csv)
- **Date Format**: YY-MM-DD in data, parsed from filenames
- **Frequency Normalization**: Rounds to nearest 5 kHz for tag matching
- **Signal Quality**: Calculates SNR from Power and Noise Level columns
- **Residence Time**: Time between first and last detection per tag

### Visualization Components
All charts use Plotly for interactivity:
- Daily operation calendar (heatmap)
- Detection trends (line/bar charts)
- 24-hour activity patterns (histogram)
- Signal quality analysis (power/SNR distributions)
- Antenna usage (pie chart)
- Top detected tags (bar chart)

### Output Files
Reports are saved to `data_folder/<project>/reports/`:
- `<receiver>_complete_report.html`: Full interactive report
- `<receiver>_summary_stats.csv`: Statistical summary
- `<receiver>_tag_summary.csv`: Per-tag metrics
- `<receiver>_ares_processed.csv`: Cleaned telemetry data
- `<receiver>_diag_combined.csv`: Processed diagnostics