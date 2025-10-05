#!/usr/bin/env python3
"""
Weather CLI Tool

A cross-platform Python command-line script that retrieves current weather 
information and alerts for specified zip codes in the US or India.
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

try:
    import requests
except ImportError:
    print("Error: requests library is required. Install with: pip install requests")
    sys.exit(2)


# Configuration Management
def load_config() -> Dict:
    """Load configuration from ~/.weather_cli_config.json"""
    config_path = Path.home() / ".weather_cli_config.json"
    
    if not config_path.exists():
        return {}
    
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def save_config(config: Dict) -> None:
    """Save configuration to ~/.weather_cli_config.json"""
    config_path = Path.home() / ".weather_cli_config.json"
    
    try:
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
    except IOError as e:
        print(f"Error saving configuration: {e}")
        sys.exit(2)


def get_default_zip() -> Optional[str]:
    """Get the default zip code from configuration"""
    config = load_config()
    return config.get("default_zip_code")


def set_default_zip(zip_code: str) -> None:
    """Set the default zip code in configuration"""
    config = load_config()
    is_valid, country_code = validate_zip_code(zip_code)
    
    if not is_valid:
        print("Error: Invalid zip code format. Use 5 digits for US or 6 digits for India.")
        sys.exit(1)
    
    config["default_zip_code"] = zip_code
    config["default_country"] = country_code
    save_config(config)


def setup_first_run() -> str:
    """Handle first-run configuration setup"""
    print("Welcome to Weather CLI!")
    print("It looks like this is your first time running the tool.")
    print("\nTo get started, please set a default zip code.")
    print("Supported formats:")
    print("  - US zip codes: 5 digits (e.g., 90210)")
    print("  - India pin codes: 6 digits (e.g., 110001)")
    
    while True:
        zip_code = input("\nEnter your default zip code: ").strip()
        
        if not zip_code:
            print("Please enter a zip code.")
            continue
            
        is_valid, country_code = validate_zip_code(zip_code)
        if is_valid:
            set_default_zip(zip_code)
            print(f"✓ Default zip code set to {zip_code} ({country_code})")
            return zip_code
        else:
            print("Invalid format. Please use 5 digits for US or 6 digits for India.")


def get_api_key() -> str:
    """Get API key from environment or prompt user"""
    api_key = os.environ.get("OPENWEATHERMAP_API_KEY")
    
    if not api_key:
        print("\nAPI Key Required:")
        print("This tool requires a free API key from OpenWeatherMap.")
        print("1. Visit: https://openweathermap.org/api")
        print("2. Sign up for a free account")
        print("3. Get your API key")
        print("4. Set it as an environment variable: export OPENWEATHERMAP_API_KEY=your_key_here")
        print("   Or add it to your shell profile (.bashrc, .zshrc, etc.)")
        sys.exit(1)
    
    return api_key


# Weather API Client
def validate_zip_code(zip_code: str) -> Tuple[bool, str]:
    """Validate zip code format and return (is_valid, country_code)"""
    if not zip_code or not zip_code.isdigit():
        return False, ""
    
    if len(zip_code) == 5:
        return True, "US"
    elif len(zip_code) == 6:
        return True, "IN"
    else:
        return False, ""


def detect_country_from_zip(zip_code: str) -> str:
    """Auto-detect country code from zip code format"""
    is_valid, country_code = validate_zip_code(zip_code)
    return country_code if is_valid else ""


def get_coordinates_from_zip(zip_code: str, country_code: str, api_key: str) -> Tuple[float, float]:
    """Get latitude and longitude from zip code using OpenWeatherMap geocoding API"""
    url = "https://api.openweathermap.org/geo/1.0/zip"
    params = {
        "zip": f"{zip_code},{country_code}",
        "appid": api_key
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        return data["lat"], data["lon"]
        
    except requests.exceptions.Timeout:
        print("Error: Request timed out. Please check your internet connection.")
        sys.exit(2)
    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to weather service. Please check your internet connection.")
        sys.exit(2)
    except requests.exceptions.HTTPError as e:
        if response.status_code == 401:
            print("Error: Invalid API key. Please check your OpenWeatherMap API key.")
        elif response.status_code == 404:
            print(f"Error: Zip code {zip_code} not found for {country_code}.")
        else:
            print(f"Error: Weather service returned error {response.status_code}")
        sys.exit(1)
    except (KeyError, json.JSONDecodeError):
        print("Error: Invalid response from weather service.")
        sys.exit(2)


def get_weather_data(zip_code: str, api_key: str) -> Dict:
    """Fetch current weather data from OpenWeatherMap API"""
    is_valid, country_code = validate_zip_code(zip_code)
    if not is_valid:
        print("Error: Invalid zip code format. Use 5 digits for US or 6 digits for India.")
        sys.exit(1)
    
    # Get coordinates first
    lat, lon = get_coordinates_from_zip(zip_code, country_code, api_key)
    
    # Fetch current weather data
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "lat": lat,
        "lon": lon,
        "appid": api_key,
        "units": "imperial"  # Fahrenheit
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        # Extract relevant weather information
        temp_f = data["main"]["temp"]
        feels_like_f = data["main"]["feels_like"]
        
        weather_info = {
            "temperature_f": temp_f,
            "temperature_c": fahrenheit_to_celsius(temp_f),
            "feels_like_f": feels_like_f,
            "feels_like_c": fahrenheit_to_celsius(feels_like_f),
            "humidity": data["main"]["humidity"],
            "description": data["weather"][0]["description"].title(),
            "location": data["name"],
            "coordinates": (lat, lon)
        }
        
        # Calculate rain chance from weather conditions
        rain_chance = 0
        if "rain" in data:
            rain_chance = 80  # High chance if rain data present
        elif any(condition["main"].lower() in ["rain", "drizzle", "thunderstorm"] 
                for condition in data["weather"]):
            rain_chance = 60  # Moderate chance for rain-related conditions
        elif any(condition["main"].lower() in ["clouds"] 
                for condition in data["weather"]):
            rain_chance = 20  # Low chance for cloudy conditions
        
        weather_info["rain_chance"] = rain_chance
        
        return weather_info
        
    except requests.exceptions.Timeout:
        print("Error: Request timed out. Please check your internet connection.")
        sys.exit(2)
    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to weather service. Please check your internet connection.")
        sys.exit(2)
    except requests.exceptions.HTTPError as e:
        if response.status_code == 401:
            print("Error: Invalid API key. Please check your OpenWeatherMap API key.")
        else:
            print(f"Error: Weather service returned error {response.status_code}")
        sys.exit(1)
    except (KeyError, json.JSONDecodeError):
        print("Error: Invalid response from weather service.")
        sys.exit(2)


def get_weather_alerts(lat: float, lon: float, api_key: str) -> List[Dict]:
    """Fetch weather alerts using OpenWeatherMap One Call API 3.0"""
    url = "https://api.openweathermap.org/data/3.0/onecall"
    params = {
        "lat": lat,
        "lon": lon,
        "appid": api_key,
        "exclude": "minutely,hourly,daily"  # Only get current and alerts
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        alerts = data.get("alerts", [])
        
        # Format alerts data
        formatted_alerts = []
        for alert in alerts:
            formatted_alert = {
                "event": alert.get("event", "Weather Alert"),
                "severity": alert.get("tags", ["Unknown"])[0] if alert.get("tags") else "Unknown",
                "description": alert.get("description", "No description available"),
                "start": alert.get("start", 0),
                "end": alert.get("end", 0)
            }
            formatted_alerts.append(formatted_alert)
        
        return formatted_alerts
        
    except requests.exceptions.Timeout:
        print("Warning: Could not retrieve weather alerts (timeout). Continuing with weather data...")
        return []
    except requests.exceptions.ConnectionError:
        print("Warning: Could not retrieve weather alerts (connection error). Continuing with weather data...")
        return []
    except requests.exceptions.HTTPError as e:
        if response.status_code == 401:
            # Silently handle - One Call API 3.0 requires paid subscription
            pass
        elif response.status_code == 429:
            print("Warning: API rate limit exceeded for alerts. Continuing with weather data...")
        else:
            print(f"Warning: Alerts service returned error {response.status_code}. Continuing with weather data...")
        return []
    except (KeyError, json.JSONDecodeError):
        print("Warning: Invalid response from alerts service. Continuing with weather data...")
        return []


# Temperature Conversion Utilities
def fahrenheit_to_celsius(temp_f: float) -> float:
    """Convert Fahrenheit to Celsius"""
    return (temp_f - 32) * 5.0 / 9.0


# Output Formatting
def format_weather_output(weather_data: Dict, zip_code: str) -> str:
    """Format weather data for display"""
    output = []
    output.append(f"Weather for {weather_data['location']} ({zip_code}):")
    output.append(f"Temperature: {weather_data['temperature_f']:.1f}°F / {weather_data['temperature_c']:.1f}°C")
    output.append(f"Feels like: {weather_data['feels_like_f']:.1f}°F / {weather_data['feels_like_c']:.1f}°C")
    output.append(f"Conditions: {weather_data['description']}")
    output.append(f"Humidity: {weather_data['humidity']}%")
    output.append(f"Chance of rain: {weather_data['rain_chance']}%")
    
    return "\n".join(output)


def format_alerts_output(alerts: List[Dict]) -> str:
    """Format weather alerts for display"""
    if not alerts:
        return "\nWeather alerts: Not available (requires paid API subscription)"
    
    output = ["\n⚠️  ACTIVE WEATHER ADVISORIES:"]
    
    # Sort alerts by severity (assuming order: Severe, Moderate, Minor, Unknown)
    severity_order = {"severe": 0, "moderate": 1, "minor": 2, "unknown": 3}
    sorted_alerts = sorted(alerts, key=lambda x: severity_order.get(x["severity"].lower(), 3))
    
    for i, alert in enumerate(sorted_alerts, 1):
        output.append(f"\n{i}. {alert['event']} ({alert['severity']})")
        # Wrap long descriptions
        description = alert['description']
        if len(description) > 80:
            words = description.split()
            lines = []
            current_line = []
            current_length = 0
            
            for word in words:
                if current_length + len(word) + 1 > 80:
                    lines.append(" ".join(current_line))
                    current_line = [word]
                    current_length = len(word)
                else:
                    current_line.append(word)
                    current_length += len(word) + 1
            
            if current_line:
                lines.append(" ".join(current_line))
            
            for line in lines:
                output.append(f"   {line}")
        else:
            output.append(f"   {description}")
    
    return "\n".join(output)


def format_error_message(error_type: str, details: str) -> str:
    """Format error messages consistently"""
    return f"Error ({error_type}): {details}"


# Command Line Interface
def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="Get current weather information for US or India zip codes",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                    # Use default zip code
  %(prog)s 90210              # Get weather for Beverly Hills, CA
  %(prog)s 110001             # Get weather for New Delhi, India
  %(prog)s --set-default 90210  # Set new default zip code

Supported formats:
  US zip codes: 5 digits (e.g., 90210)
  India pin codes: 6 digits (e.g., 110001)
        """
    )
    
    parser.add_argument(
        "zip_code",
        nargs="?",
        help="Zip code to get weather for (5 digits for US, 6 digits for India)"
    )
    
    parser.add_argument(
        "--set-default",
        metavar="ZIP",
        help="Set a new default zip code"
    )
    
    return parser.parse_args()


def main() -> None:
    """Main application entry point"""
    try:
        # Parse command line arguments
        args = parse_arguments()
        
        # Get API key
        api_key = get_api_key()
        
        # Handle --set-default option
        if args.set_default:
            set_default_zip(args.set_default)
            print(f"✓ Default zip code updated to {args.set_default}")
            return
        
        # Determine which zip code to use
        zip_code = None
        
        if args.zip_code:
            # Use command line argument
            zip_code = args.zip_code
        else:
            # Try to get default zip code
            zip_code = get_default_zip()
            
            if not zip_code:
                # First run - setup default zip code
                zip_code = setup_first_run()
        
        # Validate the zip code
        is_valid, country_code = validate_zip_code(zip_code)
        if not is_valid:
            print("Error: Invalid zip code format. Use 5 digits for US or 6 digits for India.")
            sys.exit(1)
        
        # Get weather data
        print(f"Fetching weather data for {zip_code}...")
        weather_data = get_weather_data(zip_code, api_key)
        
        # Get weather alerts
        lat, lon = weather_data["coordinates"]
        alerts = get_weather_alerts(lat, lon, api_key)
        
        # Display results
        print("\n" + format_weather_output(weather_data, zip_code))
        print(format_alerts_output(alerts))
        
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(2)


if __name__ == "__main__":
    main()