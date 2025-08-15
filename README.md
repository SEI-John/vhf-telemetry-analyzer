# VHF Telemetry Data Analysis System

## Overview
A comprehensive Python-based analysis system for processing and visualizing VHF telemetry data from fish tracking receivers. The system features a new **unified interactive analyzer** that combines all processing steps and supports multiple data types (ARES telemetry, ORI original data, and DIAG diagnostics). It processes daily CSV files from multiple receivers, filters valid data, and generates detailed HTML reports with interactive visualizations including voltage and temperature monitoring.

## Purpose
This system was developed to:
- Prove receiver functionality and uptime
- Track fish movement patterns through VHF transmitter detections
- Analyze signal quality and antenna performance
- Identify unique tags and their residence times
- Generate professional reports for stakeholder review

## Features
- **Automated Data Processing**: Concatenates daily CSV files in chronological order
- **Data Validation**: Filters out invalid rows based on Protocol column
- **Tag Identification**: Normalizes frequencies and identifies unique frequency/code combinations
- **Interactive Visualizations**: 5 different chart types using Plotly
- **Comprehensive Statistics**: Daily, hourly, and per-tag analysis
- **Multi-Receiver Support**: Handles data from multiple receivers (Rx3, Rx10, etc.)

## System Requirements
- Python 3.8 or higher
- Windows/Linux/MacOS
- ~100MB free disk space for reports

## Installation

1. Clone or download this repository
2. Install required Python packages:
```bash
pip install pandas numpy plotly
```

## File Structure
```
vhf-telemetry-analyzer/
├── README.md                      # This file
├── CLAUDE.md                      # Claude Code instructions
├── CHANGELOG.md                   # Project changelog
├── unified_telemetry_analyzer.py  # NEW: All-in-one interactive analyzer
├── telemetry_analyzer.py          # Main analysis tool (used by unified)
├── process_receiver_data.py       # Step 1: Concatenate daily files
├── filter_valid_data.py          # Step 2: Filter valid data
├── process_receiver_with_diag.py  # Diagnostic data processor
├── verify_antenna_data.py        # Utility: Verify antenna distribution
├── docs/                          # Documentation folder
│   ├── QUICK_START_GUIDE.md     # 3-step quick reference
│   ├── TECHNICAL_DOCUMENTATION.md # Developer reference
│   ├── PROJECT_DOCUMENTATION.md  # Original specifications
│   ├── PROJECT_SUMMARY.md        # Complete file inventory
│   ├── TELEMETRY_SYSTEM_FEATURES.md # Feature documentation
│   └── UNIFIED_INGESTION_DESIGN.md  # System design docs
└── data_folder/                   # Data storage (auto-created)
    └── <project_name>/           # Your project folder
        ├── reports/              # Generated analysis reports
        │   ├── <receiver>_complete_report.html
        │   ├── <receiver>_summary_stats.csv
        │   └── ...
        └── <receiver_name>/      # Receiver data folders
            ├── ARES/            # Telemetry CSV files
            │   ├── AR250721.csv # Daily files (ARYYMMDD.csv)
            │   └── ...
            ├── DIAG/            # Diagnostic files (optional)
            │   ├── DG250721.CSV # Daily files (DGYYMMDD.CSV)
            │   └── ...
            └── ORI/             # Original data (optional)
```

## Usage

### Option A: Unified Interactive Analyzer (Recommended)
The new unified analyzer combines all processing steps and supports ARES/ORI/DIAG data:

```bash
python unified_telemetry_analyzer.py
```

Features:
- Interactive menu-driven interface
- Auto-discovery of receivers and data types
- Supports new folder structure (Rx*/ARES/, Rx*/DIAG/, etc.)
- Processes voltage and temperature diagnostics
- Handles both relative and absolute paths
- Generates all reports in one session

Expected data folder structure:
```
data_folder/
└── your_project/         # Project name you specify
    ├── <receiver_name>/  # Any folder name (e.g., rx3, Station_A, Tower_5)
    │   ├── ARES/        # Telemetry CSV files (AR*.csv)
    │   ├── ORI/         # Original data (optional)
    │   └── DIAG/        # Diagnostic files (DG*.CSV)
    └── <another_receiver>/  # Another receiver with any name
        └── [same structure]
```

**Note:** Receiver folders can have ANY name - the system identifies them by the presence of ARES/, ORI/, or DIAG/ subfolders.

### Option B: Manual 3-Step Process (Original method)

#### Step 1: Concatenate Daily CSV Files
Combines all daily CSV files for each receiver in chronological order.

```bash
python process_receiver_data.py
```

**Output:**
- `<receiver>_combined.csv` - All receiver data concatenated
- Creates combined CSV files for each receiver found

### Step 2: Filter Valid Data
Removes invalid rows (where Protocol is null, 'N/a', or blank).

```bash
python filter_valid_data.py
```

**Output:**
- `<receiver>_combined_filtered.csv` - Clean receiver data
- Filters out invalid protocol entries from combined files

### Step 3: Generate Analysis Reports
Creates comprehensive HTML reports with visualizations.

```bash
python telemetry_analyzer.py
```

**Output in `data_folder/<project>/reports/` folder:**
- `<receiver>_complete_report.html` - Interactive HTML report
- `<receiver>_summary_stats.csv` - Statistical summary
- `<receiver>_tag_summary.csv` - Detailed tag information
- `<receiver>_ares_processed.csv` - Processed telemetry data

## Data Format

### Input CSV Format
The system expects CSV files with these columns:
- **Date**: Format YY-MM-DD
- **Time**: Format HH:MM:SS.fff
- **Protocol**: Data validity indicator (must not be null/'N/a')
- **Freq**: Frequency in MHz
- **Code**: Transmitter code
- **Power**: Signal power in dBm
- **Noise Level**: Noise floor in dBm
- **Antenna**: Antenna number (1-4)

### Tag Identification
Tags are identified by the combination of:
- **Normalized Frequency**: Rounded to nearest 5 kHz (±3 kHz tolerance)
- **Code**: Integer transmitter code
- **Tag ID Format**: `frequency_code` (e.g., "150.215_45")

## Visualizations

The HTML report includes 5 interactive charts:

### 1. Daily Operation Calendar
- Heatmap showing detection counts per day
- Identifies operational gaps
- Weekend/weekday patterns

### 2. Daily Detection Summary
- Line chart of daily detection counts
- Bar chart of unique tags per day
- Trend analysis over time

### 3. 24-Hour Activity Pattern
- Hourly detection histogram
- Identifies peak activity times
- Helps understand fish behavior patterns

### 4. Signal Quality Analysis
- **Power Distribution**: Histogram of signal strength
- **SNR Distribution**: Signal-to-noise ratio histogram
- **Power Over Time**: Daily mean with min/max range
- **Antenna Usage**: Pie chart of detection distribution

### 5. Top 20 Detected Tags
- Bar chart of most frequently detected tags
- Shows residence time and detection counts
- Helps identify resident vs transient fish

## Statistics Generated

### Summary Statistics
- Total detections
- Unique tags identified
- Operational uptime percentage
- Peak detection day and hour
- Mean power and SNR

### Per-Tag Metrics
- First and last detection times
- Total detection count
- Residence time (hours)
- Mean signal power
- Primary antenna used

### Daily Metrics
- Detection count
- Unique tags
- Mean power/SNR
- Active hours

## Troubleshooting

### Common Issues

1. **Blank/Grey Charts**
   - Fixed by converting NumPy arrays to lists
   - All charts now use `.tolist()` for proper JSON serialization

2. **Date Parsing Errors**
   - Ensure CSV files follow AR + YYMMDD naming convention
   - Dates must be in YY-MM-DD format in the data

3. **Memory Issues with Large Files**
   - Process receivers separately
   - Consider date range filtering

4. **Missing Antenna Data**
   - Verify Antenna column exists in CSV
   - Check for valid antenna numbers (1-4)

## Technical Details

### Key Algorithms

1. **Frequency Normalization**
   - Rounds to nearest 5 kHz multiple
   - ±3 kHz tolerance for matching
   - Handles drift in transmitter frequencies

2. **Data Filtering**
   - Protocol-based validation
   - Removes test data and noise
   - Preserves all valid detections

3. **Residence Time Calculation**
   - Time between first and last detection
   - Per-tag basis
   - Helps identify movement patterns

### Performance
- Processes ~20,000 detections in < 5 seconds
- Generates reports in < 3 seconds
- HTML reports typically 2-5 MB

## Example Output

### Example: rx3 Receiver
- **Period**: July 21 - August 13, 2025
- **Detections**: 19,363
- **Unique Tags**: 344
- **Peak Hour**: 21:00 (9 PM)
- **Uptime**: 100%

### Example: rx10 Receiver
- **Period**: July 26 - August 12, 2025
- **Detections**: 3,332
- **Unique Tags**: 599
- **Peak Hour**: 20:00 (8 PM)
- **Uptime**: 100%

## Development History

### Version 1.0 (August 2025)
- Initial data processing pipeline
- Basic filtering and concatenation
- HTML report generation

### Key Fixes Applied
1. **HTML Generation**: Switched from manual assembly to `to_html()` method
2. **Data Serialization**: Added `.tolist()` conversion for all NumPy arrays
3. **Histogram Binning**: Implemented adaptive bin sizing
4. **Date Formatting**: Fixed datetime string conversion issues

## Additional Utilities

### verify_antenna_data.py
Standalone script to verify antenna distribution in the data:
```bash
python verify_antenna_data.py
```


## Future Enhancements
- Real-time data processing
- Database integration
- Automated email reports
- Tag movement path visualization
- Multi-site comparison tools
- API for data access

## Additional Documentation
For more detailed information, see the `docs/` folder:
- `docs/QUICK_START_GUIDE.md` - 3-step quick reference guide
- `docs/TECHNICAL_DOCUMENTATION.md` - In-depth technical reference
- `docs/PROJECT_DOCUMENTATION.md` - Original project specifications
- `docs/PROJECT_SUMMARY.md` - Complete file inventory and summary

## License
This software is provided as-is for VHF telemetry data analysis.

## Acknowledgments
Developed for fish telemetry research and receiver validation purposes.