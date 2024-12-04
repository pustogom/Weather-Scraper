"""
Description: This module defines the WeatherProcessor class to interact with
             various weather-related operations. The class includes methods 
             for scraping weather data for a full or custom date range, 
             generating plots, and querying/exporting data. It serves as the 
             main interface for handling weather data processing tasks, 
             including interacting with the `scrape_weather` and `query_weather` 
             modules.

Author: Angelo Marcial + Mischa Pustogorodsky
"""

import subprocess
import datetime
from scrape_weather import threaded_weather_scraping  
from query_weather import query_weather  

class WeatherProcessor:
    """
    A class that provides methods for scraping weather data, generating plots, 
    and querying/exporting data.
    """
    
    def __init__(self):
        """
        Initializes the WeatherProcessor instance.
        """
        # No need for 'pass' as the constructor does not need to initialize anything.
        pass

    def run(self):
        """
        Main method to interact with the user through the terminal. It presents 
        options for scraping weather data, generating plots, and exiting the 
        program.
        """
        while True:
            print("\nChoose an option:")
            print("1. Scrape weather data (full dataset)")
            print("2. Scrape weather data (custom date range)")
            print("3. Generate plots")
            print("4. Exit")
            choice = input("Enter your choice (1, 2, 3, or 4): ")

            if choice == "1":
                self.scrape_weather_data_full()  # Option 1: Full dataset download
            elif choice == "2":
                start_date_str = input("Enter start date (YYYY-MM-DD): ")
                end_date_str = input("Enter end date (YYYY-MM-DD): ")
                self.scrape_weather_data_custom(start_date_str, end_date_str)  # Custom date range
            elif choice == "3":
                self.run_plotting()  # Option 3: Generate plots
            elif choice == "4":
                print("Exiting the program.")
                break
            else:
                print("Invalid choice. Please choose 1, 2, 3, or 4.")

    def scrape_weather_data_full(self):
        """
        Scrapes the full dataset from today to 2020-01-01 (default date range).
        """
        # Default date range for the full dataset
        end_date = datetime.datetime(2020, 1, 1)
        start_date = datetime.datetime.now()

        print("Starting weather data scraping (full dataset)...")
        # Call the threaded_weather_scraping function from the weather_scraper module
        threaded_weather_scraping(start_date, end_date)
        print("Weather data scraping completed.")

        # Once scraping is done, query the weather data and export to CSV
        query_weather()  # This will query the database and export the results to CSV

    def scrape_weather_data_custom(self, start_date_str, end_date_str):
        """
        Scrapes weather data based on user-defined start and end dates.

        Parameters:
            start_date_str (str): The start date as a string in the format YYYY-MM-DD.
            end_date_str (str): The end date as a string in the format YYYY-MM-DD.
        """
        print("Starting weather data scraping (custom dates)...")

        # Convert the date strings to datetime objects
        try:
            start_date = datetime.datetime.strptime(start_date_str, "%Y-%m-%d")
            end_date = datetime.datetime.strptime(end_date_str, "%Y-%m-%d")
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD.")
            return

        print(f"Starting weather data scraping from {start_date} to {end_date}...")
        # Call the threaded_weather_scraping function with user-defined dates
        threaded_weather_scraping(start_date, end_date)
        print("Weather data scraping completed.")

        # Once scraping is done, query the weather data and export to CSV
        query_weather()  # This will query the database and export the results to CSV

    def run_plotting(self):
        """
        Runs the plotting script using subprocess to call the `plots.py` script.
        """
        print("Running plotting options...")

        result = subprocess.run(["python", "plots.py"], check=True)

        # Print the result or errors
        if result.stdout:
            print(result.stdout)  # Output from plots.py
        if result.stderr:
            print(f"Error occurred: {result.stderr}")

    def process_weather_data(self):
        """
        Placeholder for processing logic (no change).
        """
        print("Processing weather data...")

def main():
    """
    Main function that initializes the WeatherProcessor and runs the interactive 
    menu for the user.
    """
    weather_processor = WeatherProcessor()
    weather_processor.run()

if __name__ == "__main__":
    main()
