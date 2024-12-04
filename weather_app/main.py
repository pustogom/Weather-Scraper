"""
Description: This module defines the WeatherApp class for a Kivy-based weather 
             application that allows users to scrape weather data, generate 
             plots (boxplot and line plot), and interact with input popups 
             for selecting parameters like date range and specific months.
Author: Angelo Marcial + Mischa Pustogorodsky
"""

# Third-party imports
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.app import App
from kivy.uix.textinput import TextInput

# First-party imports
from weather_processor import WeatherProcessor  # Adjust this path if necessary
from plot_operations import PlotOperations

class WeatherApp(App):
    """
    The WeatherApp class defines the main application for interacting with 
    weather data. It provides options for scraping data, generating boxplots, 
    and line plots for specified date ranges or months using Kivy widgets.
    """

    def __init__(self, **kwargs):
        """
        Initialize the WeatherApp instance and its attributes.
        """
        super().__init__(**kwargs)
        self.processor = WeatherProcessor()  # Initialize WeatherProcessor instance
        self.plot_ops = PlotOperations(csv_filename="weather_data.csv")
        self.start_year_input = None
        self.end_year_input = None
        self.year_input = None
        self.month_input = None

    def build(self):
        """
        Build the user interface with buttons for different functionalities, 
        including weather data scraping and plot generation. This method sets 
        up the layout, labels, and buttons for user interaction.
        """
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

        label = Label(text="Choose an option:", font_size=24)
        layout.add_widget(label)

        buttons = [
            ("Scrape Full Dataset", self.scrape_weather_data_full),
            ("Scrape Custom Date Range", self.show_date_input_popup),
            ("Generate Boxplot for Range of Years", self.show_boxplot_input_popup),
            ("Generate Lineplot for Month and Year", self.show_lineplot_input_popup),
            ("Exit", self.exit_app),
        ]

        for btn_text, btn_action in buttons:
            button = Button(text=btn_text, size_hint=(1, 0.2))
            button.bind(on_press=btn_action)
            layout.add_widget(button)

        return layout

    def show_boxplot_input_popup(self, instance):
        """
        Display a popup that allows the user to enter a start and end year 
        for generating a boxplot.
        """
        boxplot_popup = BoxLayout(orientation='vertical', padding=10, spacing=10)
        boxplot_popup.add_widget(Label(text="Enter start and end year for the boxplot:"))

        self.start_year_input = TextInput(hint_text="Start Year", multiline=False)
        self.end_year_input = TextInput(hint_text="End Year", multiline=False)

        boxplot_popup.add_widget(self.start_year_input)
        boxplot_popup.add_widget(self.end_year_input)

        submit_button = Button(text="Generate Boxplot")
        submit_button.bind(on_press=self.generate_boxplot)
        boxplot_popup.add_widget(submit_button)

        popup = Popup(title="Boxplot Input", content=boxplot_popup, size_hint=(0.6, 0.4))
        popup.open()

    def generate_boxplot(self, instance):
        """
        Generate a boxplot using the start and end year input by the user.
        """
        try:
            start_year = int(self.start_year_input.text)
            end_year = int(self.end_year_input.text)
            self.plot_ops.plot_boxplot(start_year, end_year)
        except ValueError:
            print("Invalid input. Please enter valid years.")

    def show_lineplot_input_popup(self, instance):
        """
        Display a popup that allows the user to enter a year and month 
        for generating a lineplot.
        """
        lineplot_popup = BoxLayout(orientation='vertical', padding=10, spacing=10)
        lineplot_popup.add_widget(Label(text="Enter year and month for the line plot:"))

        self.year_input = TextInput(hint_text="Year", multiline=False)
        self.month_input = TextInput(hint_text="Month (1-12)", multiline=False)

        lineplot_popup.add_widget(self.year_input)
        lineplot_popup.add_widget(self.month_input)

        submit_button = Button(text="Generate Lineplot")
        submit_button.bind(on_press=self.generate_lineplot)
        lineplot_popup.add_widget(submit_button)

        popup = Popup(title="Lineplot Input", content=lineplot_popup, size_hint=(0.6, 0.4))
        popup.open()

    def generate_lineplot(self, instance):
        """
        Generate a lineplot using the year and month input by the user.
        """
        try:
            year = int(self.year_input.text)
            month = int(self.month_input.text)
            if 1 <= month <= 12:
                self.plot_ops.plot_lineplot(year, month)
            else:
                print("Invalid month. Please enter a value between 1 and 12.")
        except ValueError:
            print("Invalid input. Please enter valid numeric values for year and month.")

    def scrape_weather_data_full(self, instance):
        """
        Scrape the full weather dataset by invoking the method in the 
        WeatherProcessor class.
        """
        self.processor.scrape_weather_data_full()

    def show_date_input_popup(self, instance):
        """
        Show a popup to enter a custom date range for weather data scraping.
        """
        self.processor.scrape_weather_data_custom()
        pass

    def exit_app(self, instance):
        """
        Stop the app when the user chooses to exit.
        """
        App.get_running_app().stop()

if __name__ == "__main__":
    """
    Create and run the WeatherApp instance.
    """
    app = WeatherApp()
    app.run()
