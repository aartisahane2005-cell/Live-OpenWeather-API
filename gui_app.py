import tkinter as tk
from tkinter import ttk, messagebox
from weather_api import get_current_weather, get_forecast, WeatherAPIError

class WeatherGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Weather App")
        self.geometry("400x500")
        self.resizable(False, False)
        self._build_widgets()

    def _build_widgets(self):
        # City input
        frm = ttk.Frame(self, padding=10)
        frm.pack(fill="x")
        ttk.Label(frm, text="City:").grid(row=0, column=0, sticky="w")
        self.city_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.city_var, width=30).grid(row=0, column=1, sticky="w")
        # Unit toggle
        self.unit_var = tk.StringVar(value="metric")
        ttk.Radiobutton(frm, text="°C", variable=self.unit_var, value="metric").grid(row=1, column=0, sticky="w")
        ttk.Radiobutton(frm, text="°F", variable=self.unit_var, value="imperial").grid(row=1, column=1, sticky="w")
        # Fetch button
        ttk.Button(frm, text="Get Weather", command=self.fetch_weather).grid(row=2, column=0, columnspan=2, pady=5)
        # Separator
        ttk.Separator(self, orient="horizontal").pack(fill="x", pady=5)
        # Output area
        self.output = tk.Text(self, height=20, wrap="word", state="disabled")
        self.output.pack(fill="both", expand=True, padx=10, pady=5)

    def _append_output(self, text: str):
        self.output.configure(state="normal")
        self.output.insert(tk.END, text + "\n")
        self.output.configure(state="disabled")
        self.output.see(tk.END)

    def fetch_weather(self):
        city = self.city_var.get().strip()
        if not city:
            messagebox.showerror("Input error", "Please enter a city name.")
            return
        units = self.unit_var.get()
        try:
            cur = get_current_weather(city, units=units)
            forecast = get_forecast(city, units=units, days=3)
        except WeatherAPIError as e:
            messagebox.showerror("API error", str(e))
            return
        # Clear previous output
        self.output.configure(state="normal")
        self.output.delete(1.0, tk.END)
        self.output.configure(state="disabled")
        # Show current weather
        unit_sym = "C" if units == "metric" else "F"
        self._append_output(f"Current weather for {cur['city']}:")
        self._append_output(f"  Temperature: {cur['temperature']}°{unit_sym} (feels like {cur['feels_like']}°{unit_sym})")
        self._append_output(f"  Humidity: {cur['humidity']}%")
        self._append_output(f"  Condition: {cur['condition']} ({cur['description']})")
        self._append_output(f"  Wind speed: {cur['wind_speed']} m/s")
        # Forecast
        self._append_output("\nForecast (next days):")
        for day in forecast:
            avg = f"{day['temp_avg']:.1f}" if day['temp_avg'] is not None else "N/A"
            self._append_output(f"  {day['date']}: {avg}°{unit_sym}, {day['description']}")

if __name__ == "__main__":
    app = WeatherGUI()
    app.mainloop()
