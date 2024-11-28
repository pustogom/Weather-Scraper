import sqlite3
import csv

def query_weather():
    """Query the database and export the weather data to a CSV file."""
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
    """Sort the rows by 'sample_date' column (index 1) in descending order."""
    # Manual sorting (bubble sort)
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            if rows[i][1] < rows[j][1]:  # Compare 'sample_date' (index 1)
                rows[i], rows[j] = rows[j], rows[i]  # Swap rows if out of order
    return rows

def export_to_csv(data, filename="weather_data.csv"):
    """Export the fetched data to a CSV file."""
    with open(filename, 'w', newline='') as csvfile:
        csv_writer = csv.writer(csvfile)
        csv_writer.writerow(['id', 'sample_date', 'location', 'min_temp', 'max_temp', 'avg_temp'])  # Write headers
        for row in data:
            csv_writer.writerow(row)  # Write data rows

    print(f"Data has been exported to {filename}")
