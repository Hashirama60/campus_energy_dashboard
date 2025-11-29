Campus Energy Dashboard
Objective

The Campus Energy Dashboard is a Python-based project designed to automate the ingestion, validation, aggregation, and visualization of energy consumption data across multiple campus buildings. The dashboard processes monthly CSV files containing meter readings, computes daily and weekly statistics, models data using object-oriented programming (OOP), generates visual reports, and exports cleaned data and summaries for analysis and decision-making.

Key features include:

    Data ingestion from multiple CSV files with error handling.
    Aggregation of energy usage at daily, weekly, and building levels.
    OOP modeling for scalable data management.
    Multi-chart visualizations in a dashboard format.
    Export of processed data and an executive summary.

Dataset Source

The dataset consists of sample CSV files located in the /data/ directory. Each file represents a building's monthly energy usage data and follows the naming convention: BuildingName_Month.csv (e.g., BuildingA_Jan.csv).

    Columns:
        timestamp: Date and time of the reading (e.g., "2023-01-01 10:00:00").
        kwh: Kilowatt-hours consumed.
    Source: For this project, sample data is generated or provided. In a real-world scenario, this could come from IoT sensors, utility providers, or databases. Ensure files are placed in /data/ before running the script.

If no real data is available, the script includes error handling for missing or corrupt files.
Requirements

    Python 3.7+
    Libraries: pandas, matplotlib, pathlib (built-in), os (built-in), logging (built-in)
    Install dependencies: pip install pandas matplotlib

Installation and Setup

    Clone the repository: git clone https://github.com/yourusername/campus-energy-dashboard-yourname.git
    Navigate to the project directory: cd campus-energy-dashboard-yourname
    Place your CSV files in the /data/ directory.
    Run the main script: python main.py

Usage

Execute the main.py script to process the data and generate outputs:

    Data Ingestion: Reads and combines CSV files into a single DataFrame.
    Aggregation: Computes daily totals, weekly aggregates, and building summaries.
    OOP Modeling: Creates Building and MeterReading objects for organized data handling.
    Visualization: Generates a dashboard PNG with trend lines, bar charts, and scatter plots.
    Export: Saves cleaned data, summaries, and a text report to the /output/ directory.

Outputs:

    cleaned_energy_data.csv: Combined and cleaned dataset.
    building_summary.csv: Summary statistics per building (mean, min, max, total kWh).
    summary.txt: Executive summary with key metrics.
    dashboard.png: Multi-chart visualization.

Methodology

The project is structured into five tasks as outlined below:

    Data Ingestion and Validation:
        Uses pathlib to iterate through /data/ and detect CSV files.
        Reads files with pandas.read_csv(), handling corrupt data by skipping bad lines.
        Adds metadata (building name, month) from filenames.
        Logs errors for missing or invalid files.

    Core Aggregation Logic:
        Defines functions for daily totals (calculate_daily_totals), weekly aggregates (calculate_weekly_aggregates), and building summaries (building_wise_summary).
        Utilizes pandas.groupby() and resample() for time-based aggregations.
        Stores results in DataFrames and dictionaries.

    Object-Oriented Modeling:
        MeterReading class: Represents individual readings with timestamp and kWh.
        Building class: Manages a list of readings and computes totals/reports.
        BuildingManager class: Oversees all buildings, populates from DataFrame, and generates reports.

    Visual Output with Matplotlib:
        Creates a 2x2 subplot dashboard:
            Trend line: Daily consumption over time per building.
            Bar chart: Average weekly usage across buildings.
            Scatter plot: Peak daily consumption vs. time.
        Saves as dashboard.png.

    Persistence and Executive Summary:
        Exports DataFrames to CSV.
        Generates summary.txt with total consumption, highest-consuming building, peak load time, and trends.
        Prints summary to console.

Insights

Based on the processed data (from summary.txt):

    Total Campus Consumption: [Insert value from summary.txt, e.g., 15000 kWh] – Indicates overall energy usage across the campus.
    Highest-Consuming Building: [e.g., BuildingA] – Highlights areas for energy efficiency improvements.
    Peak Load Time: [e.g., 2023-01-15 14:00:00] – Useful for demand management and scheduling.
    Weekly Trends: Average weekly consumption varies between [min] and [max] kWh, showing patterns like higher usage on weekdays.
    Additional Observations: Visualizations reveal trends in daily consumption, allowing for comparisons across buildings. Buildings with higher peaks may benefit from load balancing.

These insights can inform campus sustainability initiatives, such as retrofitting high-consumption buildings or optimizing usage during peak times.
