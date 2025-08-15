# Quick Start Guide - VHF Telemetry Analysis

## 🚀 NEW: Unified Interactive Analyzer (Recommended)

### Prerequisites
```bash
pip install pandas numpy plotly
```

### One Command Does Everything!
```bash
python unified_telemetry_analyzer.py
```

The interactive menu will guide you through:
1. **Project Setup** - Create or select a data folder
2. **Auto-Discovery** - Finds all receivers (any folder with ARES/ORI/DIAG)
3. **Data Processing** - Handles telemetry, diagnostics, and original data
4. **Report Generation** - Creates comprehensive HTML reports with all visualizations

### New Features:
- ✅ **Interactive CLI** - No more manual 3-step process
- ✅ **Flexible Naming** - Receivers can have ANY folder name
- ✅ **DIAG Support** - Voltage and temperature monitoring graphs
- ✅ **Path Intelligence** - Handles relative and absolute paths
- ✅ **Auto-Discovery** - Finds all valid receiver folders automatically

### Expected Structure:
```
your_project/
├── Station_A/           # Any name works!
│   ├── ARES/           # Telemetry data
│   ├── ORI/            # Original data (optional)
│   └── DIAG/           # Diagnostics (optional)
│       ├── voltage.csv
│       └── temperature.csv
└── North_Tower/        # Another receiver
    └── [same structure]
```

---

## 📝 Alternative: Manual 3-Step Process (Original Method)

### Step 1: Combine Daily Files
```bash
python process_receiver_data.py
```
✅ Creates: `Rx3_combined.csv`, `Rx10_combined.csv`

### Step 2: Clean Data
```bash
python filter_valid_data.py
```
✅ Creates: `Rx3_combined_filtered.csv`, `Rx10_combined_filtered.csv`

### Step 3: Generate Reports
```bash
python telemetry_analyzer.py
```
✅ Creates: Interactive HTML reports in `reports/` folder

## 📊 What You Get

### HTML Report Contains:
1. **Calendar Heatmap** - Daily detection overview
2. **Daily Trends** - Detection counts over time
3. **Hourly Pattern** - 24-hour activity cycle
4. **Signal Quality** - Power & SNR distributions
5. **Top Tags** - Most detected transmitters
6. **NEW: Diagnostics** - Voltage and temperature monitoring (unified analyzer only)

### CSV Exports:
- Summary statistics
- Complete tag inventory
- Detection metrics
- Project configuration (JSON)

## ⏱️ Processing Time
- Small dataset (<5,000 rows): ~2 seconds
- Medium dataset (20,000 rows): ~5 seconds
- Large dataset (100,000+ rows): ~20 seconds

## 🔍 View Results
Open the HTML files in any web browser:
- `reports/<receiver_name>_analysis_report.html` - Telemetry analysis
- `reports/<receiver_name>_diagnostics.html` - Voltage/temperature graphs
- `reports/project_config.json` - Processing configuration

All charts are interactive - hover for details, zoom, pan, and export!

## ❓ Common Questions

**Q: What does "filtered" mean?**
A: Removes rows where Protocol = null, 'N/a', or blank

**Q: How are tags identified?**
A: By frequency (±3 kHz tolerance) + code combination

**Q: What's the date format in filenames?**
A: ARYYMMDD (e.g., AR250721 = July 21, 2025)

**Q: Can I use custom receiver names?**
A: Yes! Any folder name works as long as it contains ARES/, ORI/, or DIAG/ subfolders

**Q: What are ARES, ORI, and DIAG?**
A: ARES = telemetry data, ORI = original/raw data, DIAG = system diagnostics (voltage, temperature)

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| Program hangs after folder creation | Check if menu is displayed, press 1-5 to continue |
| No receivers found | Ensure folders contain ARES/, ORI/, or DIAG/ subfolders |
| Date errors | Check filename format (ARYYMMDD) |
| Missing charts | Ensure all dependencies installed |
| Memory error | Process receivers separately |

## 📈 Sample Statistics

**Typical Output:**
- 3,000-20,000+ detections per receiver
- 300-600 unique tags identified
- Peak activity: Evening hours (8-9 PM)
- Voltage: 11.8-12.4V typical range
- Temperature: 21-28°C typical range
- 100% uptime common

---
*Full documentation: See README.md and docs/UNIFIED_INGESTION_DESIGN.md*