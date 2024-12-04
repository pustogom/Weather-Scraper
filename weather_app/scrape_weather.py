"""
Description: This module defines the WeatherScraper class for scraping and parsing 
             weather data from HTML tables. It utilizes multi-threading to fetch 
             weather data for a range of months and stores the data in a global 
             dictionary and a database. The module supports extracting daily 
             temperatures (max, min, and mean) for each date and includes logic 
             for handling table captions, detecting duplicates, and ignoring 
             tables with repeated captions. It also provides functions for 
             generating a range of months between two dates and safely writing 
             data to a database.

Author: Angelo Marcial + Mischa Pustogorodsky
"""

# Import necessary libraries for HTML parsing, web requests, datetime, threading, and database
from html.parser import HTMLParser
import urllib.request
import datetime
import threading
from db_operations import DBOperations  # Import the DBOperations class

# Initialize the all_weather_data dictionary globally
all_weather_data = {}

# Initialize DBOperations instance globally
db_ops = DBOperations()

# WeatherScraper class extends HTMLParser to parse weather data from HTML tables
class WeatherScraper(HTMLParser):
    """
    This class extends HTMLParser to scrape weather data from HTML tables, 
    extracting the maximum, minimum, and mean temperatures for each day of the 
    specified month and year.
    """

    def __init__(self, year, month):
        """
        Initializes the WeatherScraper instance with year, month, and other state 
        variables for tracking parsed data.

        Parameters:
            year (int): The year of the weather data.
            month (int): The month of the weather data.
        """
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
        """
        Handles the start tags of the HTML content. Specifically, it processes
        <tr> (table row) and <caption> tags to track the current parsing state.

        Parameters:
            tag (str): The name of the HTML tag.
            attrs (list): A list of attributes for the tag.
        """
        if tag == 'tr':  # If the tag is a table row
            self.in_row = True  # We're inside a row now
            self.current_row = []  # Reset the current row data
        elif tag == 'caption':  # If the tag is a caption
            self.is_caption = True  # We're inside the caption section

    def handle_endtag(self, tag):
        """
        Handles the end tags of the HTML content, specifically for <tr> (table 
        row) and <caption> tags. It processes the data in the rows and checks 
        for duplicate captions.

        Parameters:
            tag (str): The name of the HTML tag.
        """
        if tag == 'tr' and self.in_row:  # If we're closing a table row
            if self.ignore:  # Skip processing if the table is flagged to be
                             # ignored
                self.in_row = False
                return

            # Ensure we have at least 4 columns in the row
            # (day, max temp, min temp, mean temp)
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

                    full_date = f"{self.year}-{str(self.month).zfill(2)}-{day.zfill(2)}"
                    # Create daily temperature dictionary
                    daily_temps = {"Max": max_temp, "Min": min_temp, "Mean": mean_temp}
                    # Add to the weather dictionary
                    self.weather[full_date] = daily_temps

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
        """
        Handles the data inside tags, specifically processing row data and caption 
        text for the table.

        Parameters:
            data (str): The raw data inside a tag.
        """
        if self.is_caption:  # If we're inside the caption tag
            caption_text = data.strip()
            if caption_text:  # If the caption is not empty, add it
                self.caption.append(caption_text)
        if self.in_row:  # If we're inside a table row
            data = data.strip()  # Clean up data
            if data:  # Only add non-empty data
                self.current_row.append(data)

    def replace_legend_m(self, value):
        """
        Replaces the placeholder "LegendM" with the string "M".

        Parameters:
            value (str): The value to be checked and potentially replaced.

        Returns:
            str: The value after replacing "LegendM" with "M", if applicable.
        """
        return "M" if value == "LegendM" else value

    def is_valid_temp(self, value):
        """
        Validates if the value is a valid temperature or the placeholder "M".

        Parameters:
            value (str): The value to be validated.

        Returns:
            bool: True if the value is a valid temperature or "M", False otherwise.
        """
        try:
            float(value)
            return True
        except ValueError:
            return value == "M"

# Function to generate a list of months between two dates (inclusive)
def generate_month_range(start_date, end_date):
    """
    Generates a list of months between the provided start and end dates, 
    inclusive of both dates.

    Parameters:
        start_date (datetime): The starting date.
        end_date (datetime): The ending date.

    Returns:
        list: A list of datetime objects representing the first day of each month 
              between the start and end dates.
    """
    months = []
    current_date = start_date
    while current_date >= end_date:  # Loop until the current date is before the end date
        months.append(current_date)  # Add current month to the list
        # Move to previous month
        previous_month = current_date.replace(day=1) - datetime.timedelta(days=1)
        current_date = previous_month
    return months

# Threading lock to ensure thread-safe database operations
db_lock = threading.Lock()

# Function to fetch weather data for a specific month and store it
def fetch_weather_data_for_month(month_date):
    """
    Fetches the weather data for a specific month by scraping the corresponding 
    webpage and storing the data in both the global dictionary and the database.

    Parameters:
        month_date (datetime): The date representing the month to fetch data for.
    """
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
            # Save data to database
            db_ops.save_data(myparser.weather, location="Winnipeg")

# Function to initiate multi-threaded weather scraping for a range of months
def threaded_weather_scraping(start_date, end_date):
    """
    Initiates multi-threaded weather data scraping for a range of months between 
    the provided start and end dates.

    Parameters:
        start_date (datetime): The starting date for the scraping range.
        end_date (datetime): The ending date for the scraping range.
    """
    global all_weather_data  # Access the global all_weather_data variable
    # Generate the list of months in the date range
    months_in_range = generate_month_range(start_date, end_date)

    threads = []  # List to hold thread objects

    # Create and start a new thread for each month in the range
    for month_date in months_in_range:
        thread = threading.Thread(target=fetch_weather_data_for_month, args=(month_date,))
        threads.append(thread)
        thread.start()

    # Wait for all threads to finish
    for thread in threads:
        thread.join()

    # Print out the collected weather data
    for month_key, month_data in sorted(all_weather_data.items(), reverse=True):
        print(f"Weather data for {month_key} (Caption: {month_data['caption']}):")
        for date, daily_temps in sorted(month_data["weather"].items(),
                                        reverse=True):
            print(f"  Date: {date}, Max Temp: {daily_temps['Max']}, Min Temp: {daily_temps['Min']}, Mean Temp: {daily_temps['Mean']}")
