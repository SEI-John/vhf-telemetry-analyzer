"""
VHF Telemetry Data Analyzer
Analyzes and visualizes receiver performance and fish detection data
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

class TelemetryAnalyzer:
    """Main class for analyzing VHF telemetry data"""
    
    def __init__(self, data_file, receiver_name="Unknown"):
        """
        Initialize analyzer with data file
        
        Parameters:
        data_file: Path to filtered CSV file
        receiver_name: Name of receiver (e.g., "Rx3", "Rx10")
        """
        self.data_file = Path(data_file)
        self.receiver_name = receiver_name
        self.df = None
        self.tags = None
        self.daily_stats = None
        self.hourly_stats = None
        
    def load_data(self):
        """Load and prepare the data"""
        print(f"Loading data from {self.data_file.name}...")
        self.df = pd.read_csv(self.data_file)
        
        # Clean column names
        self.df.columns = self.df.columns.str.strip()
        
        # Parse datetime
        self.df['datetime'] = pd.to_datetime(
            self.df['Date'] + ' ' + self.df['Time'],
            format='%y-%m-%d %H:%M:%S.%f',
            errors='coerce'
        )
        
        # Extract time components
        self.df['date'] = self.df['datetime'].dt.date
        self.df['hour'] = self.df['datetime'].dt.hour
        
        # Convert numeric columns
        numeric_cols = ['Freq', 'Code', 'Power', 'Noise Level', 'Antenna']
        for col in numeric_cols:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
        
        # Calculate signal-to-noise ratio
        if 'Power' in self.df.columns and 'Noise Level' in self.df.columns:
            self.df['SNR'] = self.df['Power'] - self.df['Noise Level']
        
        print(f"Loaded {len(self.df):,} detections")
        
    def normalize_frequency(self, freq, tolerance=0.003):
        """
        Normalize frequency to nearest 5 kHz multiple within tolerance
        
        Parameters:
        freq: Frequency in MHz
        tolerance: ±kHz tolerance (default 0.003 = ±3 kHz)
        
        Returns:
        Normalized frequency
        """
        if pd.isna(freq):
            return None
        
        # Round to nearest 0.005 MHz (5 kHz)
        base_freq = round(freq / 0.005) * 0.005
        
        # Check if within tolerance
        if abs(freq - base_freq) <= tolerance:
            return base_freq
        return freq
    
    def identify_tags(self):
        """Identify unique tags based on normalized frequency and code"""
        print("Identifying unique tags...")
        
        # Normalize frequencies
        self.df['freq_normalized'] = self.df['Freq'].apply(self.normalize_frequency)
        
        # Create tag ID
        self.df['tag_id'] = (
            self.df['freq_normalized'].round(3).astype(str) + '_' + 
            self.df['Code'].astype(int).astype(str)
        )
        
        # Get tag statistics
        self.tags = self.df.groupby('tag_id').agg({
            'datetime': ['min', 'max', 'count'],
            'Power': ['mean', 'std'],
            'SNR': 'mean',
            'Antenna': lambda x: x.mode()[0] if not x.empty else None
        }).round(2)
        
        self.tags.columns = ['first_detection', 'last_detection', 'count', 
                             'mean_power', 'std_power', 'mean_snr', 'primary_antenna']
        
        # Calculate residence time
        self.tags['residence_hours'] = (
            (self.tags['last_detection'] - self.tags['first_detection']).dt.total_seconds() / 3600
        ).round(1)
        
        self.tags = self.tags.sort_values('count', ascending=False)
        
        print(f"Identified {len(self.tags)} unique tags")
        
    def calculate_daily_stats(self):
        """Calculate daily detection statistics"""
        self.daily_stats = self.df.groupby('date').agg({
            'datetime': 'count',
            'tag_id': 'nunique',
            'Power': 'mean',
            'SNR': 'mean',
            'hour': lambda x: len(x.unique())
        }).round(2)
        
        self.daily_stats.columns = ['detections', 'unique_tags', 'mean_power', 'mean_snr', 'active_hours']
        self.daily_stats = self.daily_stats.reset_index()
        
    def calculate_hourly_stats(self):
        """Calculate hourly detection patterns"""
        self.hourly_stats = self.df.groupby('hour').agg({
            'datetime': 'count',
            'tag_id': 'nunique',
            'Power': 'mean'
        }).round(2)
        
        self.hourly_stats.columns = ['detections', 'unique_tags', 'mean_power']
        self.hourly_stats = self.hourly_stats.reset_index()
        
    def create_daily_detection_plot(self):
        """Create daily detection summary plot"""
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Daily Detections', 'Unique Tags per Day'),
            vertical_spacing=0.15
        )
        
        # Convert dates to strings for proper display
        date_strings = pd.to_datetime(self.daily_stats['date']).dt.strftime('%Y-%m-%d')
        
        # Detection count - convert to lists for proper JSON serialization
        fig.add_trace(
            go.Scatter(
                x=date_strings.tolist(),
                y=self.daily_stats['detections'].values.tolist(),
                mode='lines+markers',
                name='Detections',
                line=dict(color='blue', width=2),
                marker=dict(size=8),
                text=[f"{d}<br>{c:,} detections" for d, c in zip(date_strings, self.daily_stats['detections'])],
                hovertemplate='%{text}<extra></extra>'
            ),
            row=1, col=1
        )
        
        # Unique tags - convert to lists for proper JSON serialization
        fig.add_trace(
            go.Bar(
                x=date_strings.tolist(),
                y=self.daily_stats['unique_tags'].values.tolist(),
                name='Unique Tags',
                marker_color='green',
                text=self.daily_stats['unique_tags'].values.tolist(),
                textposition='outside',
                hovertemplate='%{x}<br>%{y} unique tags<extra></extra>'
            ),
            row=2, col=1
        )
        
        fig.update_xaxes(title_text="Date", row=2, col=1)
        fig.update_yaxes(title_text="Count", row=1, col=1)
        fig.update_yaxes(title_text="Tags", row=2, col=1)
        
        fig.update_layout(
            title=f"{self.receiver_name} - Daily Detection Summary",
            height=600,
            showlegend=False,
            hovermode='x unified'
        )
        
        return fig
    
    def create_hourly_pattern_plot(self):
        """Create hourly activity pattern plot"""
        fig = go.Figure()
        
        # Ensure we have all 24 hours represented
        all_hours = pd.DataFrame({'hour': range(24)})
        hourly_complete = all_hours.merge(self.hourly_stats, on='hour', how='left').fillna(0)
        
        fig.add_trace(
            go.Bar(
                x=hourly_complete['hour'].values.tolist(),
                y=hourly_complete['detections'].values.tolist(),
                marker_color=hourly_complete['detections'].values.tolist(),
                marker_colorscale='Viridis',
                text=[f"{int(d):,}" for d in hourly_complete['detections']],
                textposition='outside',
                hovertemplate='Hour %{x}:00<br>%{y:,} detections<extra></extra>'
            )
        )
        
        fig.update_layout(
            title=f"{self.receiver_name} - 24-Hour Activity Pattern",
            xaxis_title="Hour of Day",
            yaxis_title="Total Detections",
            xaxis=dict(
                tickmode='linear',
                tick0=0,
                dtick=1,
                range=[-0.5, 23.5]
            ),
            height=400,
            showlegend=False
        )
        
        return fig
    
    def create_signal_quality_plots(self):
        """Create signal quality visualization"""
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=(
                'Power Distribution', 
                'Signal-to-Noise Ratio',
                'Power Over Time',
                'Antenna Usage'
            ),
            specs=[[{'type': 'histogram'}, {'type': 'histogram'}],
                   [{'type': 'scatter'}, {'type': 'pie'}]]
        )
        
        # Power histogram - with proper binning for narrow range
        power_data = self.df['Power'].dropna()
        if len(power_data) > 0:
            # Calculate appropriate bin size for narrow data range
            power_range = power_data.max() - power_data.min()
            if power_range < 10:  # If range is narrow, use smaller bins
                bin_size = 0.1
            else:
                bin_size = 1.0
            
            fig.add_trace(
                go.Histogram(
                    x=power_data.tolist(),  # Convert to list for proper JSON serialization
                    xbins=dict(
                        start=power_data.min() - 0.5,
                        end=power_data.max() + 0.5,
                        size=bin_size
                    ),
                    marker_color='blue',
                    name='Power'
                ),
                row=1, col=1
            )
        
        # SNR histogram - with proper binning
        if 'SNR' in self.df.columns:
            snr_data = self.df['SNR'].dropna()
            if len(snr_data) > 0:
                snr_range = snr_data.max() - snr_data.min()
                if snr_range < 10:
                    bin_size = 0.5
                else:
                    bin_size = 1.0
                    
                fig.add_trace(
                    go.Histogram(
                        x=snr_data.tolist(),  # Convert to list for proper JSON serialization
                        xbins=dict(
                            start=snr_data.min() - 1,
                            end=snr_data.max() + 1,
                            size=bin_size
                        ),
                        marker_color='green',
                        name='SNR'
                    ),
                    row=1, col=2
                )
        
        # Power time series (daily average with min/max range)
        if 'mean_power' in self.daily_stats.columns:
            # Calculate daily min and max for better visualization
            daily_power_stats = self.df.groupby('date')['Power'].agg(['mean', 'min', 'max', 'std']).reset_index()
            
            # Convert date to string format for proper plotly rendering
            daily_power_stats['date_str'] = pd.to_datetime(daily_power_stats['date']).dt.strftime('%Y-%m-%d')
            
            # Add mean line - use date_str for x-axis - convert to lists
            fig.add_trace(
                go.Scatter(
                    x=daily_power_stats['date_str'].tolist(),
                    y=daily_power_stats['mean'].tolist(),
                    mode='lines+markers',
                    name='Mean Power',
                    line=dict(color='red', width=2),
                    marker=dict(size=6),
                    text=[f"{d}<br>Power: {p:.1f} dBm" for d, p in zip(daily_power_stats['date_str'], daily_power_stats['mean'])],
                    hovertemplate='%{text}<extra></extra>'
                ),
                row=2, col=1
            )
            
            # Add min/max range as a filled area - convert to lists
            fig.add_trace(
                go.Scatter(
                    x=daily_power_stats['date_str'].tolist(),
                    y=daily_power_stats['max'].tolist(),
                    mode='lines',
                    name='Max',
                    line=dict(width=0),
                    showlegend=False,
                    hoverinfo='skip'
                ),
                row=2, col=1
            )
            
            fig.add_trace(
                go.Scatter(
                    x=daily_power_stats['date_str'].tolist(),
                    y=daily_power_stats['min'].tolist(),
                    mode='lines',
                    name='Min',
                    line=dict(width=0),
                    fillcolor='rgba(255, 0, 0, 0.2)',
                    fill='tonexty',
                    showlegend=False,
                    hoverinfo='skip'
                ),
                row=2, col=1
            )
        
        # Antenna usage
        if 'Antenna' in self.df.columns:
            antenna_counts = self.df['Antenna'].value_counts()
            # Ensure antenna values are valid
            valid_antennas = antenna_counts[antenna_counts.index.notna()]
            if len(valid_antennas) > 0:
                # Create labels and values lists
                antenna_labels = [f"Antenna {int(a)}" for a in valid_antennas.index if not pd.isna(a)]
                antenna_values = valid_antennas.values.tolist()
                
                fig.add_trace(
                    go.Pie(
                        labels=antenna_labels,
                        values=antenna_values,
                        hole=0.3,
                        hovertemplate='%{label}<br>%{value:,} detections<br>%{percent}<extra></extra>',
                        textinfo='label+percent',  # Show both label and percentage
                        textposition='auto'
                    ),
                    row=2, col=2
                )
        
        fig.update_xaxes(title_text="Power (dBm)", row=1, col=1)
        fig.update_xaxes(title_text="SNR (dB)", row=1, col=2)
        fig.update_xaxes(title_text="Date", row=2, col=1)
        
        fig.update_yaxes(title_text="Count", row=1, col=1)
        fig.update_yaxes(title_text="Count", row=1, col=2)
        
        # Set proper y-axis range for Power Over Time
        if 'mean_power' in self.daily_stats.columns:
            power_min = self.df['Power'].min() - 5
            power_max = self.df['Power'].max() + 5
            fig.update_yaxes(title_text="Power (dBm)", range=[power_min, power_max], row=2, col=1)
        else:
            fig.update_yaxes(title_text="Power (dBm)", row=2, col=1)
        
        fig.update_layout(
            title=f"{self.receiver_name} - Signal Quality Analysis",
            height=700,
            showlegend=False
        )
        
        return fig
    
    def create_tag_summary_plot(self):
        """Create tag detection summary"""
        top_tags = self.tags.head(20)
        
        fig = go.Figure()
        
        # Create hover text with additional information
        hover_text = []
        for tag_id, row in top_tags.iterrows():
            hover_text.append(
                f"Tag: {tag_id}<br>"
                f"Detections: {row['count']:,}<br>"
                f"First: {row['first_detection'].strftime('%Y-%m-%d %H:%M')}<br>"
                f"Last: {row['last_detection'].strftime('%Y-%m-%d %H:%M')}<br>"
                f"Duration: {row['residence_hours']:.1f} hours"
            )
        
        fig.add_trace(
            go.Bar(
                x=list(top_tags.index),
                y=top_tags['count'].values.tolist(),  # Convert to list for proper JSON serialization
                marker_color=top_tags['count'].values.tolist(),  # Convert to list
                marker_colorscale='Blues',
                text=[f"{c:,}" for c in top_tags['count']],
                textposition='outside',
                hovertext=hover_text,
                hovertemplate='%{hovertext}<extra></extra>'
            )
        )
        
        fig.update_layout(
            title=f"{self.receiver_name} - Top 20 Detected Tags",
            xaxis_title="Tag ID (Frequency_Code)",
            yaxis_title="Detection Count",
            xaxis_tickangle=-45,
            height=500,
            showlegend=False
        )
        
        return fig
    
    def create_uptime_calendar(self):
        """Create calendar heatmap showing daily operation"""
        # Create a complete date range
        date_range = pd.date_range(
            start=self.daily_stats['date'].min(),
            end=self.daily_stats['date'].max(),
            freq='D'
        )
        
        # Create dataframe with all dates
        calendar_df = pd.DataFrame({'date': date_range})
        calendar_df['date'] = calendar_df['date'].dt.date
        
        # Merge with actual data
        calendar_df = calendar_df.merge(
            self.daily_stats[['date', 'detections']], 
            on='date', 
            how='left'
        )
        calendar_df['detections'] = calendar_df['detections'].fillna(0)
        
        # Add day of week and week number
        calendar_df['date'] = pd.to_datetime(calendar_df['date'])
        calendar_df['weekday'] = calendar_df['date'].dt.dayofweek
        calendar_df['week'] = calendar_df['date'].dt.isocalendar().week
        
        # Create custom hover text
        hover_text = []
        for _, row in calendar_df.iterrows():
            hover_text.append(
                f"{row['date'].strftime('%A, %B %d, %Y')}<br>"
                f"Detections: {int(row['detections']):,}"
            )
        
        # Create heatmap - convert to lists for proper JSON serialization
        fig = go.Figure(data=go.Heatmap(
            x=calendar_df['week'].values.tolist(),
            y=calendar_df['weekday'].values.tolist(),
            z=calendar_df['detections'].values.tolist(),
            text=hover_text,
            hovertemplate='%{text}<extra></extra>',
            colorscale='Greens',
            showscale=True,
            colorbar=dict(title="Detections"),
            zmin=0
        ))
        
        fig.update_layout(
            title=f"{self.receiver_name} - Daily Operation Calendar",
            xaxis_title="Week Number",
            yaxis=dict(
                title="Day of Week",
                tickmode='array',
                tickvals=list(range(7)),
                ticktext=['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
                autorange='reversed'
            ),
            height=400
        )
        
        return fig
    
    def generate_summary_statistics(self):
        """Generate summary statistics dictionary"""
        total_days = (self.daily_stats['date'].max() - self.daily_stats['date'].min()).days + 1
        operational_days = len(self.daily_stats[self.daily_stats['detections'] > 0])
        
        # Calculate robust statistics
        peak_day_idx = self.daily_stats['detections'].idxmax()
        peak_day = self.daily_stats.loc[peak_day_idx, 'date'] if pd.notna(peak_day_idx) else 'N/A'
        
        peak_hour_idx = self.hourly_stats['detections'].idxmax()
        peak_hour = self.hourly_stats.loc[peak_hour_idx, 'hour'] if pd.notna(peak_hour_idx) else 'N/A'
        
        # Format dates properly
        date_min = pd.to_datetime(self.daily_stats['date'].min()).strftime('%Y-%m-%d')
        date_max = pd.to_datetime(self.daily_stats['date'].max()).strftime('%Y-%m-%d')
        
        stats = {
            'Receiver': self.receiver_name,
            'Analysis Date': datetime.now().strftime('%Y-%m-%d %H:%M'),
            'Data Period': f"{date_min} to {date_max}",
            'Total Detections': f"{len(self.df):,}",
            'Unique Tags': len(self.tags),
            'Total Days': total_days,
            'Operational Days': operational_days,
            'Uptime %': f"{(operational_days/total_days)*100:.1f}%" if total_days > 0 else "N/A",
            'Mean Detections/Day': f"{self.daily_stats['detections'].mean():.0f}",
            'Peak Day': str(peak_day),
            'Peak Hour': f"{peak_hour}:00" if peak_hour != 'N/A' else 'N/A',
            'Mean Power': f"{self.df['Power'].mean():.1f} dBm" if 'Power' in self.df.columns else "N/A",
            'Mean SNR': f"{self.df['SNR'].mean():.1f} dB" if 'SNR' in self.df.columns and not self.df['SNR'].isna().all() else "N/A"
        }
        
        return stats
    
    def generate_html_report(self, output_dir=None):
        """Generate comprehensive HTML report"""
        if output_dir is None:
            output_dir = self.data_file.parent / 'reports'
        else:
            output_dir = Path(output_dir)
        
        output_dir.mkdir(exist_ok=True)
        
        # Run all analyses
        self.load_data()
        self.identify_tags()
        self.calculate_daily_stats()
        self.calculate_hourly_stats()
        
        # Generate all plots
        daily_plot = self.create_daily_detection_plot()
        hourly_plot = self.create_hourly_pattern_plot()
        signal_plot = self.create_signal_quality_plots()
        tag_plot = self.create_tag_summary_plot()
        calendar_plot = self.create_uptime_calendar()
        
        # Generate summary statistics
        stats = self.generate_summary_statistics()
        
        # Create HTML content
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>{self.receiver_name} Telemetry Analysis Report</title>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    margin: 20px;
                    background-color: #f5f5f5;
                }}
                h1 {{
                    color: #2c3e50;
                    border-bottom: 3px solid #3498db;
                    padding-bottom: 10px;
                }}
                h2 {{
                    color: #34495e;
                    margin-top: 30px;
                }}
                .stats-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                    gap: 15px;
                    margin: 20px 0;
                }}
                .stat-card {{
                    background: white;
                    padding: 15px;
                    border-radius: 8px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                .stat-label {{
                    font-weight: bold;
                    color: #7f8c8d;
                    font-size: 12px;
                    text-transform: uppercase;
                }}
                .stat-value {{
                    font-size: 20px;
                    color: #2c3e50;
                    margin-top: 5px;
                }}
                table {{
                    border-collapse: collapse;
                    width: 100%;
                    background: white;
                    margin: 20px 0;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                th, td {{
                    padding: 12px;
                    text-align: left;
                    border-bottom: 1px solid #ddd;
                }}
                th {{
                    background-color: #3498db;
                    color: white;
                }}
                tr:hover {{
                    background-color: #f5f5f5;
                }}
                .plot-container {{
                    background: white;
                    padding: 20px;
                    margin: 20px 0;
                    border-radius: 8px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
            </style>
        </head>
        <body>
            <h1>{self.receiver_name} VHF Telemetry Analysis Report</h1>
            <p><strong>Generated:</strong> {stats['Analysis Date']}</p>
            <p><strong>Data File:</strong> {self.data_file.name}</p>
            
            <h2>Summary Statistics</h2>
            <div class="stats-grid">
        """
        
        # Add statistics cards
        for key, value in stats.items():
            if key not in ['Receiver', 'Analysis Date']:
                html_content += f"""
                <div class="stat-card">
                    <div class="stat-label">{key}</div>
                    <div class="stat-value">{value}</div>
                </div>
                """
        
        html_content += """
            </div>
            
            <h2>Receiver Performance</h2>
            <div class="plot-container">
                <div id="calendar-plot"></div>
            </div>
            
            <div class="plot-container">
                <div id="daily-plot"></div>
            </div>
            
            <div class="plot-container">
                <div id="hourly-plot"></div>
            </div>
            
            <h2>Signal Quality Analysis</h2>
            <div class="plot-container">
                <div id="signal-plot"></div>
            </div>
            
            <h2>Tag Detection Summary</h2>
            <div class="plot-container">
                <div id="tag-plot"></div>
            </div>
            
            <h2>Top 10 Detected Tags</h2>
            <table>
                <tr>
                    <th>Tag ID</th>
                    <th>First Detection</th>
                    <th>Last Detection</th>
                    <th>Detections</th>
                    <th>Residence (hours)</th>
                    <th>Mean Power (dBm)</th>
                    <th>Primary Antenna</th>
                </tr>
        """
        
        # Add top tags table
        for tag_id, row in self.tags.head(10).iterrows():
            html_content += f"""
                <tr>
                    <td>{tag_id}</td>
                    <td>{row['first_detection'].strftime('%Y-%m-%d %H:%M')}</td>
                    <td>{row['last_detection'].strftime('%Y-%m-%d %H:%M')}</td>
                    <td>{row['count']:,}</td>
                    <td>{row['residence_hours']}</td>
                    <td>{row['mean_power']}</td>
                    <td>{int(row['primary_antenna']) if not pd.isna(row['primary_antenna']) else 'N/A'}</td>
                </tr>
            """
        
        html_content += """
            </table>
        """
        
        # Use the same approach as test_plotly_debug.py - combine all plots into one figure
        # and use write_html which we know works correctly
        from plotly.subplots import make_subplots
        import plotly.graph_objects as go
        
        # Create a complete report as a single HTML file
        report_file = output_dir / f"{self.receiver_name}_analysis_report.html"
        
        # Combine all the figures into a single HTML document
        # Use to_html() for each figure to get the proper HTML representation
        full_html = f"""<!DOCTYPE html>
<html>
<head>
    <title>{self.receiver_name} Telemetry Analysis Report</title>
    <meta charset="utf-8">
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #34495e;
            margin-top: 30px;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }}
        .stat-card {{
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .stat-label {{
            font-weight: bold;
            color: #7f8c8d;
            font-size: 12px;
            text-transform: uppercase;
        }}
        .stat-value {{
            font-size: 20px;
            color: #2c3e50;
            margin-top: 5px;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            background: white;
            margin: 20px 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #3498db;
            color: white;
        }}
        tr:hover {{
            background-color: #f5f5f5;
        }}
        .plot-container {{
            background: white;
            padding: 20px;
            margin: 20px 0;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
    </style>
</head>
<body>
    <h1>{self.receiver_name} VHF Telemetry Analysis Report</h1>
    <p><strong>Generated:</strong> {stats['Analysis Date']}</p>
    <p><strong>Data File:</strong> {self.data_file.name}</p>
    
    <h2>Summary Statistics</h2>
    <div class="stats-grid">
"""
        
        # Add statistics cards
        for key, value in stats.items():
            if key not in ['Receiver', 'Analysis Date']:
                full_html += f"""
        <div class="stat-card">
            <div class="stat-label">{key}</div>
            <div class="stat-value">{value}</div>
        </div>
        """
        
        full_html += """
    </div>
    
    <h2>Top 10 Detected Tags</h2>
    <table>
        <tr>
            <th>Tag ID</th>
            <th>First Detection</th>
            <th>Last Detection</th>
            <th>Detections</th>
            <th>Residence (hours)</th>
            <th>Mean Power (dBm)</th>
            <th>Primary Antenna</th>
        </tr>
"""
        
        # Add top tags table
        for tag_id, row in self.tags.head(10).iterrows():
            full_html += f"""
        <tr>
            <td>{tag_id}</td>
            <td>{row['first_detection'].strftime('%Y-%m-%d %H:%M')}</td>
            <td>{row['last_detection'].strftime('%Y-%m-%d %H:%M')}</td>
            <td>{row['count']:,}</td>
            <td>{row['residence_hours']}</td>
            <td>{row['mean_power']}</td>
            <td>{int(row['primary_antenna']) if not pd.isna(row['primary_antenna']) else 'N/A'}</td>
        </tr>
        """
        
        full_html += """
    </table>
    
    <h2>Receiver Performance</h2>
"""
        
        # Now add each plot using to_html with include_plotlyjs=False since we already included it
        plots = [
            ("Daily Operation Calendar", calendar_plot),
            ("Daily Detection Summary", daily_plot),
            ("24-Hour Activity Pattern", hourly_plot),
            ("Signal Quality Analysis", signal_plot),
            ("Top Detected Tags", tag_plot)
        ]
        
        for title, fig in plots:
            # Use to_html to get the div only (no scripts since we included plotly.js in head)
            plot_html = fig.to_html(full_html=False, include_plotlyjs=False)
            full_html += f"""
    <div class="plot-container">
        <h3>{title}</h3>
        {plot_html}
    </div>
"""
        
        full_html += """
</body>
</html>
"""
        
        # Write the complete HTML file
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(full_html)
        
        # Save summary statistics to CSV
        stats_file = output_dir / f"{self.receiver_name}_summary_stats.csv"
        pd.DataFrame([stats]).to_csv(stats_file, index=False)
        
        # Save tag summary to CSV
        tags_file = output_dir / f"{self.receiver_name}_tag_summary.csv"
        self.tags.to_csv(tags_file)
        
        print(f"\nReport generated successfully!")
        print(f"  HTML Report: {report_file}")
        print(f"  Summary Stats: {stats_file}")
        print(f"  Tag Summary: {tags_file}")
        
        return report_file


def main():
    """Main function to run analysis"""
    base_dir = Path(r"C:\Users\jgran\Downloads\dean miller")
    
    # Analyze both receivers
    for receiver in ['Rx3', 'Rx10']:
        print(f"\n{'='*60}")
        print(f"Analyzing {receiver} Data")
        print('='*60)
        
        data_file = base_dir / f"{receiver}_combined_filtered.csv"
        
        if not data_file.exists():
            print(f"Warning: {data_file} not found, skipping...")
            continue
        
        analyzer = TelemetryAnalyzer(data_file, receiver)
        analyzer.generate_html_report()
    
    print("\n" + "="*60)
    print("All analyses complete!")
    print("="*60)


if __name__ == "__main__":
    main()