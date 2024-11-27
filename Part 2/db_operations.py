from dbcm import DBCM
import csv

class DBOperations:
    def __init__(self, db_name='weather_data.db'):
        """Initialize the database name and ensure the table exists."""
        self.db_name = db_name
        self.initialize_db()

    def initialize_db(self):
        """Create the table if it doesn't already exist."""
        create_table_query = """
        CREATE TABLE IF NOT EXISTS weather_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sample_date TEXT NOT NULL,
            location TEXT NOT NULL,
            min_temp REAL,
            max_temp REAL,
            avg_temp REAL,
            UNIQUE(sample_date, location)  -- Prevent duplicate entries for the same date/location
        );
        """
        # Execute the query to create the table
        with DBCM(self.db_name) as cursor:
            cursor.execute(create_table_query)

    def save_data(self, data, location="DefaultLocation"):
        """Insert new weather data, avoiding duplicates."""
        insert_query = """
        INSERT OR IGNORE INTO weather_data (sample_date, location, min_temp, max_temp, avg_temp)
        VALUES (?, ?, ?, ?, ?);  -- '?' placeholders are replaced with actual values
        """
        # Iterate through the data dictionary and insert records
        with DBCM(self.db_name) as cursor:
            for date, temps in data.items():
                cursor.execute(insert_query, (
                    date,                # Date of the record
                    location,            # Location (e.g., city name)
                    temps['Min'],        # Minimum temperature
                    temps['Max'],        # Maximum temperature
                    temps['Mean']        # Average temperature
                ))

    def fetch_data(self, start_date=None, end_date=None, location="DefaultLocation", export_csv=False, csv_filename="weather_data.csv"):
        """Retrieve weather data for plotting, optionally filtered by date range and location, and export to CSV."""
        select_query = """
        SELECT sample_date, min_temp, max_temp, avg_temp
        FROM weather_data
        WHERE location = ?  -- Filter by location
        """
        params = [location]  # Default parameter is location

        # Add date range filters if provided
        if start_date and end_date:
            select_query += " AND sample_date BETWEEN ? AND ?"
            params.extend([start_date, end_date])
        elif start_date:
            select_query += " AND sample_date >= ?"
            params.append(start_date)
        elif end_date:
            select_query += " AND sample_date <= ?"
            params.append(end_date)

        # Execute the query and fetch the data
        with DBCM(self.db_name) as cursor:
            cursor.execute(select_query, tuple(params))
            rows = cursor.fetchall()

        # Optionally export the data to CSV
        if export_csv:
            self.export_to_csv(rows, csv_filename)

        return rows

    def export_to_csv(self, data, filename="weather_data.csv"):
        """Export the fetched data to a CSV file."""
        # Write to CSV
        with open(filename, 'w', newline='') as csvfile:
            csv_writer = csv.writer(csvfile)
            csv_writer.writerow(['sample_date', 'min_temp', 'max_temp', 'avg_temp'])  # Write headers
            for row in data:
                csv_writer.writerow(row)  # Write data rows

        print(f"Data has been exported to {filename}")

    def purge_data(self):
        """Delete all records from the table without dropping it and reset the ID sequence."""
        delete_query = "DELETE FROM weather_data;"  # Clear all data
        reset_sequence_query = "DELETE FROM sqlite_sequence WHERE name = 'weather_data';"  # Reset autoincrement counter
        # Execute the delete query
        with DBCM(self.db_name) as cursor:
            cursor.execute(delete_query)
            cursor.execute(reset_sequence_query)
