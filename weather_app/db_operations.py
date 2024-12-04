"""
Description: A class for performing database operations related to weather data, 
             including saving, fetching, purging, and exporting data to 
             CSV files.
Author: Angelo Marcial + Mischa Pustogorodsky
"""

import csv
from dbcm import DBCM


class DBOperations:
    """
    Handles database operations for weather data, including initializing the database, 
    saving data, fetching data with optional filters, exporting to CSV, and purging data.
    """

    def __init__(self, db_name='weather_data.db'):
        """
        Initialize the database name and ensure the weather_data table exists.

        Args:
            db_name (str): The name of the SQLite database file. Defaults to 'weather_data.db'.
        """
        self.db_name = db_name
        self.initialize_db()

    def initialize_db(self):
        """
        Create the weather_data table if it doesn't already exist.
        """
        create_table_query = """
        CREATE TABLE IF NOT EXISTS weather_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sample_date TEXT NOT NULL,
            location TEXT NOT NULL,
            min_temp REAL,
            max_temp REAL,
            avg_temp REAL,
            UNIQUE(sample_date, location)
        );
        """
        with DBCM(self.db_name) as cursor:
            cursor.execute(create_table_query)

    def save_data(self, data, location="DefaultLocation"):
        """
        Insert new weather data, avoiding duplicates.

        Args:
            data (dict): A dictionary of weather data, where keys are dates, and values are 
                         dictionaries with 'Min', 'Max', and 'Mean' temperatures.
            location (str): The location associated with the data. Defaults to "DefaultLocation".
        """
        insert_query = """
        INSERT OR IGNORE INTO weather_data (sample_date, location, min_temp, max_temp, avg_temp)
        VALUES (?, ?, ?, ?, ?);
        """
        with DBCM(self.db_name) as cursor:
            for date, temps in data.items():
                cursor.execute(insert_query, (date, location, temps['Min'], 
                                              temps['Max'], temps['Mean']))

    def fetch_data(self, start_date=None, end_date=None, location="DefaultLocation", 
                   export_csv=False, csv_filename="weather_data.csv"):
        """
        Retrieve weather data for plotting, optionally filtered by date range and location.

        Args:
            start_date (str): The start date for filtering results (inclusive).
            end_date (str): The end date for filtering results (inclusive).
            location (str): The location to filter data by. Defaults to "DefaultLocation".
            export_csv (bool): If True, export the fetched data to a CSV file.
            csv_filename (str): The name of the CSV file for exporting data. Defaults to 
            'weather_data.csv'.

        Returns:
            list: A list of rows containing the fetched weather data.
        """
        select_query = """
        SELECT sample_date, min_temp, max_temp, avg_temp
        FROM weather_data
        WHERE location = ?
        """
        params = [location]

        if start_date:
            select_query += " AND sample_date >= ?"
            params.append(start_date)
        if end_date:
            select_query += " AND sample_date <= ?"
            params.append(end_date)

        with DBCM(self.db_name) as cursor:
            cursor.execute(select_query, tuple(params))
            rows = cursor.fetchall()

        if export_csv:
            self.export_to_csv(rows, csv_filename)

        return rows

    def export_to_csv(self, data, filename="weather_data.csv"):
        """
        Export the fetched data to a CSV file.

        Args:
            data (list): The data to export, formatted as a list of rows.
            filename (str): The name of the CSV file to create. Defaults to 'weather_data.csv'.
        """
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            csv_writer = csv.writer(csvfile)
            csv_writer.writerow(['sample_date', 'min_temp', 'max_temp', 'avg_temp'])
            csv_writer.writerows(data)

        print(f"Data has been exported to {filename}")

    def purge_data(self):
        """
        Delete all records from the table and reset the ID sequence.
        """
        delete_query = "DELETE FROM weather_data;"
        reset_sequence_query = "DELETE FROM sqlite_sequence WHERE name = 'weather_data';"
        with DBCM(self.db_name) as cursor:
            cursor.execute(delete_query)
            cursor.execute(reset_sequence_query)
