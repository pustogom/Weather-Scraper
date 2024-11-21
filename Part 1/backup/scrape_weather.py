from html.parser import HTMLParser
import urllib.request
import datetime

class WeatherScraper(HTMLParser):
    def __init__(self, year, month):
        super().__init__()
        self.in_row = False  # Flag to track if we're within a row
        self.weather = {}  # Dictionary to store the weather data
        self.current_row = []  # List to store current row data
        self.year = year
        self.month = month
        self.caption = []  # Store the caption text as a list
        self.seen_captions = set()  # Set to track seen parts of the caption

    def handle_starttag(self, tag, attrs):
        if tag == 'tr':  # Start of a new row
            self.in_row = True
            self.current_row = []  # Reset for new row
        elif tag == 'caption':  # Start of the caption tag
            self.is_caption = True  # Flag to capture caption text

    def handle_endtag(self, tag):
        if tag == 'tr' and self.in_row:
            if len(self.current_row) >= 4:  # We expect at least 4 cells per row (date, max, min, mean)
                day = self.current_row[0]

                # Skip rows where the day value is not a valid numeric day
                if not day.isdigit():
                    self.in_row = False  # End the current row processing
                    return

                max_temp = self.current_row[1]
                min_temp = self.current_row[2]
                mean_temp = self.current_row[3]

                # Replace "LegendM" with "M" and ensure temperatures are valid
                max_temp = self.replace_legend_m(max_temp)
                min_temp = self.replace_legend_m(min_temp)
                mean_temp = self.replace_legend_m(mean_temp)

                # Check if the temperatures are valid numbers or 'M'
                if self.is_valid_temp(max_temp) and self.is_valid_temp(min_temp) and self.is_valid_temp(mean_temp):
                    # Create full date in YYYY-MM-DD format
                    full_date = f"{self.year}-{str(self.month).zfill(2)}-{day.zfill(2)}"
                    # Store the data in the dictionary with the date as the key
                    daily_temps = {"Max": max_temp, "Min": min_temp, "Mean": mean_temp}
                    self.weather[full_date] = daily_temps

            self.in_row = False
        elif tag == 'caption':  # End of the caption tag
            self.is_caption = False  # End the caption text capture

    def handle_data(self, data):
        if self.in_row:
            data = data.strip()  # Clean up the data
            if data:  # Avoid adding empty data
                self.current_row.append(data)
        if hasattr(self, 'is_caption') and self.is_caption:
            caption_text = data.strip()
            if caption_text and caption_text not in self.seen_captions:  # Ensure no duplicates
                self.caption.append(caption_text)  # Append caption text to list
                self.seen_captions.add(caption_text)  # Track it in the set

    def replace_legend_m(self, value):
        """Helper function to replace 'LegendM' with 'M'"""
        return "M" if value == "LegendM" else value

    def is_valid_temp(self, value):
        """Helper function to check if the temperature value is valid (numeric or 'M')"""
        try:
            float(value)  # Attempt to convert to float
            return True
        except ValueError:
            return value == "M"  # Accept "M" as valid

# Function to generate the list of months between two dates
def generate_month_range(start_date, end_date):
    months = []
    current_date = start_date
    while current_date <= end_date:
        months.append(current_date)
        # Move to the next month
        next_month = current_date.replace(day=28) + datetime.timedelta(days=4)
        current_date = next_month.replace(day=1)
    return months

# Input: Set the start and end dates for the range
start_date = datetime.datetime(1996, 1, 1)  # Example: May 2023
end_date = datetime.datetime(1997, 1, 31)  # Example: March 2024

# Prepare a dictionary to store all the data for the date range
all_weather_data = {}

# Loop over the months in the date range
months_in_range = generate_month_range(start_date, end_date)

# Sort the months in reverse order (most recent first)
months_in_range.reverse()

for month_date in months_in_range:
    year = month_date.year
    month = month_date.month

    # Convert the month to string, padding with zero if needed
    month_str = str(month).zfill(2)
    year_str = str(year)

    # Create the URL dynamically using the calculated year and month
    url = f"http://climate.weather.gc.ca/climate_data/daily_data_e.html?StationID=27174&timeframe=2&StartYear=1840&EndYear={year_str}&Day=1&Year={year_str}&Month={month_str}#"

    # Instantiate the parser for the current year and month
    myparser = WeatherScraper(year, month)

    # Fetch the webpage content
    with urllib.request.urlopen(url) as response:
        html = response.read().decode("utf-8")  # Decode HTML content

    # Feed the HTML to the parser
    myparser.feed(html)

    # Combine the caption parts into a single string
    full_caption = ' '.join(myparser.caption)

    # Store the weather data for this month in the all_weather_data dictionary
    month_key = f"{year_str}-{month_str}"
    all_weather_data[month_key] = {
        "caption": full_caption,
        "weather": myparser.weather
    }

# Print out the weather data for the specified date range, preceded by the caption
for month_key, month_data in all_weather_data.items():
    print(f"Weather data for {month_key} (Caption: {month_data['caption']}):")
    for date, daily_temps in month_data["weather"].items():
        print(f"  Date: {date}, Max Temp: {daily_temps['Max']}, Min Temp: {daily_temps['Min']}, Mean Temp: {daily_temps['Mean']}")
