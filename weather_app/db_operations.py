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
            UNIQUE(sample_date, location) -- Prevent duplicate entries for the same date/location
        );
        """
        with DBCM(self.db_name) as cursor:
            cursor.execute(create_table_query)

    def purge_data(self):
        """Delete all records from the table without dropping it and reset the ID sequence."""
        delete_query = "DELETE FROM weather_data;"
        reset_sequence_query = "DELETE FROM sqlite_sequence WHERE name = 'weather_data';"

        with DBCM(self.db_name) as cursor:
            cursor.execute(delete_query)
            cursor.execute(reset_sequence_query)

    def save_data(self, data, location="DefaultLocation"):
        """Insert new weather data, avoiding duplicates."""
        insert_query = """
        INSERT OR IGNORE INTO weather_data (sample_date, location, min_temp, max_temp, avg_temp)
        VALUES (?, ?, ?, ?, ?);
        """
        sorted_data = sorted(data.items(), key=lambda x: x[0], reverse=True)  # Sort data by date in descending order

        with DBCM(self.db_name) as cursor:
            for date, temps in sorted_data:
                cursor.execute(insert_query, (
                    date,                # Date of the record
                    location,            # Location (e.g., city name)
                    temps.get('Min'),    # Minimum temperature
                    temps.get('Max'),    # Maximum temperature
                    temps.get('Mean')    # Average temperature
                ))

    def fetch_data(self, start_date=None, end_date=None, location="DefaultLocation"):
        """Retrieve weather data for plotting, optionally filtered by date range and location."""
        select_query = """
        SELECT sample_date, min_temp, max_temp, avg_temp
        FROM weather_data
        WHERE location = ?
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

        # Execute the query and return fetched rows
        with DBCM(self.db_name) as cursor:
            cursor.execute(select_query, tuple(params))
            return cursor.fetchall()

    def purge_data(self):
        """Delete all records from the table without dropping it."""
        delete_query = "DELETE FROM weather_data;"  # Clear all data
        # Execute the delete query
        with DBCM(self.db_name) as cursor:
            cursor.execute(delete_query)
