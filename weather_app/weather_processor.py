import subprocess
import datetime
from scrape_weather import threaded_weather_scraping  # Import the scraping function
from query_weather import query_weather  # Import query_weather function

class WeatherProcessor:
    def __init__(self):
        pass

    def run(self):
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
                self.scrape_weather_data_custom()  # Option 2: Custom date range download
            elif choice == "3":
                self.run_plotting()  # Option 3: Generate plots
            elif choice == "4":
                print("Exiting the program.")
                break
            else:
                print("Invalid choice. Please choose 1, 2, 3, or 4.")

    def scrape_weather_data_full(self):
        """Scrapes the full dataset from today to 2020-01-01 (default date range)."""
        # Default date range for the full dataset
        end_date = datetime.datetime(2020, 1, 1)
        start_date = datetime.datetime.now()

        print("Starting weather data scraping (full dataset)...")
        # Call the threaded_weather_scraping function from the weather_scraper module
        threaded_weather_scraping(start_date, end_date)
        print("Weather data scraping completed.")

        # Once scraping is done, query the weather data and export to CSV
        query_weather()  # This will query the database and export the results to CSV

    def scrape_weather_data_custom(self):
        """Scrapes weather data based on user-defined start and end dates."""
        print("Starting weather data scraping (custom dates)...")

        # Ask the user for start and end dates, using a default end date of today
        start_date_str = input("Enter the latest date in set (YYYY-MM-DD): ")
        end_date_str = input("Enter the earliest date in set (YYYY-MM-DD): ")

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
        """Runs the plotting script."""
        print("Running plotting options...")

        result = subprocess.run(["python", "plots.py"])

        # Print the result or errors
        if result.stdout:
            print(result.stdout)  # Output from plots.py
        if result.stderr:
            print(f"Error occurred: {result.stderr}")

    def process_weather_data(self):
        """Placeholder for processing logic (no change)."""
        print("Processing weather data...")

def main():
    weather_processor = WeatherProcessor()
    weather_processor.run()

if __name__ == "__main__":
    main()
