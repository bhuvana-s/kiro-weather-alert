# Weather CLI Tool

A cross-platform Python command-line script that retrieves current weather information and alerts for US and India zip codes.

## Features

- Get current temperature in both Fahrenheit and Celsius, humidity, and weather conditions
- Display chance of rain/precipitation
- Show active weather advisories and alerts
- Support for US zip codes (5 digits) and India pin codes (6 digits)
- Cross-platform compatibility (macOS, Windows, Linux)
- Configurable default zip code
- Graceful error handling

## Setup

### 1. Create Virtual Environment (Recommended)

**macOS/Linux:**
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Verify activation (should show venv path)
which python
```

**Windows:**
```cmd
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Verify activation (should show venv path)
where python
```

### 2. Install Dependencies

```bash
# Install from requirements.txt
pip install -r requirements.txt

# Or install manually
pip install requests
```

**Note:** Always activate your virtual environment before running the weather CLI tool.

### 3. Get OpenWeatherMap API Key

1. Visit [OpenWeatherMap API](https://openweathermap.org/api)
2. Sign up for a free account
3. Get your API key from the dashboard

### 4. Set Environment Variable

**macOS/Linux:**
```bash
export OPENWEATHERMAP_API_KEY=your_api_key_here
```

Add to your shell profile (.bashrc, .zshrc, etc.) to make it permanent:
```bash
echo 'export OPENWEATHERMAP_API_KEY=your_api_key_here' >> ~/.zshrc
```

**Windows:**
```cmd
set OPENWEATHERMAP_API_KEY=your_api_key_here
```

### 5. Make Executable (macOS/Linux)

```bash
chmod +x weather_cli.py
```

## Usage

### Basic Usage

**Important:** Always activate your virtual environment first:
```bash
# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate     # Windows
```

Then run the weather CLI:
```bash
# First run - will prompt to set default zip code
./weather_cli.py

# Use default zip code
./weather_cli.py

# Override with specific zip code
./weather_cli.py 90210        # Beverly Hills, CA
./weather_cli.py 110001       # New Delhi, India
```

### Configuration

```bash
# Set new default zip code
./weather_cli.py --set-default 90210

# View help
./weather_cli.py --help
```

### Windows Usage

```cmd
# Activate virtual environment first
venv\Scripts\activate

# Then run commands
python weather_cli.py
python weather_cli.py 90210
python weather_cli.py --set-default 90210
```

## Supported Zip Code Formats

- **US Zip Codes:** 5 digits (e.g., 90210, 10001)
- **India Pin Codes:** 6 digits (e.g., 110001, 400001)

## Example Output

```
Fetching weather data for 90210...

Weather for Beverly Hills (90210):
Temperature: 75.2°F / 24.0°C
Feels like: 78.1°F / 25.6°C
Conditions: Partly Cloudy
Humidity: 65%
Chance of rain: 20%

⚠️  ACTIVE WEATHER ADVISORIES:

1. Heat Warning (Severe)
   Excessive heat warning in effect until 8 PM PST. Temperatures may reach
   up to 105°F. Take precautions to avoid heat-related illness.
```

## Testing

Run the test suite:

```bash
# Activate virtual environment first
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate     # Windows

# Run tests
python test_weather_cli.py

# Run tests with verbose output
python test_weather_cli.py -v
```

## Configuration File

The tool stores your default zip code in `~/.weather_cli_config.json`:

```json
{
  "default_zip_code": "90210",
  "default_country": "US"
}
```

## Error Handling

The tool provides helpful error messages for common issues:

- Invalid zip code formats
- Network connectivity problems
- Invalid API keys
- Service unavailability
- Missing configuration

## Exit Codes

- `0`: Success
- `1`: User error (invalid input, missing config)
- `2`: System error (network issues, API problems)

## Troubleshooting

### "Invalid API key" Error
- Verify your API key is correct
- Ensure the environment variable is set properly
- Check that your OpenWeatherMap account is active

### "Zip code not found" Error
- Verify the zip code format (5 digits for US, 6 for India)
- Ensure the zip code exists and is valid

### Network Errors
- Check your internet connection
- Verify firewall settings allow HTTPS connections
- Try again later if the service is temporarily unavailable

## Quick Start Guide

### Complete Setup from Scratch

```bash
# 1. Clone the repository (if applicable)
git clone <repository-url>
cd weather-cli-tool

# 2. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate     # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up API key
export OPENWEATHERMAP_API_KEY=your_api_key_here  # macOS/Linux
# OR
set OPENWEATHERMAP_API_KEY=your_api_key_here     # Windows

# 5. Make executable (macOS/Linux only)
chmod +x weather_cli.py

# 6. Run the tool
./weather_cli.py  # macOS/Linux
# OR
python weather_cli.py  # Windows
```

### Daily Usage

```bash
# Always activate virtual environment first
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate     # Windows

# Check weather
./weather_cli.py          # Use default zip code
./weather_cli.py 90210    # Override with specific zip code

# When done
deactivate                # Exit virtual environment
```

### Virtual Environment Management

**Why use a virtual environment?**
- Isolates project dependencies from system Python
- Prevents conflicts between different projects
- Makes the project portable and reproducible

**Virtual environment commands:**
```bash
# Create new virtual environment
python3 -m venv venv

# Activate (must do this each time you open a new terminal)
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Check if activated (should show venv in path)
which python              # macOS/Linux
where python              # Windows

# Install/update dependencies
pip install -r requirements.txt
pip list                  # Show installed packages

# Deactivate when done
deactivate
```

**Troubleshooting virtual environment:**
- If `python3 -m venv venv` fails, try `python -m venv venv`
- On some systems, you may need to install `python3-venv` package first
- Always activate the virtual environment before running the weather CLI
- If you see "command not found" errors, check that the virtual environment is activated

## License

This project is open source and available under the MIT License.