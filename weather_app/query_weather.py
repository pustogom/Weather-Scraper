import sqlite3

def query_weather(db_name='weather_data.db'):
    """Query the database and display all weather data."""
    try:
        # Connect to the database
        connection = sqlite3.connect(db_name)
        cursor = connection.cursor()

        # Query the database
        query = "SELECT * FROM weather_data ORDER BY sample_date DESC;"
        cursor.execute(query)

        # Fetch and display results
        rows = cursor.fetchall()
        if rows:
            for row in rows:
                print(row)
        else:
            print("No weather data found in the database.")

    except sqlite3.Error as e:
        print(f"Database error: {e}")
    finally:
        # Close the connection
        if connection:
            connection.close()

# Call the function to test
if __name__ == "__main__":
    query_weather()
