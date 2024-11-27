import sqlite3
import csv

# Connect to the database
connection = sqlite3.connect('weather_data.db')
cursor = connection.cursor()

# Query the database
query = "SELECT * FROM weather_data;"
cursor.execute(query)

# Fetch all rows from the query
rows = cursor.fetchall()

# Sort rows by the 'sample_date' column in reverse chronological order
# Assuming the 'sample_date' is the second column (index 1)
sorted_rows = []

# Manually extract the 'sample_date' column and sort using the built-in sorted function
for row in rows:
    sorted_rows.append(row)

# Sort the rows by 'sample_date' column in reverse order (descending)
for i in range(len(sorted_rows)):
    for j in range(i + 1, len(sorted_rows)):
        # Compare the 'sample_date' field (index 1) for sorting in descending order
        if sorted_rows[i][1] < sorted_rows[j][1]:  # Swap if out of order
            sorted_rows[i], sorted_rows[j] = sorted_rows[j], sorted_rows[i]

# Optionally, print the sorted results
for row in sorted_rows:
    print(row)

# Export the sorted results to a CSV file
def export_to_csv(data, filename="weather_data.csv"):
    """Export the fetched data to a CSV file."""
    with open(filename, 'w', newline='') as csvfile:
        csv_writer = csv.writer(csvfile)
        csv_writer.writerow(['id', 'sample_date', 'location', 'min_temp', 'max_temp', 'avg_temp'])  # Write headers
        for row in data:
            csv_writer.writerow(row)  # Write data rows

    print(f"Data has been exported to {filename}")

# Call the export function with sorted data
export_to_csv(sorted_rows)

# Close the database connection
connection.close()
