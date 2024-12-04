"""
Description: This module defines the PlotOperations class, which provides methods to fetch weather data 
             from a CSV file and generate various types of plots (boxplot and line plot) to visualize 
             temperature data over time. It includes functionality for extracting, processing, and 
             visualizing temperature data from a specified year range or a specific month in a year.
Author: Angelo Marcial + Mischa Pustogorodsky
"""

import csv
import matplotlib.pyplot as plt
import matplotlib.dates as mdates


# Module docstring
""" This module contains the PlotOperations class to fetch, process, and plot weather data. """

class PlotOperations:
    """Class for performing operations related to plotting weather data."""

    def __init__(self, csv_filename="weather_data.csv"):
        """Initialize the class with the CSV filename."""
        self.csv_filename = csv_filename  # CSV file containing weather data

    def fetch_data_from_csv(self, start_year, end_year):
        """
        Fetch weather data from the CSV file for the specified year range.
        """
        weather_data = []
        with open(self.csv_filename, mode="r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                try:
                    year = int(row["sample_date"].split("-")[0])
                    if start_year <= year <= end_year:
                        avg_temp = float(row["avg_temp"]) if row["avg_temp"] != "M" else None
                        if avg_temp is not None:
                            weather_data.append({
                                "sample_date": row["sample_date"],
                                "avg_temp": avg_temp,
                            })
                except (ValueError, KeyError):  # Skip rows with invalid data
                    continue
        return weather_data

    def plot_boxplot(self, start_year, end_year):
        """
        Create a boxplot for mean temperatures for the specified year range.
        """
        data = self.fetch_data_from_csv(start_year, end_year)
        if not data:
            print(f"No valid data found for the range {start_year} to {end_year}.")
            return

        # Organize data by month
        monthly_data = {month: [] for month in range(1, 13)}
        for record in data:
            date = record["sample_date"]
            avg_temp = record["avg_temp"]
            month = int(date.split("-")[1])
            monthly_data[month].append(avg_temp)

        # Prepare data for plotting
        boxplot_data = [monthly_data[month] for month in range(1, 13) if monthly_data[month]]

        # Plot the boxplot
        plt.figure(figsize=(10, 6))
        plt.boxplot(
            boxplot_data,
            labels=[str(m) for m in range(1, 13)],
            patch_artist=False,
            flierprops={"marker": "o", "color": "black", "markersize": 5},
            medianprops={"color": "orange"},
            whiskerprops={"color": "black"},
            capprops={"color": "black"},
            boxprops={"color": "black"}
        )

        plt.title(f"Monthly Temperature Distribution for: {start_year} to {end_year}")
        plt.xlabel("Month")
        plt.ylabel("Temperature (Celsius)")
        plt.show()

    def plot_lineplot(self, year, month):
        """
        Create a line plot for daily mean temperatures for a specific month and year.
        """
        data = self.fetch_data_from_csv(year, year)
        if not data:
            print(f"No valid data found for the year {year}.")
            return

        # Extract daily temperatures for the specified month
        daily_temps = []
        full_dates = []
        for record in data:
            date = record["sample_date"]
            avg_temp = record["avg_temp"]
            record_year = int(date.split("-")[0])
            record_month = int(date.split("-")[1])
            record_day = int(date.split("-")[2])
            if record_year == year and record_month == month:
                full_dates.append(f"{record_year}-{record_month:02d}-{record_day:02d}")
                daily_temps.append(avg_temp)

        if not full_dates:
            print(f"No data available for {year}-{month:02d}.")
            return

        # Convert dates to datetime objects for better plotting
        full_dates_dt = [mdates.datestr2num(date) for date in full_dates]

        # Plot the line plot
        plt.figure(figsize=(12, 6))
        plt.plot(full_dates_dt, daily_temps, marker="o", label=f"{year}-{month:02d}")
        plt.title(f"Daily Avg Temperatures: {year}-{month:02d}")
        plt.xlabel("Date")
        plt.ylabel("Avg Daily Temp")

        # Format the x-axis to show full dates
        plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
        plt.gca().xaxis.set_major_locator(mdates.DayLocator())

        # Set x-axis limits to fit only the selected month
        plt.xlim(min(full_dates_dt), max(full_dates_dt))

        plt.xticks(rotation=45)
        plt.grid(True)
        plt.tight_layout()
        plt.legend()
        plt.show()
