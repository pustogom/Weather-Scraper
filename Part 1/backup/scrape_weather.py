# Import necessary libraries for HTML parsing, web requests, datetime, and threading
from html.parser import HTMLParser
import urllib.request
import datetime
import threading

# Define a custom HTMLParser to handle the scraping of weather data
class WeatherScraper(HTMLParser):
    def __init__(self, year, month):
        super().__init__()
        # Initialize instance variables to store state and weather data
        self.in_row = False
        self.weather = {}
        self.current_row = []
        self.year = year
        self.month = month
        self.caption = []
        self.seen_captions = set()

    # Handle the start of an HTML tag (e.g., tr, caption)
    def handle_starttag(self, tag, attrs):
        if tag == 'tr':  # Start of a new row in the table
            self.in_row = True
            self.current_row = []  # Reset current row data
        elif tag == 'caption':  # Start of the caption tag (which holds the caption text)
            self.is_caption = True

    # Handle the end of an HTML tag
    def handle_endtag(self, tag):
        if tag == 'tr' and self.in_row:  # End of a row tag
            # Ensure the row has at least 4 elements (day, max, min, and mean temperature)
            if len(self.current_row) >= 4:
                day = self.current_row[0]

                # If the first element is not a valid day, skip the row
                if not day.isdigit():
                    self.in_row = False
                    return

                # Extract the temperatures from the row
                max_temp = self.current_row[1]
                min_temp = self.current_row[2]
                mean_temp = self.current_row[3]

                # Replace any special legend values (e.g., "M" for missing data)
                max_temp = self.replace_legend_m(max_temp)
                min_temp = self.replace_legend_m(min_temp)
                mean_temp = self.replace_legend_m(mean_temp)

                # Only add valid temperatures to the weather data
                if self.is_valid_temp(max_temp) and self.is_valid_temp(min_temp) and self.is_valid_temp(mean_temp):
                    full_date = f"{self.year}-{str(self.month).zfill(2)}-{day.zfill(2)}"
                    daily_temps = {"Max": max_temp, "Min": min_temp, "Mean": mean_temp}
                    self.weather[full_date] = daily_temps

            self.in_row = False
        elif tag == 'caption':  # End of the caption tag
            self.is_caption = False

    # Handle the text content inside an HTML tag
    def handle_data(self, data):
        if self.in_row:  # If we're inside a row, add the data to the current row
            data = data.strip()
            if data:
                self.current_row.append(data)
        if hasattr(self, 'is_caption') and self.is_caption:  # If we're in the caption tag, store the caption text
            caption_text = data.strip()
            if caption_text and caption_text not in self.seen_captions:
                self.caption.append(caption_text)
                self.seen_captions.add(caption_text)

    # Helper method to handle the "LegendM" value for missing data
    def replace_legend_m(self, value):
        return "M" if value == "LegendM" else value

    # Check if a temperature value is valid (either a number or "M" for missing data)
    def is_valid_temp(self, value):
        try:
            float(value)  # Try converting to float to check for valid temperature
            return True
        except ValueError:
            return value == "M"  # "M" is a valid value representing missing data

# Generate a list of months within the specified date range
def generate_month_range(start_date, end_date):
    months = []
    current_date = start_date
    while current_date <= end_date:
        months.append(current_date)
        # Move to the next month by adjusting the current date
        next_month = current_date.replace(day=28) + datetime.timedelta(days=4)
        current_date = next_month.replace(day=1)
    return months

# Fetch weather data for a specific month and parse it using the WeatherScraper
def fetch_weather_data_for_month(month_date):
    year = month_date.year
    month = month_date.month
    month_str = str(month).zfill(2)
    year_str = str(year)
    # Construct the URL for the weather data for the given year and month
    url = f"http://climate.weather.gc.ca/climate_data/daily_data_e.html?StationID=27174&timeframe=2&StartYear=1840&EndYear={year_str}&Day=1&Year={year_str}&Month={month_str}#"

    # Initialize the custom parser and fetch the HTML content from the URL
    myparser = WeatherScraper(year, month)

    with urllib.request.urlopen(url) as response:
        html = response.read().decode("utf-8")
    # Feed the HTML content to the parser for processing
    myparser.feed(html)

    # Concatenate the captions into a single string
    full_caption = ' '.join(myparser.caption)
    month_key = f"{year_str}-{month_str}"

    # Store the parsed weather data in the global dictionary
    all_weather_data[month_key] = {
        "caption": full_caption,
        "weather": myparser.weather
    }

# Manage the threading process to fetch weather data for multiple months concurrently
def threaded_weather_scraping(start_date, end_date):
    global all_weather_data
    # Generate the list of months within the date range and reverse the order
    months_in_range = generate_month_range(start_date, end_date)
    months_in_range.reverse()

    threads = []  # List to hold thread references

    # For each month in the date range, start a new thread to fetch weather data
    for month_date in months_in_range:
        thread = threading.Thread(target=fetch_weather_data_for_month, args=(month_date,))
        threads.append(thread)
        thread.start()  # Start the thread

    # Wait for all threads to finish by joining them
    for thread in threads:
        thread.join()

# Input: Specify the start and end dates for the data range
start_date = datetime.datetime(1996, 1, 1)
end_date = datetime.datetime(1997, 1, 31)

# Global dictionary to store all weather data for the date range
all_weather_data = {}

# Start the scraping process with threading
threaded_weather_scraping(start_date, end_date)

# Print the weather data for each month in the specified range
for month_key, month_data in all_weather_data.items():
    print(f"Weather data for {month_key} (Caption: {month_data['caption']}):")
    # Print the weather data for each date in the month
    for date, daily_temps in month_data["weather"].items():
        print(f"  Date: {date}, Max Temp: {daily_temps['Max']}, Min Temp: {daily_temps['Min']}, Mean Temp: {daily_temps['Mean']}")
