# Import necessary libraries for HTML parsing, web requests, datetime, threading, and database
from html.parser import HTMLParser
import urllib.request
import datetime
import threading
from db_operations import DBOperations  # Import the DBOperations class

# WeatherScraper class extends HTMLParser to parse weather data from HTML tables
class WeatherScraper(HTMLParser):
    def __init__(self, year, month):
        super().__init__()  # Initialize the parent HTMLParser class
        self.in_row = False  # Flag to track if we're inside a table row
        self.weather = {}  # Dictionary to store weather data for each date
        self.current_row = []  # Temporary list to hold row data as we parse it
        self.year = year  # Year of the weather data being scraped
        self.month = month  # Month of the weather data being scraped
        self.caption = []  # List to store the caption text for each table
        self.seen_captions = set()  # Set to track already processed captions to avoid duplicates
        self.is_caption = False  # Flag to track if we're parsing the caption
        self.ignore = False  # Flag to decide if the current table should be ignored

    def handle_starttag(self, tag, attrs):
        if tag == 'tr':  # If the tag is a table row
            self.in_row = True  # We're inside a row now
            self.current_row = []  # Reset the current row data
        elif tag == 'caption':  # If the tag is a caption
            self.is_caption = True  # We're inside the caption section

    def handle_endtag(self, tag):
        if tag == 'tr' and self.in_row:  # If we're closing a table row
            if self.ignore:  # Skip processing if the table is flagged to be ignored
                self.in_row = False
                return

            # Ensure we have at least 4 columns in the row (day, max temp, min temp, mean temp)
            if len(self.current_row) >= 4:
                day = self.current_row[0]

                if not day.isdigit():  # Ensure the day is a valid number
                    self.in_row = False
                    return

                # Extract and clean up the temperature values
                max_temp = self.replace_legend_m(self.current_row[1])
                min_temp = self.replace_legend_m(self.current_row[2])
                mean_temp = self.replace_legend_m(self.current_row[3])

                # Validate temperatures and save the data if valid
                if self.is_valid_temp(max_temp) and self.is_valid_temp(min_temp) and self.is_valid_temp(mean_temp):
                    full_date = f"{self.year}-{str(self.month).zfill(2)}-{day.zfill(2)}"  # Format date
                    daily_temps = {"Max": max_temp, "Min": min_temp, "Mean": mean_temp}  # Create daily temperature dictionary
                    self.weather[full_date] = daily_temps  # Add to the weather dictionary

            self.in_row = False  # Reset the row flag after processing
        elif tag == 'caption':  # If the tag is a caption
            self.is_caption = False  # We're no longer inside the caption
            caption_text = ''.join(self.caption).strip()  # Join and clean up caption text

            # Check for duplicate captions
            if caption_text in self.seen_captions:
                self.ignore = True  # Ignore this table if the caption is a duplicate
            else:
                self.seen_captions.add(caption_text)  # Add caption to the set
                self.ignore = False  # Process this table if it's not a duplicate

            self.caption = []  # Reset the caption list

    def handle_data(self, data):
        if self.is_caption:  # If we're inside the caption tag
            caption_text = data.strip()
            if caption_text:  # If the caption is not empty, add it
                self.caption.append(caption_text)
        if self.in_row:  # If we're inside a table row
            data = data.strip()  # Clean up data
            if data:  # Only add non-empty data
                self.current_row.append(data)

    def replace_legend_m(self, value):
        # Replace the "LegendM" placeholder with "M"
        return "M" if value == "LegendM" else value

    def is_valid_temp(self, value):
        # Check if the value is a valid temperature or the "M" legend
        try:
            float(value)
            return True
        except ValueError:
            return value == "M"

# Function to generate a list of months between two dates (inclusive)
def generate_month_range(start_date, end_date):
    months = []
    current_date = start_date
    while current_date >= end_date:  # Loop until the current date is before the end date
        months.append(current_date)  # Add current month to the list
        previous_month = current_date.replace(day=1) - datetime.timedelta(days=1)  # Move to previous month
        current_date = previous_month
    return months

# Threading lock to ensure thread-safe database operations
db_lock = threading.Lock()

# Function to fetch weather data for a specific month and store it
def fetch_weather_data_for_month(month_date):
    year = month_date.year  # Extract year
    month = month_date.month  # Extract month
    month_str = str(month).zfill(2)  # Format month with leading zero
    year_str = str(year)  # Convert year to string
    url = f"http://climate.weather.gc.ca/climate_data/daily_data_e.html?StationID=27174&timeframe=2&StartYear=1840&EndYear={year_str}&Day=1&Year={year_str}&Month={month_str}#"

    myparser = WeatherScraper(year, month)  # Initialize WeatherScraper

    # Fetch the HTML content for the month
    with urllib.request.urlopen(url) as response:
        html = response.read().decode("utf-8")  # Read and decode HTML response
    myparser.feed(html)  # Parse the HTML content

    full_caption = ' '.join(myparser.caption)  # Join caption text into one string
    month_key = f"{year_str}-{month_str}"  # Create a key for this month

    if not myparser.ignore:  # If the table is not ignored
        # Save the scraped data to the all_weather_data dictionary
        all_weather_data[month_key] = {
            "caption": full_caption,
            "weather": myparser.weather
        }

        # Use the lock to ensure that database writes are thread-safe
        with db_lock:
            db_ops.save_data(myparser.weather, location="Winnipeg")  # Save data to database

# Function to initiate multi-threaded weather scraping for a range of months
def threaded_weather_scraping(start_date, end_date):
    global all_weather_data  # Access the global all_weather_data variable
    months_in_range = generate_month_range(start_date, end_date)  # Generate the list of months in the date range

    threads = []  # List to hold thread objects

    # Create and start a new thread for each month in the range
    for month_date in months_in_range:
        thread = threading.Thread(target=fetch_weather_data_for_month, args=(month_date,))
        threads.append(thread)
        thread.start()

    # Wait for all threads to finish
    for thread in threads:
        thread.join()

# Automatically calculate the date range to scrape
current_date = datetime.datetime.now()  # Get the current date
start_date = current_date  # Set the start date to the current date
end_date = datetime.datetime(1996, 10, 1)  # Set the end date to October 1996

all_weather_data = {}  # Dictionary to store all scraped weather data

# Initialize the DBOperations instance
db_ops = DBOperations()

# Start the weather scraping in parallel using threads
threaded_weather_scraping(start_date, end_date)

# Print out the collected weather data
for month_key, month_data in sorted(all_weather_data.items(), reverse=True):
    print(f"Weather data for {month_key} (Caption: {month_data['caption']}):")
    for date, daily_temps in sorted(month_data["weather"].items(), reverse=True):
        print(f"  Date: {date}, Max Temp: {daily_temps['Max']}, Min Temp: {daily_temps['Min']}, Mean Temp: {daily_temps['Mean']}")