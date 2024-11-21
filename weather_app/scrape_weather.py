# Import necessary libraries for HTML parsing, web requests, datetime, threading, and database
from html.parser import HTMLParser
import urllib.request
import datetime
import threading
from db_operations import DBOperations  # Import the DBOperations class

class WeatherScraper(HTMLParser):
    def __init__(self, year, month):
        super().__init__()
        self.in_row = False
        self.weather = {}
        self.current_row = []
        self.year = year
        self.month = month
        self.caption = []
        self.seen_captions = set()
        self.is_caption = False
        self.ignore = False  # Track whether to ignore this caption's table

    def handle_starttag(self, tag, attrs):
        if tag == 'tr':
            self.in_row = True
            self.current_row = []
        elif tag == 'caption':
            self.is_caption = True

    def handle_endtag(self, tag):
        if tag == 'tr' and self.in_row:
            if self.ignore:
                self.in_row = False
                return

            if len(self.current_row) >= 4:
                day = self.current_row[0]

                if not day.isdigit():
                    self.in_row = False
                    return

                max_temp = self.replace_legend_m(self.current_row[1])
                min_temp = self.replace_legend_m(self.current_row[2])
                mean_temp = self.replace_legend_m(self.current_row[3])

                if self.is_valid_temp(max_temp) and self.is_valid_temp(min_temp) and self.is_valid_temp(mean_temp):
                    full_date = f"{self.year}-{str(self.month).zfill(2)}-{day.zfill(2)}"
                    daily_temps = {"Max": max_temp, "Min": min_temp, "Mean": mean_temp}
                    self.weather[full_date] = daily_temps

            self.in_row = False
        elif tag == 'caption':
            self.is_caption = False
            caption_text = ''.join(self.caption).strip()

            # Check for duplicate captions
            if caption_text in self.seen_captions:
                self.ignore = True
            else:
                self.seen_captions.add(caption_text)
                self.ignore = False  # Ensure this table is processed if it's not a duplicate

            self.caption = []

    def handle_data(self, data):
        if self.is_caption:
            caption_text = data.strip()
            if caption_text:
                self.caption.append(caption_text)
        if self.in_row:
            data = data.strip()
            if data:
                self.current_row.append(data)

    def replace_legend_m(self, value):
        return "M" if value == "LegendM" else value

    def is_valid_temp(self, value):
        try:
            float(value)
            return True
        except ValueError:
            return value == "M"

def generate_month_range(start_date, end_date):
    months = []
    current_date = start_date
    while current_date >= end_date:
        months.append(current_date)
        previous_month = current_date.replace(day=1) - datetime.timedelta(days=1)
        current_date = previous_month
    return months

# Add a threading lock to ensure thread-safe database writes
db_lock = threading.Lock()

def fetch_weather_data_for_month(month_date):
    year = month_date.year
    month = month_date.month
    month_str = str(month).zfill(2)
    year_str = str(year)
    url = f"http://climate.weather.gc.ca/climate_data/daily_data_e.html?StationID=27174&timeframe=2&StartYear=1840&EndYear={year_str}&Day=1&Year={year_str}&Month={month_str}#"

    myparser = WeatherScraper(year, month)

    with urllib.request.urlopen(url) as response:
        html = response.read().decode("utf-8")
    myparser.feed(html)

    full_caption = ' '.join(myparser.caption)
    month_key = f"{year_str}-{month_str}"

    if not myparser.ignore:
        # Save data to all_weather_data
        all_weather_data[month_key] = {
            "caption": full_caption,
            "weather": myparser.weather
        }

        # Use the lock to ensure thread-safe writes
        with db_lock:
            db_ops.save_data(myparser.weather, location="Winnipeg")

def threaded_weather_scraping(start_date, end_date):
    global all_weather_data
    months_in_range = generate_month_range(start_date, end_date)

    threads = []

    for month_date in months_in_range:
        thread = threading.Thread(target=fetch_weather_data_for_month, args=(month_date,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()


# Automatically calculate the date range
current_date = datetime.datetime.now()  # Current day
start_date = current_date
end_date = datetime.datetime(1996, 10, 1)  # October 1996

all_weather_data = {}

# Initialize the database operations
db_ops = DBOperations()

# Start threaded weather scraping
threaded_weather_scraping(start_date, end_date)

# Print out the weather data
for month_key, month_data in sorted(all_weather_data.items(), reverse=True):
    print(f"Weather data for {month_key} (Caption: {month_data['caption']}):")
    for date, daily_temps in sorted(month_data["weather"].items(), reverse=True):
        print(f"  Date: {date}, Max Temp: {daily_temps['Max']}, Min Temp: {daily_temps['Min']}, Mean Temp: {daily_temps['Mean']}")
