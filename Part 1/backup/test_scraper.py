from html.parser import HTMLParser
import urllib.request

class WeatherHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_row = False  # Flag to track if we're within a row
        self.temperatures = []  # List to store the extracted data (date and temperatures)
        self.current_row = []  # List to store current row data

    def handle_starttag(self, tag, attrs):
        if tag == 'tr':  # Start of a new row
            self.in_row = True
            self.current_row = []  # Reset for new row

    def handle_endtag(self, tag):
        if tag == 'tr' and self.in_row:
            if len(self.current_row) >= 4:  # We expect at least 4 cells per row (date, max, min, mean)
                # Extract and store the relevant data
                day = self.current_row[0]
                max_temp = self.current_row[1]
                min_temp = self.current_row[2]
                mean_temp = self.current_row[3]
                
                # Append to the list of temperatures if valid
                self.temperatures.append((day, max_temp, min_temp, mean_temp))
            self.in_row = False

    def handle_data(self, data):
        if self.in_row:
            data = data.strip()  # Clean up the data
            if data:  # Avoid adding empty data
                self.current_row.append(data)

# Instantiate the parser
myparser = WeatherHTMLParser()

# Fetch webpage content
url = "http://climate.weather.gc.ca/climate_data/daily_data_e.html?StationID=27174&timeframe=2&StartYear=1840&EndYear=2018&Day=1&Year=2018&Month=5#"
with urllib.request.urlopen(url) as response:
    html = response.read().decode("utf-8")  # Decode HTML content

# Feed the HTML to the parser
myparser.feed(html)

# Print out the collected date and temperatures
for day, max_temp, min_temp, mean_temp in myparser.temperatures:
    print(f"Date: {day}, Max Temp: {max_temp}, Min Temp: {min_temp}, Mean Temp: {mean_temp}")
