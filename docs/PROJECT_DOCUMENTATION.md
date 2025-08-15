# VHF Telemetry Data Analysis Project
## Project Documentation & Development Roadmap

---

## Project Overview

### Purpose
Analyze VHF telemetry data from fish tracking receivers to:
1. **Immediate Goal**: Verify receiver functionality and data collection quality
2. **Long-term Goal**: Track fish movement patterns and behavior through comprehensive analysis

### Data Context
- **Data Source**: VHF transmitters attached to fish
- **Receivers**: Rx3 and Rx10 monitoring stations
- **Time Period**: July 21 - August 13, 2025 (23 days)
- **Data Volume**: 
  - Rx3: 19,363 valid detections
  - Rx10: 3,332 valid detections

### Key Data Fields
- **Date & Time**: Timestamp of detection
- **Frequency**: Transmitter frequency (MHz)
- **Code**: Transmitter ID number
- **Power**: Signal strength (dBm)
- **Noise Level**: Background noise (dBm)
- **Antenna**: Which antenna received the signal
- **Protocol**: Communication protocol (LOTEK3)

---

## Technical Specifications

### Tag Identification Rules
- **Unique Tag**: Combination of frequency + code number
- **Frequency Normalization**: Tags within ±3 kHz of 5 kHz multiples are considered the same
  - Example: 149.719, 149.720, 149.722 = same frequency group

### Development Environment
- **Language**: Python 3.x
- **Platform**: Windows (MSYS_NT)
- **Working Directory**: C:\Users\jgran\Downloads\dean miller

---

## Development Phases

### Phase 1: Data Processing Pipeline ✅ COMPLETED
- [x] Concatenate daily CSV files in chronological order
- [x] Keep receiver data separate (Rx3 and Rx10)
- [x] Filter invalid data (Protocol = null, blank, or 'N/a')
- [x] Create reusable processing scripts

**Completed Scripts:**
1. `process_receiver_data.py` - Concatenates and analyzes raw data
2. `filter_valid_data.py` - Removes non-data rows
3. `telemetry_analyzer.py` - Generates comprehensive performance reports with visualizations

**Output Files:**
- `Rx3_combined.csv` - All Rx3 data
- `Rx10_combined.csv` - All Rx10 data
- `Rx3_combined_filtered.csv` - Valid Rx3 data only
- `Rx10_combined_filtered.csv` - Valid Rx10 data only

### Phase 2: Basic Receiver Performance Analysis ✅ COMPLETED
**Goal**: Prove receivers are operational and collecting quality data

**Completed Visualizations:**
- [x] Daily detection summary (line plot with detection count and unique tags)
- [x] Hourly activity pattern (bar chart showing 24-hour patterns)
- [x] Signal quality metrics (power distribution, SNR, power over time, antenna usage)
- [x] Tag detection summary (top 20 tags bar chart)
- [x] Receiver uptime calendar (heatmap showing daily operations)

**Completed Tables:**
- [x] Daily statistics summary
- [x] Top 10 detected tags with full metrics
- [x] Data quality metrics (SNR, power levels)
- [x] Summary statistics dashboard

**Output Files Generated:**
- HTML Interactive Reports for both receivers
- Summary statistics CSV files
- Tag summary CSV files with all detected tags

### Phase 3: Advanced Fish Movement Analysis 📋 PLANNED
**Goal**: Understand fish behavior and movement patterns

**Planned Features:**
- [ ] Individual fish tracking (abacus plots)
- [ ] Residence time analysis
- [ ] Movement between receivers
- [ ] Diel activity patterns
- [ ] Detection efficiency calculations
- [ ] Population-level metrics

### Phase 4: Interactive Dashboard 💭 FUTURE
- [ ] Web-based dashboard using Dash
- [ ] Real-time data updates
- [ ] Custom filtering and date selection
- [ ] Export capabilities

---

## Technology Stack

### Core Dependencies
| Package | Version | Purpose | Status |
|---------|---------|---------|--------|
| pandas | Latest | Data manipulation | ✅ Installed |
| numpy | Latest | Numerical operations | ✅ Installed |
| plotly | 6.3.0 | Interactive visualizations | ✅ Installed |
| kaleido | TBD | Static image export (optional) | ⏳ Optional |

### Future Dependencies
| Package | Purpose | Phase |
|---------|---------|-------|
| dash | Web dashboard | Phase 4 |
| scipy | Statistical analysis | Phase 3 |
| scikit-learn | Pattern detection | Phase 3 |

---

## Design Principles

### Data Processing
1. **Non-destructive**: Never modify original data files
2. **Traceable**: Maintain source file information in processed data
3. **Reproducible**: All processing steps documented and scripted
4. **Scalable**: Handle increasing data volumes efficiently

### Visualization
1. **Clarity First**: Prioritize clear communication over complexity
2. **Interactive When Useful**: Use interactivity to explore data, not decorate
3. **Consistent Style**: Maintain uniform colors, fonts, and layouts
4. **Accessible**: Consider colorblind-friendly palettes

### Code Structure
1. **Modular Design**: Separate functions for each analysis type
2. **Configuration**: Centralize settings and parameters
3. **Error Handling**: Graceful degradation with informative messages
4. **Documentation**: Clear docstrings and inline comments

---

## Project Structure

```
dean miller/
├── Raw Data/
│   ├── Rx3/
│   │   └── AR*.csv files
│   └── Rx10/
│       └── AR*.csv files
├── Processed Data/
│   ├── Rx3_combined.csv
│   ├── Rx3_combined_filtered.csv
│   ├── Rx10_combined.csv
│   └── Rx10_combined_filtered.csv
├── Scripts/
│   ├── process_receiver_data.py ✅
│   ├── filter_valid_data.py ✅
│   └── telemetry_analyzer.py 🔄
├── Output/
│   └── reports/ (HTML reports, graphs)
└── Documentation/
    └── PROJECT_DOCUMENTATION.md (this file)
```

---

## Current Tasks

### Completed (Phase 2) ✅
1. ✅ Installed plotly package (v6.3.0)
2. ✅ Created telemetry_analyzer.py script
3. ✅ Implemented frequency normalization function (±3 kHz tolerance)
4. ✅ Generated comprehensive performance visualizations
5. ✅ Created HTML report with interactive plots
6. ✅ Successfully tested with both Rx3 and Rx10 receivers

### Next Steps (Phase 3)
1. Implement tag identification algorithm
2. Create individual fish summaries
3. Develop movement analysis functions
4. Build abacus plot visualization

---

## Key Metrics & Definitions

### Receiver Performance
- **Detection Rate**: Detections per hour/day
- **Operational Uptime**: Percentage of time with detections
- **Signal Quality**: Power minus noise level (SNR)
- **Detection Efficiency**: Actual vs. expected detections

### Fish Movement
- **Residence Time**: Duration between first and last detection
- **Transit Time**: Time between detection at different receivers
- **Activity Index**: Detections per unit time
- **Diel Pattern**: Day vs. night activity ratio

---

## Notes & Observations

### Data Characteristics
- Rx3 has significantly more detections than Rx10 (6:1 ratio)
- Peak activity occurs in evening hours (19:00-21:00)
- Rx3 data retention rate after filtering: 20.7%
- Rx10 data retention rate after filtering: 81.3%
- All valid data uses LOTEK3 protocol

### Potential Issues
- Large number of null Protocol values in Rx3 data
- Different detection patterns between receivers suggest different positions/environments
- Need to verify frequency drift assumptions

---

## Version History

| Date | Version | Changes |
|------|---------|---------|
| 2024-12-XX | 0.1.0 | Initial data processing pipeline completed |
| 2024-12-XX | 0.2.0 | Data filtering functionality added |
| TBD | 0.3.0 | Basic receiver performance analysis |
| TBD | 0.4.0 | Advanced fish movement analysis |
| TBD | 1.0.0 | Full dashboard implementation |

---

## Contact & Resources

### Project Files
- Working Directory: C:\Users\jgran\Downloads\dean miller
- Data Period: July 21 - August 13, 2025

### References
- LOTEK3 Protocol Documentation: [TBD]
- VHF Telemetry Best Practices: [TBD]
- Fish Movement Analysis Methods: [TBD]

---

*Last Updated: December 2024*
*Document Version: 1.0*