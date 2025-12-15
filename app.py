import os
import requests
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Retrieve API key from environment
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
WEATHER_API_URL = "http://api.weatherapi.com/v1/forecast.json"

def get_weather_data(city):
    """Fetches weather data for a given city from WeatherAPI.com."""
    if not WEATHER_API_KEY:
        return {"error": "API key is missing. Please set WEATHER_API_KEY in your .env file."}

    # To improve accuracy, we specify the country.
    query = f"{city}, Nigeria"
    
    params = {
        "key": WEATHER_API_KEY,
        "q": query,
        "days": 3,  # We'll get a 3-day forecast
        "aqi": "no",
        "alerts": "no"
    }

    try:
        response = requests.get(WEATHER_API_URL, params=params)
        response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)
        return response.json()
    except requests.exceptions.HTTPError as http_err:
        if response.status_code == 400: # Often means city not found
            return {"error": f"Could not find weather for '{city}'. Please check the city name."}
        return {"error": f"An HTTP error occurred: {http_err}"}
    except requests.exceptions.RequestException as req_err:
        return {"error": f"A network error occurred: {req_err}"}

def format_weather_response(data):
    """Formats the JSON weather data into a user-friendly HTML string."""
    if "error" in data:
        return f"<p><strong>Error:</strong> {data['error']}</p>"

    try:
        location = data['location']
        current = data['current']
        forecast = data['forecast']['forecastday']

        # Current Weather
        response_html = f"<h4>Weather in {location['name']}, {location['region']}</h4>"
        response_html += f"<p><strong>Now:</strong> {current['temp_c']}°C, {current['condition']['text']}</p>"
        response_html += f"<p>Feels like: {current['feelslike_c']}°C</p>"
        response_html += f"<p>Wind: {current['wind_kph']} kph</p>"
        
        # Forecast
        response_html += "<h5>3-Day Forecast:</h5>"
        for day in forecast:
            date = day['date']
            day_data = day['day']
            response_html += (
                f"<p><strong>{date}:</strong> "
                f"{day_data['condition']['text']}. "
                f"Max: {day_data['maxtemp_c']}°C, "
                f"Min: {day_data['mintemp_c']}°C</p>"
            )
        
        return response_html
    except KeyError as e:
        return f"<p><strong>Error:</strong> Could not parse the weather data. Missing key: {e}</p>"


@app.route("/")
def index():
    """Render the main chat page."""
    return render_template("index.html")

@app.route("/get")
def get_bot_response():
    """Handle user messages and return the bot's response."""
    user_text = request.args.get('msg')
    if not user_text:
        return "Please enter a city name."

    weather_data = get_weather_data(user_text)
    bot_response = format_weather_response(weather_data)
    
    return bot_response

if __name__ == "__main__":
    app.run(debug=True)
