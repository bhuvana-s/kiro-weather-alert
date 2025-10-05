# Design Document

## Overview

The weather CLI tool will be implemented as a single Python script that uses a free weather API to retrieve current temperature and precipitation probability for US and India zip codes. The design prioritizes simplicity, cross-platform compatibility, and graceful error handling.

## Architecture

The application follows a simple modular architecture with clear separation of concerns:

```
weather_cli.py
├── Configuration Management
├── Weather API Client
├── Command Line Interface
├── Error Handling
└── Output Formatting
```

### Key Design Decisions

1. **Single File Design**: Keep the entire application in one Python file for easy distribution and execution
2. **OpenWeatherMap API**: Use the free tier for current weather data and One Call API 3.0 for weather alerts
3. **Two-Step API Process**: First get coordinates from zip code, then fetch weather and alerts using coordinates
4. **JSON Configuration**: Store default zip code in a simple JSON config file in the user's home directory
5. **Standard Library Focus**: Minimize external dependencies to reduce installation complexity
6. **Graceful Alert Handling**: Continue displaying weather data even if alerts are unavailable

## Components and Interfaces

### Configuration Manager
- **Purpose**: Handle default zip code storage and retrieval
- **Location**: `~/.weather_cli_config.json`
- **Interface**:
  - `load_config()` → dict
  - `save_config(config: dict)` → None
  - `get_default_zip()` → str | None
  - `set_default_zip(zip_code: str)` → None

### Weather API Client
- **Purpose**: Interface with OpenWeatherMap API for current weather and alerts
- **Interface**:
  - `get_weather_data(zip_code: str, api_key: str)` → dict
  - `get_weather_alerts(lat: float, lon: float, api_key: str)` → list
  - `get_coordinates_from_zip(zip_code: str, country_code: str, api_key: str)` → tuple
  - `validate_zip_code(zip_code: str)` → tuple[bool, str]  # Returns (is_valid, country_code)
  - `detect_country_from_zip(zip_code: str)` → str
- **API Endpoints**: 
  - Current weather: `https://api.openweathermap.org/data/2.5/weather`
  - Weather alerts: `https://api.openweathermap.org/data/3.0/onecall` (alerts section)
  - Geocoding: `https://api.openweathermap.org/geo/1.0/zip`
- **Required Parameters**: zip code, country code (US or IN), API key

### Command Line Interface
- **Purpose**: Parse arguments and coordinate application flow
- **Arguments**:
  - `zip_code` (optional): Override default zip code
  - `--set-default ZIP` (optional): Set new default zip code
  - `--help`: Display usage information
- **Interface**:
  - `parse_arguments()` → argparse.Namespace
  - `main()` → None

### Output Formatter
- **Purpose**: Display weather information and alerts in a consistent format
- **Interface**:
  - `format_weather_output(weather_data: dict, zip_code: str)` → str  # Displays temperature in both C and F
  - `format_alerts_output(alerts: list)` → str
  - `format_error_message(error_type: str, details: str)` → str
  - `fahrenheit_to_celsius(temp_f: float)` → float  # Temperature conversion utility

## Data Models

### Weather Data Structure
```python
{
    "temperature_f": float,  # Current temperature in Fahrenheit
    "temperature_c": float,  # Current temperature in Celsius
    "feels_like_f": float,   # Feels-like temperature in Fahrenheit
    "feels_like_c": float,   # Feels-like temperature in Celsius
    "humidity": int,         # Humidity percentage
    "description": str,      # Weather description
    "rain_chance": float,    # Probability of precipitation (0-100)
    "location": str,         # City name from API response
    "alerts": [            # List of active weather alerts
        {
            "event": str,        # Alert type (e.g., "Heat Warning")
            "severity": str,     # Severity level (e.g., "Moderate", "Severe")
            "description": str,  # Detailed alert description
            "start": int,        # Alert start time (Unix timestamp)
            "end": int          # Alert end time (Unix timestamp)
        }
    ]
}
```

### Configuration Structure
```python
{
    "default_zip_code": str,
    "default_country": str,  # "US" or "IN" 
    "api_key": str,
    "last_updated": str  # ISO timestamp
}
```

## Error Handling

### Error Categories
1. **Network Errors**: Connection timeouts, DNS resolution failures
2. **API Errors**: Invalid API key, rate limiting, service unavailable
3. **Input Errors**: Invalid zip code format, missing required data
4. **Configuration Errors**: Missing config file, invalid JSON format

### Error Response Strategy
- All errors result in user-friendly messages
- Network errors suggest checking internet connection
- API errors provide specific guidance (e.g., "Invalid zip code")
- Configuration errors offer automatic setup prompts
- Exit codes: 0 (success), 1 (user error), 2 (system error)

## Zip Code Format Detection

### Supported Formats
- **US Zip Codes**: 5-digit format (e.g., "90210")
- **India Pin Codes**: 6-digit format (e.g., "110001")

### Auto-Detection Logic
- 5 digits → US zip code (country code: "US")
- 6 digits → India pin code (country code: "IN")
- Invalid formats trigger user-friendly error messages with examples

## Testing Strategy

### Unit Tests
- Configuration management functions
- Zip code validation logic
- Weather data parsing and formatting
- Error message generation

### Integration Tests
- API client with mock responses
- End-to-end command line execution
- Cross-platform file path handling

### Manual Testing
- Test on macOS, Windows, and Linux
- Verify behavior with various zip codes
- Test network failure scenarios
- Validate first-run configuration setup

## Cross-Platform Considerations

### File Paths
- Use `os.path.expanduser("~")` for home directory
- Use `os.path.join()` for path construction
- Config file: `~/.weather_cli_config.json`

### Dependencies
- **Required**: `requests` for HTTP calls, `argparse` for CLI (built-in)
- **Built-in modules**: `json`, `os`, `sys`, `pathlib`
- **Installation**: Single `pip install requests` command

### Execution
- Include shebang line: `#!/usr/bin/env python3`
- Make executable on Unix systems: `chmod +x weather_cli.py`
- Windows execution: `python weather_cli.py`

## Security Considerations

- API key stored in local config file (not in script)
- Input validation for zip codes (5-digit US format or 6-digit India format)
- HTTPS-only API communication
- No sensitive data logged or displayed
- Graceful handling of malformed API responses