from weather_processor import WeatherProcessor  # Adjust this path if necessary
from plot_operations import PlotOperations
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.app import App
from kivy.uix.textinput import TextInput

class WeatherApp(App):
    def build(self):
        self.processor = WeatherProcessor()
        self.plot_ops = PlotOperations(csv_filename="weather_data.csv")  # Create a PlotOperations instance
        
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
        """Display popup to get start and end year for boxplot"""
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
        """Generate a boxplot using the input years"""
        try:
            start_year = int(self.start_year_input.text)
            end_year = int(self.end_year_input.text)
            self.plot_ops.plot_boxplot(start_year, end_year)
        except ValueError:
            print("Invalid input. Please enter valid years.")
    
    def show_lineplot_input_popup(self, instance):
        """Display popup to get year and month for lineplot"""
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
        """Generate a lineplot using the input year and month"""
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
        self.processor.scrape_weather_data_full()

    def show_date_input_popup(self, instance):
        # Code for date input popup goes here
        pass

    def exit_app(self, instance):
        App.get_running_app().stop()

if __name__ == "__main__":
    app = WeatherApp()
    app.run()
