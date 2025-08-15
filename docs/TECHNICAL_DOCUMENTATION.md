# Technical Documentation - VHF Telemetry Analysis System

## Architecture Overview

### Data Flow Pipeline
```
Raw CSV Files → Concatenation → Filtering → Analysis → Visualization → Reports
     ↓              ↓              ↓           ↓            ↓           ↓
 AR250721.csv   combined.csv  filtered.csv  DataFrame   Plotly     HTML/CSV
```

## Core Components

### 1. process_receiver_data.py
**Purpose**: Concatenate daily CSV files chronologically

**Key Functions**:
- `parse_filename_date(filename)`: Extracts date from ARYYMMDD format
- `process_receiver(receiver_folder, base_dir)`: Processes one receiver
- `main()`: Orchestrates processing for all receivers

**Algorithm**:
```python
# Date parsing from filename
def parse_filename_date(filename):
    base_name = filename.replace('.csv', '').replace('AR', '')
    year = '20' + base_name[0:2]
    month = base_name[2:4]
    day = base_name[4:6]
    return datetime.strptime(f"{year}-{month}-{day}", "%Y-%m-%d")
```

### 2. filter_valid_data.py
**Purpose**: Remove invalid data rows

**Filtering Criteria**:
```python
valid_data = df[
    df['Protocol'].notna() & 
    (df['Protocol'] != 'N/a') & 
    (df['Protocol'].astype(str).str.strip() != '')
]
```

**Statistics Tracked**:
- Original row count
- Filtered row count
- Retention percentage

### 3. telemetry_analyzer.py
**Purpose**: Main analysis engine and report generator

**Class Structure**:
```python
class TelemetryAnalyzer:
    def __init__(self, data_file, receiver_name)
    def load_data()
    def normalize_frequency(freq, tolerance=0.003)
    def identify_tags()
    def calculate_daily_stats()
    def calculate_hourly_stats()
    def create_[visualization]_plot()  # 5 different methods
    def generate_summary_statistics()
    def generate_html_report()
```

## Data Processing Details

### Frequency Normalization
```python
def normalize_frequency(self, freq, tolerance=0.003):
    """
    Normalize to nearest 5 kHz multiple within tolerance
    Example: 150.217 MHz → 150.215 MHz (if within ±3 kHz)
    """
    base_freq = round(freq / 0.005) * 0.005
    if abs(freq - base_freq) <= tolerance:
        return base_freq
    return freq
```

### Tag Identification
```python
# Create unique tag ID from frequency and code
tag_id = f"{freq_normalized}_{code}"
# Example: "150.215_45"
```

### Signal-to-Noise Ratio
```python
SNR = Power - Noise_Level
# Example: -106 dBm - (-132 dBm) = 26 dB
```

## Visualization Specifications

### 1. Calendar Heatmap
- **Type**: `go.Heatmap`
- **X-axis**: Week number
- **Y-axis**: Day of week (0=Monday)
- **Z-axis**: Detection count
- **Color scale**: Greens

### 2. Daily Detection Plot
- **Type**: Subplot with 2 rows
- **Row 1**: `go.Scatter` - Daily detection line chart
- **Row 2**: `go.Bar` - Unique tags per day

### 3. Hourly Pattern
- **Type**: `go.Bar`
- **X-axis**: Hour (0-23)
- **Y-axis**: Total detections
- **Color**: Viridis scale by count

### 4. Signal Quality (4 subplots)
- **Power Histogram**: Adaptive binning (0.1 or 1.0 dBm)
- **SNR Histogram**: Adaptive binning (0.5 or 1.0 dB)
- **Power Time Series**: Mean with min/max envelope
- **Antenna Pie**: Detection distribution

### 5. Tag Summary
- **Type**: `go.Bar`
- **Shows**: Top 20 tags by detection count
- **Color**: Blues scale
- **Hover**: Full tag details

## Critical Bug Fixes Applied

### Issue 1: Blank/Grey Charts
**Problem**: NumPy arrays not serializing to JavaScript
**Solution**: Convert all arrays to lists
```python
# Before
x=dataframe['column'].values

# After
x=dataframe['column'].values.tolist()
```

### Issue 2: HTML Generation Corruption
**Problem**: Manual HTML assembly with MapBox WebGL interference
**Solution**: Use Plotly's `to_html()` method
```python
# Instead of manual assembly
plot_html = fig.to_html(full_html=False, include_plotlyjs=False)
```

### Issue 3: Histogram Binning
**Problem**: Auto-binning failing for narrow data ranges
**Solution**: Adaptive bin sizing
```python
if power_range < 10:
    bin_size = 0.1  # Fine bins for narrow range
else:
    bin_size = 1.0   # Standard bins
```

## Performance Optimization

### Memory Management
- Process receivers separately
- Use `dropna()` before histogram generation
- Convert to appropriate dtypes early

### Speed Optimizations
- Vectorized operations with pandas
- Single-pass statistics calculation
- Efficient groupby aggregations

### File Size Management
- HTML reports: 2-5 MB typical
- CSV exports: < 1 MB
- Use compression if needed

## Data Validation

### Input Validation
```python
# Check required columns
required_columns = ['Date', 'Time', 'Protocol', 'Freq', 'Code', 'Power']
missing = [col for col in required_columns if col not in df.columns]
```

### Date Validation
```python
# Parse with error handling
pd.to_datetime(date_string, format='%y-%m-%d', errors='coerce')
```

### Numeric Validation
```python
# Convert with coercion
pd.to_numeric(df['Power'], errors='coerce')
```

## Error Handling

### Common Exceptions
1. **FileNotFoundError**: Check path exists
2. **ValueError**: Date parsing issues
3. **KeyError**: Missing required columns
4. **MemoryError**: Dataset too large

### Error Recovery
```python
try:
    df = pd.read_csv(file_path)
except Exception as e:
    print(f"Error reading {file_path}: {e}")
    return None
```

## Testing Procedures

### Unit Tests (Informal)
1. **verify_antenna_data.py**: Validates antenna distribution
2. **test_plotly_debug.py**: Tests visualization rendering
3. **telemetry_analyzer_test_data.py**: Synthetic data testing

### Test Data Patterns
- **Daily**: Sine wave + noise
- **Hourly**: Bimodal distribution
- **Power**: Normal distribution (-115 ± 3 dBm)
- **SNR**: Gamma distribution
- **Tags**: Exponential decay

## Configuration Parameters

### Adjustable Settings
```python
# Frequency normalization
FREQUENCY_TOLERANCE = 0.003  # ±3 kHz

# Histogram binning
NARROW_RANGE_THRESHOLD = 10  # dBm or dB
FINE_BIN_SIZE = 0.1
STANDARD_BIN_SIZE = 1.0

# Tag display
TOP_TAGS_COUNT = 20

# Date format
INPUT_DATE_FORMAT = '%y-%m-%d'
OUTPUT_DATE_FORMAT = '%Y-%m-%d'
```

## Database Schema (Implicit)

### Main Data Table
| Column | Type | Description |
|--------|------|-------------|
| Date | String | YY-MM-DD format |
| Time | String | HH:MM:SS.fff |
| Protocol | String | Validity indicator |
| Freq | Float | MHz |
| Code | Integer | Transmitter code |
| Power | Float | dBm |
| Noise Level | Float | dBm |
| Antenna | Integer | 1-4 |

### Derived Fields
| Field | Calculation |
|-------|-------------|
| datetime | Date + Time parsed |
| date | datetime.date() |
| hour | datetime.hour |
| SNR | Power - Noise Level |
| tag_id | freq_normalized + '_' + code |

## Future Development Considerations

### Scalability
- Implement chunked processing for large files
- Add database backend (PostgreSQL/SQLite)
- Parallel processing for multiple receivers

### Features
- Real-time streaming data support
- Web dashboard with Flask/Django
- Machine learning for pattern detection
- GPS integration for movement tracking

### Code Quality
- Add comprehensive unit tests
- Implement logging framework
- Create configuration file support
- Add CI/CD pipeline

## Dependencies

### Required Packages
```
pandas>=1.3.0
numpy>=1.21.0
plotly>=5.0.0
```

### Python Version
- Minimum: 3.8
- Recommended: 3.10+
- Tested: 3.12

## Performance Benchmarks

| Dataset Size | Processing Time | Memory Usage |
|--------------|----------------|--------------|
| 1,000 rows | < 1 second | ~50 MB |
| 10,000 rows | ~3 seconds | ~100 MB |
| 50,000 rows | ~10 seconds | ~300 MB |
| 100,000 rows | ~20 seconds | ~500 MB |

## Debugging Tips

### Enable Debug Output
```python
# Add to scripts
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Trace Data Flow
```python
print(f"Shape before: {df.shape}")
# ... processing ...
print(f"Shape after: {df.shape}")
```

### Verify Intermediate Results
```python
# Check data at each stage
df.to_csv('debug_intermediate.csv')
```

---
*Last Updated: August 15, 2025*