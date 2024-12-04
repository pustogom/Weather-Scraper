"""
Description: This module provides functions for querying weather data from an SQLite 
             database, sorting the results by the sample date in descending order, 
             and exporting the data to a CSV file. The query fetches all records from 
             the 'weather_data' table, which include details like the sample date, 
             location, and temperature measurements (min, max, and average). The sorted 
             results are then written to a CSV file with headers for each field.
Author: Angelo Marcial + Mischa Pustogorodsky
"""

import sqlite3
import csv

def query_weather():
    """
    Query the weather database and export the weather data to a CSV file.

    This function connects to the 'weather_data.db' SQLite database, retrieves all 
    weather data records from the 'weather_data' table, sorts them by the 'sample_date' 
    in descending order, and then exports the sorted data to a CSV file.
    """
    connection = sqlite3.connect('weather_data.db')
    cursor = connection.cursor()

    # Query the database
    query = "SELECT * FROM weather_data;"
    cursor.execute(query)

    # Fetch all rows from the query
    rows = cursor.fetchall()

    # Sort rows by 'sample_date' (index 1) in reverse order (descending)
    sorted_rows = sort_by_sample_date(rows)

    # Export the sorted results to a CSV file
    export_to_csv(sorted_rows)

    # Close the database connection
    connection.close()

def sort_by_sample_date(rows):
    """
    Sort the rows by the 'sample_date' column (index 1) in descending order.

    Args:
        rows (list): A list of tuples representing rows from the database query.

    Returns:
        list: A list of sorted rows based on 'sample_date' in descending order.
    
    The function uses a bubble sort algorithm to compare the 'sample_date' field
    (assumed to be at index 1 of each tuple) and orders the rows accordingly.
    """
    # Manual sorting (bubble sort)
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            if rows[i][1] < rows[j][1]:  # Compare 'sample_date' (index 1)
                rows[i], rows[j] = rows[j], rows[i]  # Swap rows if out of order
    return rows

def export_to_csv(data, filename="weather_data.csv"):
    """
    Export the given data to a CSV file.

    Args:
        data (list): A list of rows (tuples) to write to the CSV file.
        filename (str): The name of the CSV file to write the data to (default: "weather_data.csv").

    This function writes the data to a CSV file, with headers for each column:
    'id', 'sample_date', 'location', 'min_temp', 'max_temp', 'avg_temp'.
    """
    with open(filename, 'w', newline='') as csvfile:
        csv_writer = csv.writer(csvfile)
        csv_writer.writerow(['id', 'sample_date', 'location', 'min_temp', 
                             'max_temp', 'avg_temp'])  # Write headers
        for row in data:
            csv_writer.writerow(row)  # Write data rows

    print(f"Data has been exported to {filename}")
