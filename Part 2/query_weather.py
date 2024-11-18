import sqlite3

# Connect to the database
connection = sqlite3.connect('weather_data.db')
cursor = connection.cursor()

# Query the database
query = "SELECT * FROM weather_data;"
cursor.execute(query)

# Fetch and display results
rows = cursor.fetchall()
for row in rows:
    print(row)

# Close the connection
connection.close()
