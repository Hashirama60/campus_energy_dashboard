import os
import pandas as pd
import logging
from pathlib import Path
from datetime import datetime
import matplotlib.pyplot as plt

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


# Task 1: Data Ingestion and Validation
def ingest_data(data_dir):
    df_combined = pd.DataFrame()
    data_path = Path(data_dir)

    if not data_path.exists():
        logging.error(f"Data directory {data_dir} does not exist.")
        return df_combined

    for csv_file in data_path.glob('*.csv'):
        try:
            df = pd.read_csv(csv_file, on_bad_lines='skip')  # may need engine="python" if old pandas

            # Basic schema validation
            required_cols = {'timestamp', 'kWh'}
            missing = required_cols - set(df.columns)
            if missing:
                logging.warning(f"{csv_file} is missing columns {missing}. Skipping this file.")
                continue

            # Assume filename format: buildingName_month.csv, e.g., BuildingA_Jan.csv
            parts = csv_file.stem.split('_')
            if len(parts) >= 2:
                building_name = parts[0]
                month = parts[1]
                df['building'] = building_name
                df['month'] = month
            else:
                logging.warning(
                    f"Filename {csv_file.name} does not match expected format 'Building_Month.csv'. "
                    "Skipping metadata addition."
                )

            # Type coercions
            df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
            df['kWh'] = pd.to_numeric(df['kWh'], errors='coerce')

            # Drop rows with invalid timestamp or kwh
            before_drop = len(df)
            df = df.dropna(subset=['timestamp', 'kWh'])
            after_drop = len(df)
            if before_drop != after_drop:
                logging.info(f"Dropped {before_drop - after_drop} invalid rows from {csv_file.name}")

            if df.empty:
                logging.warning(f"All rows invalid in {csv_file.name}. Skipping this file.")
                continue

            df_combined = pd.concat([df_combined, df], ignore_index=True)
            logging.info(f"Successfully ingested {csv_file.name}")

        except FileNotFoundError:
            logging.error(f"File {csv_file} not found.")
        except Exception as e:
            logging.error(f"Error reading {csv_file}: {e}")

    if df_combined.empty:
        logging.error("No valid data found in any CSV files.")
        return df_combined

    # Ensure timestamp is datetime and sorted
    if 'timestamp' in df_combined.columns:
        df_combined['timestamp'] = pd.to_datetime(df_combined['timestamp'], errors='coerce')
        df_combined = df_combined.dropna(subset=['timestamp'])
        df_combined = df_combined.sort_values('timestamp')

    return df_combined


# Task 2: Core Aggregation Logic
def calculate_daily_totals(df):
    if df.empty:
        logging.error("DataFrame is empty in calculate_daily_totals.")
        return pd.DataFrame()

    if not {'timestamp', 'building', 'kWh'} <= set(df.columns):
        raise KeyError("calculate_daily_totals requires 'timestamp', 'building', and 'kWh' columns.")

    df = df.copy()
    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
    df = df.dropna(subset=['timestamp'])
    df = df.set_index('timestamp')
    df = df.sort_index()

    df_daily = df.groupby('building').resample('D')['kWh'].sum().reset_index()
    return df_daily


def calculate_weekly_aggregates(df):
    if df.empty:
        logging.error("DataFrame is empty in calculate_weekly_aggregates.")
        return pd.DataFrame()

    if not {'timestamp', 'building', 'kWh'} <= set(df.columns):
        raise KeyError("calculate_weekly_aggregates requires 'timestamp', 'building', and 'kWh' columns.")

    df = df.copy()
    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
    df = df.dropna(subset=['timestamp'])
    df = df.set_index('timestamp')
    df = df.sort_index()

    df_weekly = df.groupby('building').resample('W')['kWh'].sum().reset_index()
    return df_weekly


def building_wise_summary(df):
    if df.empty:
        logging.error("DataFrame is empty in building_wise_summary.")
        return pd.DataFrame()

    if not {'building', 'kWh'} <= set(df.columns):
        raise KeyError("building_wise_summary requires 'building' and 'kWh' columns.")

    df = df.copy()
    df['kWh'] = pd.to_numeric(df['kWh'], errors='coerce')
    df = df.dropna(subset=['kWh'])

    summary = df.groupby('building')['kWh'].agg(['mean', 'min', 'max', 'sum']).reset_index()
    return summary


# Task 3: Object-Oriented Modeling
class MeterReading:
    def __init__(self, timestamp, kWh):
        self.timestamp = timestamp
        self.kWh = kWh


class Building:
    def __init__(self, name):
        self.name = name
        self.meter_readings = []

    def add_reading(self, reading):
        self.meter_readings.append(reading)

    def calculate_total_consumption(self):
        return sum(float(reading.kWh) for reading in self.meter_readings)

    def generate_report(self):
        total = self.calculate_total_consumption()
        return f"Building {self.name}: Total consumption {total:.2f} kWh"


class BuildingManager:
    def __init__(self):
        self.buildings = {}

    def add_building(self, building):
        self.buildings[building.name] = building

    def populate_from_df(self, df):
        if df.empty:
            logging.warning("populate_from_df called with an empty DataFrame.")
            return

        required_cols = {'building', 'timestamp', 'kWh'}
        if not required_cols <= set(df.columns):
            raise KeyError(f"populate_from_df requires columns {required_cols}")

        for _, row in df.iterrows():
            building_name = row['building']
            if pd.isna(building_name):
                continue

            if building_name not in self.buildings:
                self.buildings[building_name] = Building(building_name)

            reading = MeterReading(row['timestamp'], row['kWh'])
            self.buildings[building_name].add_reading(reading)

    def get_all_reports(self):
        return [building.generate_report() for building in self.buildings.values()]


# Task 4: Visual Output with Matplotlib
def create_dashboard(df_daily, df_weekly, summary):
    if df_daily.empty or df_weekly.empty:
        logging.error("df_daily or df_weekly is empty. Dashboard will not be created.")
        return

    fig, axes = plt.subplots(2, 2, figsize=(15, 10))

    # Trend Line: Daily consumption over time for all buildings
    for building in df_daily['building'].unique():
        building_data = df_daily[df_daily['building'] == building]
        axes[0, 0].plot(building_data['timestamp'], building_data['kWh'], label=building)
    axes[0, 0].set_title('Daily Consumption Trend')
    axes[0, 0].set_xlabel('Date')
    axes[0, 0].set_ylabel('kWh')
    axes[0, 0].legend()

    # Bar Chart: Average weekly usage across buildings
    avg_weekly = df_weekly.groupby('building')['kWh'].mean()
    avg_weekly.plot(kind='bar', ax=axes[0, 1])
    axes[0, 1].set_title('Average Weekly Usage')
    axes[0, 1].set_xlabel('Building')
    axes[0, 1].set_ylabel('Average kWh')

    # Scatter Plot: Peak daily kWh per building over time
    max_daily = df_daily.groupby(['building', 'timestamp'])['kWh'].max().reset_index()
    for building in max_daily['building'].unique():
        building_data = max_daily[max_daily['building'] == building]
        axes[1, 0].scatter(building_data['timestamp'], building_data['kWh'], label=building)
    axes[1, 0].set_title('Peak Daily Consumption')
    axes[1, 0].set_xlabel('Date')
    axes[1, 0].set_ylabel('Peak kWh')
    axes[1, 0].legend()

    # Hide the last subplot if not used
    axes[1, 1].axis('off')

    plt.tight_layout()
    plt.savefig('dashboard.png')
    plt.show()


# Task 5: Persistence and Executive Summary
def export_data(df_combined, summary, output_dir='output'):
    if df_combined.empty or summary.empty:
        logging.error("df_combined or summary is empty. Skipping export.")
        return

    os.makedirs(output_dir, exist_ok=True)
    df_combined.to_csv(os.path.join(output_dir, 'cleaned_energy_data.csv'), index=False)
    summary.to_csv(os.path.join(output_dir, 'building_summary.csv'), index=False)

    # Generate summary report
    total_consumption = df_combined['kWh'].sum()

    # Guard against all-NaN 'sum' column
    if summary['sum'].notna().any():
        highest_building_row = summary.loc[summary['sum'].idxmax()]
        highest_building = highest_building_row['building']
    else:
        highest_building = "N/A"

    # Assume peak load time is the max kwh timestamp
    if df_combined['kWh'].notna().any():
        peak_idx = df_combined['kWh'].idxmax()
        peak_time = df_combined.loc[peak_idx]['timestamp']
    else:
        peak_time = "N/A"

    # Weekly trends: average weekly consumption
    df_temp = df_combined.copy()
    df_temp = df_temp.set_index('timestamp')
    df_temp = df_temp.sort_index()
    weekly_trend = df_temp.resample('W')['kWh'].mean()

    if not weekly_trend.empty:
        weekly_min = weekly_trend.min()
        weekly_max = weekly_trend.max()
    else:
        weekly_min = weekly_max = 0

    summary_text = f"""
Executive Summary:
- Total Campus Consumption: {total_consumption:.2f} kWh
- Highest-Consuming Building: {highest_building}
- Peak Load Time: {peak_time}
- Weekly Trends: Average weekly consumption ranges from {weekly_min:.2f} to {weekly_max:.2f} kWh
"""

    with open(os.path.join(output_dir, 'summary.txt'), 'w') as f:
        f.write(summary_text)

    print(summary_text)


# Main execution
if __name__ == "__main__":
    data_dir = 'data'
    df_combined = ingest_data(data_dir)

    if df_combined.empty:
        logging.error("No data ingested. Exiting.")
        raise SystemExit(1)

    # Task 2
    df_daily = calculate_daily_totals(df_combined)
    df_weekly = calculate_weekly_aggregates(df_combined)
    summary = building_wise_summary(df_combined)

    # Task 3
    manager = BuildingManager()
    manager.populate_from_df(df_combined)
    reports = manager.get_all_reports()
    for report in reports:
        print(report)

    # Task 4
    create_dashboard(df_daily, df_weekly, summary)

    # Task 5
    export_data(df_combined, summary)
