# Quick Start Guide - VHF Telemetry Analysis

## 🚀 3-Step Process

### Prerequisites
```bash
pip install pandas numpy plotly
```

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

### CSV Exports:
- Summary statistics
- Complete tag inventory
- Detection metrics

## 📁 Expected Folder Structure
```
dean miller/
├── Rx3/
│   └── AR250721.csv (etc.)
├── Rx10/
│   └── AR250727.csv (etc.)
└── reports/ (created automatically)
```

## ⏱️ Processing Time
- Small dataset (<5,000 rows): ~2 seconds
- Medium dataset (20,000 rows): ~5 seconds
- Large dataset (100,000+ rows): ~20 seconds

## 🔍 View Results
Open the HTML files in any web browser:
- `reports/Rx3_analysis_report.html`
- `reports/Rx10_analysis_report.html`

All charts are interactive - hover for details, zoom, pan, and export!

## ❓ Common Questions

**Q: What does "filtered" mean?**
A: Removes rows where Protocol = null, 'N/a', or blank

**Q: How are tags identified?**
A: By frequency (±3 kHz tolerance) + code combination

**Q: What's the date format in filenames?**
A: ARYYMMDD (e.g., AR250721 = July 21, 2025)

**Q: Can I process other receivers?**
A: Yes! Create folders named Rx1, Rx2, etc. with same file format

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| No data in charts | Run all 3 steps in order |
| Date errors | Check filename format (ARYYMMDD) |
| Missing charts | Ensure all dependencies installed |
| Memory error | Process receivers separately |

## 📈 Sample Statistics

**Typical Rx3 Output:**
- 19,000+ detections
- 300+ unique tags
- Peak activity: 9 PM
- 100% uptime

**Typical Rx10 Output:**
- 3,000+ detections  
- 500+ unique tags
- Peak activity: 8 PM
- 100% uptime

---
*Full documentation: See README.md*