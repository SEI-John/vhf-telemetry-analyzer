# VHF Telemetry Analysis System - Feature Documentation

## Overview
The VHF Telemetry Analysis System provides comprehensive tools for processing and analyzing telemetry data from fish tracking receivers, including both detection data (ARES) and environmental diagnostics (DIAG).

## Main Components

### 1. unified_telemetry_analyzer.py
Interactive CLI application with menu-driven interface for comprehensive data analysis.

### 2. process_receiver_with_diag.py
Command-line tool for batch processing receivers with DIAG data integration.

### 3. telemetry_analyzer.py
Core analysis engine for ARES telemetry data processing.

---

## Feature Descriptions

### Option 1: Analyze New Data Export
**Purpose**: Process fresh data from receiver exports

**Capabilities**:
- Auto-detects receiver folders in data directory
- Identifies ARES, ORI, and DIAG subdirectories
- Processes multiple receivers in one session
- Combines daily files chronologically
- Generates comprehensive reports

**Output**:
- HTML interactive visualizations
- CSV summary statistics
- Combined data files
- Project configuration for future reference

### Option 2: Re-analyze Existing Project
**Purpose**: Revisit and reprocess previously analyzed projects

**Functions**:
1. **Find Existing Projects**: Searches for saved project configurations
2. **Display Project Info**: Shows project name, date, and receivers
3. **Reanalysis Options**:
   - **Regenerate Reports**: Create fresh visualizations with existing data
   - **Update Parameters**: Modify visualization settings (in development)
   - **Reprocess Raw Data**: Re-run entire processing pipeline
   - **Add New Data**: Incrementally add new daily files (in development)

**Use Cases**:
- Fix report issues without full reprocessing
- Apply new visualization styles
- Include newly arrived daily data
- Regenerate after data quality fixes

### Option 3: View Previous Reports
**Purpose**: Browse and open previously generated reports

**Features**:
- **Auto-discovery**: Finds all reports in data folder
- **Organized Display**: Groups by project/directory
- **File Types**:
  - HTML reports → Opens in web browser
  - CSV files → Opens with default spreadsheet app
- **Preview Feature**: Shows first 5 rows of CSV files
- **File Info**: Displays location and size

**Benefits**:
- Quick access to historical analyses
- Easy comparison between time periods
- Simple report sharing
- Data export for further analysis

### Option 4: Help & Documentation
**Purpose**: Display usage instructions and expected data structure

**Shows**:
- Directory structure requirements
- File naming conventions
- Processing steps
- Data format expectations

---

## DIAG Data Integration

### What DIAG Data Contains
- **Temperature**: Environmental temperature in °C
- **Vin**: Input voltage to the receiver
- **Vmain**: Main system voltage
- **Timestamps**: Date and time of each measurement

### Processing Features
1. **Automatic Combination**: Merges all daily DIAG files (DG*.CSV)
2. **Chronological Sorting**: Orders data by datetime
3. **Statistical Analysis**: Calculates mean, range, and standard deviation
4. **Daily Summaries**: Aggregates metrics by day

### Visualizations
Three time-series plots showing:
- Temperature variations over time
- Input voltage stability
- Main voltage consistency

Each plot includes:
- Interactive hover details
- Statistical annotations
- Trend visualization
- Unified time axis for correlation

---

## Command-Line Tools

### process_receiver_with_diag.py
Standalone script for batch processing with DIAG integration.

**Usage**:
```bash
# Process all receivers with DIAG data
python process_receiver_with_diag.py

# Process specific receiver
python process_receiver_with_diag.py --receiver rx8

# Custom data path
python process_receiver_with_diag.py --path /path/to/data

# Custom output directory
python process_receiver_with_diag.py --output /path/to/reports
```

**Features**:
- Auto-detects receivers with DIAG directories
- Processes multiple receivers in batch
- Generates integrated reports
- No interactive input required

---

## Data Structure Requirements

### Expected Directory Layout
```
data_folder/
├── <receiver_name>/     # e.g., rx8, rx3, rx10
│   ├── ARES/           # Telemetry detections
│   │   ├── AR250805    # Raw daily file
│   │   └── AR250805.csv # Processed CSV
│   ├── DIAG/           # Environmental diagnostics
│   │   ├── DG250805.CSV
│   │   └── DG250806.CSV
│   └── ORI/            # Original data (optional)
└── reports/            # Generated reports
    ├── rx8_complete_report.html
    ├── rx8_diagnostics.html
    ├── rx8_diag_combined.csv
    └── project_config.json
```

### File Naming Conventions
- **ARES files**: AR + YYMMDD (e.g., AR250805)
- **DIAG files**: DG + YYMMDD.CSV (e.g., DG250805.CSV)
- **Date format**: YY-MM-DD in file contents

---

## Output Files

### HTML Reports
1. **complete_report.html**: Integrated view of all data types
2. **analysis_report.html**: ARES telemetry analysis
3. **diagnostics.html**: DIAG environmental monitoring

### CSV Data Files
1. **ares_processed.csv**: Combined and filtered telemetry data
2. **diag_combined.csv**: Merged diagnostic measurements
3. **diag_daily_stats.csv**: Daily environmental statistics
4. **summary_stats.csv**: Overall detection statistics
5. **tag_summary.csv**: Individual tag detection summaries

### Configuration Files
- **project_config.json**: Saves project settings for reanalysis

---

## Key Benefits

1. **Comprehensive Analysis**: Combines telemetry and environmental data
2. **Workflow Efficiency**: Batch processing and reanalysis options
3. **Data Correlation**: Links detection patterns with environmental conditions
4. **Report Management**: Easy access to all generated analyses
5. **Flexibility**: Multiple processing options for different needs
6. **Scalability**: Handles multiple receivers and large datasets

---

## Troubleshooting

### Common Issues
1. **No DIAG data found**: Ensure DIAG folder exists with CSV files
2. **Reports not opening**: Check default browser/app associations
3. **Memory errors**: Process receivers individually for large datasets
4. **Missing columns**: Verify CSV files have required headers

### Data Quality Checks
- Verify date formats match expected patterns
- Check for required columns in CSV files
- Ensure chronological ordering of daily files
- Validate numeric data ranges

---

*Last Updated: August 2025*
*Version: 2.0 - With DIAG Integration*