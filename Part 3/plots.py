from plot_operations import PlotOperations

def main():
    plot_ops = PlotOperations(csv_filename="weather_data.csv")
    while True:
        print("\nChoose an option:")
        print("1. Generate a boxplot for a range of years")
        print("2. Generate a line plot for a specific month and year")
        print("3. Exit")
        choice = input("Enter your choice (1, 2, or 3): ")

        if choice == "1":
            try:
                start_year = int(input("Enter the start year (ex. 2020): "))
                end_year = int(input("Enter the end year (ex. 2024): "))
                plot_ops.plot_boxplot(start_year, end_year)
            except ValueError:
                print("Invalid input. Please enter valid years.")
        elif choice == "2":
            try:
                year = int(input("Enter the year (ex. 2024): "))
                month = int(input("Enter the month (1-12): "))
                if 1 <= month <= 12:
                    plot_ops.plot_lineplot(year, month)
                else:
                    print("Invalid month. Please enter a value between 1 and 12.")
            except ValueError:
                print("Invalid input. Please enter valid numeric values for year and month.")
        elif choice == "3":
            print("Exiting the program.")
            break
        else:
            print("Invalid choice. Please choose 1, 2, or 3.")

if __name__ == "__main__":
    main()
