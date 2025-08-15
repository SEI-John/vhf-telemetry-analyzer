# Unified Telemetry Ingestion System Design

## Overview
Design for a comprehensive telemetry analysis system that processes ARES (receiver data), ORI (original data), and DIAG (diagnostics) folders from receiver exports.

## Current vs. Proposed Architecture

### Current System (Manual 3-Step)
```
1. process_receiver_data.py    # Concatenate files
2. filter_valid_data.py        # Filter invalid rows  
3. telemetry_analyzer.py       # Generate reports
```

### Proposed Unified System
```
unified_telemetry_analyzer.py  # Single script, all processing
```

## Directory Structure Options

### Option 1: Project-Based Structure (Recommended)
```
telemetry_projects/
├── project_2025_08/           # Named by date or project
│   ├── Rx3/                   # Receiver folder
│   │   ├── ARES/              # Receiver data
│   │   │   └── *.csv
│   │   ├── ORI/               # Original data
│   │   │   └── *.csv
│   │   └── DIAG/              # Diagnostics
│   │       ├── voltage.csv
│   │       └── temperature.csv
│   ├── Rx10/                  # Another receiver
│   │   ├── ARES/
│   │   ├── ORI/
│   │   └── DIAG/
│   └── reports/               # Generated reports
│       ├── Rx3_report.html
│       ├── Rx10_report.html
│       └── combined_summary.html
└── project_2025_09/           # Another project
    └── ...
```

### Option 2: Receiver-Centric Structure
```
telemetry_data/
├── Rx3/
│   ├── 2025_08_export/       # Export by date
│   │   ├── ARES/
│   │   ├── ORI/
│   │   └── DIAG/
│   └── 2025_09_export/
│       └── ...
├── Rx10/
│   └── ...
└── reports/
    └── [organized by date]
```

### Option 3: Data-Type Centric
```
telemetry_analysis/
├── raw_data/
│   ├── ARES/
│   │   ├── Rx3/
│   │   └── Rx10/
│   ├── ORI/
│   │   ├── Rx3/
│   │   └── Rx10/
│   └── DIAG/
│       ├── Rx3/
│       └── Rx10/
└── processed/
    └── reports/
```

## Script Design Options

### Option A: Interactive CLI (Recommended)
```python
# unified_telemetry_analyzer.py

def main():
    print("VHF Telemetry Analysis System")
    print("="*50)
    
    # 1. Project Selection
    mode = select_mode()  # New project / Existing project
    
    # 2. Data Discovery
    if mode == "new":
        project_path = setup_new_project()
        receivers = discover_receivers(project_path)
    else:
        project_path = select_existing_project()
        receivers = load_project_config(project_path)
    
    # 3. Processing Options
    options = get_processing_options()
    # - Process ARES data? [Y/n]
    # - Process ORI data? [Y/n]  
    # - Include DIAG analysis? [Y/n]
    # - Generate combined report? [Y/n]
    
    # 4. Execute Pipeline
    for receiver in receivers:
        process_receiver(receiver, options)
    
    # 5. Generate Reports
    generate_reports(project_path, receivers, options)
```

### Option B: Configuration File Based
```yaml
# telemetry_config.yaml
project:
  name: "August 2025 Analysis"
  base_path: "./telemetry_projects/2025_08"
  
receivers:
  - name: "Rx3"
    process_ares: true
    process_ori: false
    process_diag: true
    
  - name: "Rx10"
    process_ares: true
    process_ori: true
    process_diag: true
    
analysis:
  date_range:
    start: "2025-07-21"
    end: "2025-08-13"
  filters:
    protocol_validation: true
    frequency_normalization: true
  reports:
    individual: true
    combined: true
    include_diagnostics: true
```

### Option C: Command Line Arguments
```bash
# Simple analysis
python unified_telemetry_analyzer.py --path ./data/project1

# Advanced options
python unified_telemetry_analyzer.py \
    --path ./data/project1 \
    --receivers Rx3,Rx10 \
    --data-types ARES,DIAG \
    --date-range 2025-07-21:2025-08-13 \
    --output ./reports \
    --combined-report
```

## Data Processing Pipeline

### 1. Discovery Phase
```python
def discover_data_structure(base_path):
    """Auto-detect receivers and data types"""
    structure = {
        'receivers': [],
        'data_types': [],
        'date_range': None
    }
    
    # Find all receiver folders
    for receiver_dir in Path(base_path).iterdir():
        if receiver_dir.is_dir() and receiver_dir.name.startswith('Rx'):
            receiver_info = {
                'name': receiver_dir.name,
                'ares_files': [],
                'ori_files': [],
                'diag_files': []
            }
            
            # Check for ARES folder
            ares_path = receiver_dir / 'ARES'
            if ares_path.exists():
                receiver_info['ares_files'] = list(ares_path.glob('*.csv'))
            
            # Check for ORI folder
            ori_path = receiver_dir / 'ORI'
            if ori_path.exists():
                receiver_info['ori_files'] = list(ori_path.glob('*.csv'))
            
            # Check for DIAG folder
            diag_path = receiver_dir / 'DIAG'
            if diag_path.exists():
                receiver_info['diag_files'] = list(diag_path.glob('*.csv'))
            
            structure['receivers'].append(receiver_info)
    
    return structure
```

### 2. DIAG Data Integration
```python
class DiagnosticsAnalyzer:
    """Analyze voltage and temperature data from DIAG folder"""
    
    def __init__(self, diag_path):
        self.voltage_data = None
        self.temperature_data = None
        self.load_diagnostics(diag_path)
    
    def load_diagnostics(self, diag_path):
        # Load voltage data
        voltage_file = diag_path / 'voltage.csv'
        if voltage_file.exists():
            self.voltage_data = pd.read_csv(voltage_file)
        
        # Load temperature data  
        temp_file = diag_path / 'temperature.csv'
        if temp_file.exists():
            self.temperature_data = pd.read_csv(temp_file)
    
    def create_diagnostic_plots(self):
        """Generate voltage and temperature visualizations"""
        plots = []
        
        if self.voltage_data is not None:
            plots.append(self.create_voltage_plot())
        
        if self.temperature_data is not None:
            plots.append(self.create_temperature_plot())
        
        return plots
```

## Interactive Flow Design

### Startup Menu
```
========================================
    VHF Telemetry Analysis System
========================================

1. Analyze new data export
2. Re-analyze existing project
3. View previous reports
4. Configure settings
5. Exit

Select option [1-5]: _
```

### New Project Setup
```
Enter project name (or press Enter for auto): _
Enter path to data folder: _

Scanning for receivers...
Found 2 receivers:
  ✓ Rx3 (ARES: 24 files, ORI: 24 files, DIAG: 2 files)
  ✓ Rx10 (ARES: 18 files, ORI: 18 files, DIAG: 2 files)

Process all receivers? [Y/n]: _

Select data types to process:
  [x] ARES - Receiver telemetry data
  [x] ORI - Original data files
  [x] DIAG - Voltage & temperature diagnostics
  
Configure advanced options? [y/N]: _
```

### Processing Status
```
Processing Rx3...
  ✓ Concatenating ARES files... (24 files, 93,589 rows)
  ✓ Filtering invalid data... (19,363 rows retained)
  ✓ Analyzing telemetry data...
  ✓ Processing diagnostics...
  ✓ Generating visualizations...
  
Processing Rx10...
  ✓ Concatenating ARES files... (18 files, 4,099 rows)
  ✓ Filtering invalid data... (3,332 rows retained)
  ✓ Analyzing telemetry data...
  ✓ Processing diagnostics...
  ✓ Generating visualizations...

Generating combined report...
  ✓ Comparing receiver performance
  ✓ Creating summary dashboard
  ✓ Exporting data files

Analysis complete!
Reports saved to: ./telemetry_projects/2025_08/reports/
  - Rx3_analysis.html
  - Rx10_analysis.html
  - combined_dashboard.html
  - diagnostics_summary.html

Open reports now? [Y/n]: _
```

## Recommended Implementation

### Phase 1: Core Unification
1. Merge existing 3 scripts into single pipeline
2. Add project-based directory structure
3. Implement basic interactive CLI

### Phase 2: DIAG Integration
1. Add voltage/temperature data parsing
2. Create diagnostic visualizations
3. Integrate into main report

### Phase 3: ORI Data Handling
1. Determine ORI data format and purpose
2. Implement ORI-specific processing
3. Add ORI analysis to reports

### Phase 4: Enhanced Features
1. Configuration file support
2. Batch processing mode
3. Automated scheduling capability
4. Export to multiple formats (PDF, Excel)

## Key Design Decisions

### 1. Directory Structure
**Recommendation**: Project-based (Option 1)
- **Pros**: Organized by analysis session, easy to archive
- **Cons**: May duplicate data if same receivers analyzed multiple times

### 2. User Interface
**Recommendation**: Interactive CLI (Option A)
- **Pros**: User-friendly, guided process, error prevention
- **Cons**: Not suitable for automation without additional modes

### 3. Data Processing
**Recommendation**: Modular pipeline with toggles
- Each data type (ARES/ORI/DIAG) has independent processor
- User can enable/disable each component
- Results combined in final report

### 4. Report Generation
**Recommendation**: Hierarchical reporting
- Individual receiver reports
- Combined comparison report
- Diagnostic summary report
- Executive dashboard

## Configuration Storage

### Project Metadata (JSON)
```json
{
  "project_id": "2025_08_15_analysis",
  "created": "2025-08-15T14:00:00",
  "receivers": ["Rx3", "Rx10"],
  "data_types": ["ARES", "DIAG"],
  "processing_options": {
    "filter_invalid": true,
    "normalize_frequency": true,
    "tolerance_khz": 3
  },
  "files_processed": {
    "Rx3": {
      "ARES": 24,
      "DIAG": 2
    },
    "Rx10": {
      "ARES": 18,
      "DIAG": 2
    }
  },
  "statistics": {
    "total_detections": 22695,
    "unique_tags": 943,
    "date_range": "2025-07-21 to 2025-08-13"
  }
}
```

## Error Handling

### Common Scenarios
1. **Missing DIAG folder**: Continue with telemetry only
2. **Empty ORI folder**: Skip ORI processing
3. **Inconsistent file formats**: Log warnings, process valid files
4. **No receivers found**: Clear error message with expected structure
5. **Duplicate project names**: Append timestamp or increment

## Next Steps

1. **Immediate**: Decide on directory structure and UI approach
2. **Short-term**: Build unified script with existing functionality
3. **Medium-term**: Add DIAG integration
4. **Long-term**: Full ORI support and advanced features

---

*This design prioritizes ease of use while maintaining flexibility for advanced users and future automation needs.*