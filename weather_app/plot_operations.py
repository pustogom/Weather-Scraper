import matplotlib.pyplot as plt
from db_operations import DBOperations

class PlotOperations:
    def __init__(self):
        self.db_ops = DBOperations()  

    def plot_boxplot(self, start_year, end_year):
        """Create a boxplot for mean temperatures from start_year to end_year."""
        data = self.db_ops.fetch_data(f"{start_year}-01-01", f"{end_year}-12-31")
        
        # Organize data into a dictionary of lists by month
        weather_data = {month: [] for month in range(1, 13)}
        for record in data:
            date, _, _, avg_temp = record
            month = int(date.split("-")[1])
            if avg_temp is not None:
                weather_data[month].append(avg_temp)

        # Create a boxplot
        plt.figure(figsize=(10, 6))
        plt.boxplot([weather_data[month] for month in range(1, 13)], labels=[str(m) for m in range(1, 13)])
        plt.title(f"Monthly Temperature Distribution: {start_year} to {end_year}")
        plt.xlabel("Month")
        plt.ylabel("Temperature (°C)")
        plt.grid(True)
        plt.show()

    def plot_lineplot(self, year, month):
        """Create a line plot for daily mean temperatures for a specific month and year."""
        start_date = f"{year}-{month:02d}-01"
        end_date = f"{year}-{month:02d}-31"  # Includes up to the last possible day
        data = self.db_ops.fetch_data(start_date, end_date)
        
        # Extract days and temperatures
        days = []
        temps = []
        for record in data:
            date, _, _, avg_temp = record
            day = int(date.split("-")[2])
            if avg_temp is not None:
                days.append(day)
                temps.append(avg_temp)

        if not days:
            print(f"No data available for {year}-{month}.")
            return

        # Create a line plot
        plt.figure(figsize=(10, 6))
        plt.plot(days, temps, marker='o')
        plt.title(f"Mean Daily Temperatures: {year}-{month:02d}")
        plt.xlabel("Day of Month")
        plt.ylabel("Temperature (Celsius)")
        plt.grid(True)
        plt.show()
