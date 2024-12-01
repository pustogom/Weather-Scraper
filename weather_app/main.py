from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from weather_processor import WeatherProcessor

class WeatherApp(App):
    def build(self):
        self.processor = WeatherProcessor()  # Keep one instance for efficiency
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

        label = Label(text="Choose an option:", font_size=24)
        layout.add_widget(label)

        # Create buttons and bind them to class methods
        buttons = [
            ("Scrape Full Dataset", self.scrape_weather_data_full),
            ("Scrape Custom Date Range", self.scrape_weather_data_custom),
            ("Generate Plots", self.run_plotting),
            ("Exit", self.exit_app)
        ]

        for btn_text, btn_action in buttons:
            button = Button(text=btn_text, size_hint=(1, 0.2))
            button.bind(on_press=btn_action)
            layout.add_widget(button)

        return layout

    def scrape_weather_data_full(self, instance):
        self.processor.scrape_weather_data_full()  # Use the pre-initialized instance

    def scrape_weather_data_custom(self, instance):
        self.processor.scrape_weather_data_custom()

    def run_plotting(self, instance):
        self.processor.run_plotting()

    def exit_app(self, instance):
        App.get_running_app().stop()

if __name__ == "__main__":
    WeatherApp().run()
