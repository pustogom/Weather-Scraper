from html.parser import HTMLParser
import urllib.request
import datetime
import threading

class WeatherHTMLParser(HTMLParser):
    def __init__(self, year, month):
        super().__init__()
        self.in_row = False  # Flag to track if we're within a row
        self.weather = {}  # Dictionary to store the weather data
        self.current_row = []  # List to store current row data
        self.year = year
        self.month = month
        self.last_caption_date = None  # To store the last date found in the caption
        self.duplicate_found = False  # Flag to track if a duplicate date is found

    def handle_starttag(self, tag, attrs):
        if tag == 'tr':  # Start of a new row
            self.in_row = True
            self.current_row = []  # Reset for new row
        elif tag == 'caption':  # If we encounter a caption tag
            # Search for the date in the caption text
            for attr, value in attrs:
                if attr == 'title':  # The date might be in the 'title' attribute
                    caption_date = value.strip()
                    if caption_date == self.last_caption_date:
                        self.duplicate_found = True
                        self.close()  # Stop parsing further data if duplicate is found
                        return
                    self.last_caption_date = caption_date

    def handle_endtag(self, tag):
        if tag == 'tr' and self.in_row:
            if len(self.current_row) >= 4:  # We expect at least 4 cells per row (date, max, min, mean)
                day = self.current_row[0]
                max_temp = self.current_row[1]
                min_temp = self.current_row[2]
                mean_temp = self.current_row[3]

                # Ignore rows with 'Sum', 'Avg', or 'Xtrm' in the day column
                if any(term in day for term in ["Sum", "Avg", "Xtrm"]):
                    self.in_row = False
                    return

                max_temp = self.replace_legend_m(max_temp)
                min_temp = self.replace_legend_m(min_temp)
                mean_temp = self.replace_legend_m(mean_temp)

                # Check if the temperatures are valid numbers or 'M'
                if self.is_valid_temp(max_temp) and self.is_valid_temp(min_temp) and self.is_valid_temp(mean_temp):
                    # Create full date in YYYY-MM-DD format
                    full_date = f"{self.year}-{str(self.month).zfill(2)}-{day.zfill(2)}"
                    # Store the data in the dictionary with the date as the key under "daily_temps"
                    daily_temps = {"Max": max_temp, "Min": min_temp, "Mean": mean_temp}
                    self.weather[full_date] = daily_temps

            self.in_row = False

    def handle_data(self, data):
        if self.in_row:
            data = data.strip()  # Clean up the data
            if data:  # Avoid adding empty data
                self.current_row.append(data)

    def replace_legend_m(self, value):
        """Helper function to replace 'LegendM' with 'M'"""
        return "M" if value == "LegendM" else value

    def is_valid_temp(self, value):
        """Helper function to check if the temperature value is valid (numeric or 'M')"""
        try:
            # Attempt to convert to float (ignores "LegendM" and non-numeric data)
            float(value)
            return True
        except ValueError:
            return value == "M"  # Accept "M" as valid

# Get the current date
today = datetime.datetime.today()

# Prepare a dictionary to store all the data from October 1996 onward
all_weather_data = {}

def fetch_weather_for_month(year, month):
    """Fetch weather data for a specific year and month"""
    month_str = str(month).zfill(2)
    year_str = str(year)

    # Create the URL dynamically using the calculated year and month
    url = f"http://climate.weather.gc.ca/climate_data/daily_data_e.html?StationID=27174&timeframe=2&StartYear=1840&EndYear={year_str}&Day=1&Year={year_str}&Month={month_str}#"

    # Instantiate the parser for the current year and month
    myparser = WeatherHTMLParser(year, month)

    # Fetch the webpage content
    with urllib.request.urlopen(url) as response:
        html = response.read().decode("utf-8")  # Decode HTML content

    # Feed the HTML to the parser
    myparser.feed(html)

    # If a duplicate is found, stop processing and return
    if myparser.duplicate_found:
        print(f"Duplicate date found for {year}-{month_str}, stopping the scraping.")
        return False  # Return False to indicate scraping should stop

    # Store the weather data for this month in the all_weather_data dictionary under "weather"
    month_key = f"{year_str}-{month_str}"
    all_weather_data[month_key] = {"weather": myparser.weather}
    return True  # Continue scraping if no duplicate was found

# Start from October 1996 and loop until the current month
start_year = 1996
start_month = 10  # October 1996
end_year = today.year
end_month = today.month

# Loop through all months from October 1996 to the current month
threads = []
for year in range(start_year, end_year + 1):
    for month in range(1, 13):
        # Stop at the current month
        if year == end_year and month > end_month:
            break

        # Start a new thread to fetch the weather for the current month
        t = threading.Thread(target=fetch_weather_for_month, args=(year, month))
        threads.append(t)
        t.start()

# Wait for all threads to finish and handle early termination
for t in threads:
    t.join()

# Print out the weather data for all months, from newest to oldest
for month_key in sorted(all_weather_data.keys(), reverse=True):  # Sort the keys in reverse chronological order
    month_data = all_weather_data[month_key]
    print(f"Weather data for {month_key}:")
    for date, daily_temps in month_data["weather"].items():
        print(f"  Date: {date}, Max Temp: {daily_temps['Max']}, Min Temp: {daily_temps['Min']}, Mean Temp: {daily_temps['Mean']}")

#I'm making a note to make a point