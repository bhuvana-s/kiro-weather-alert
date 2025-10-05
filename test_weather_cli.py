#!/usr/bin/env python3
"""
Test suite for Weather CLI Tool
"""

import unittest
import json
import tempfile
import os
from unittest.mock import patch, mock_open, MagicMock
from pathlib import Path

# Import the functions we want to test
from weather_cli import (
    validate_zip_code, detect_country_from_zip, load_config, save_config,
    get_default_zip, set_default_zip, format_weather_output, format_alerts_output,
    format_error_message, fahrenheit_to_celsius
)


class TestZipCodeValidation(unittest.TestCase):
    """Test zip code validation and country detection"""
    
    def test_valid_us_zip_code(self):
        """Test valid US zip code (5 digits)"""
        is_valid, country = validate_zip_code("90210")
        self.assertTrue(is_valid)
        self.assertEqual(country, "US")
    
    def test_valid_india_zip_code(self):
        """Test valid India pin code (6 digits)"""
        is_valid, country = validate_zip_code("110001")
        self.assertTrue(is_valid)
        self.assertEqual(country, "IN")
    
    def test_invalid_zip_code_too_short(self):
        """Test invalid zip code (too short)"""
        is_valid, country = validate_zip_code("123")
        self.assertFalse(is_valid)
        self.assertEqual(country, "")
    
    def test_invalid_zip_code_too_long(self):
        """Test invalid zip code (too long)"""
        is_valid, country = validate_zip_code("1234567")
        self.assertFalse(is_valid)
        self.assertEqual(country, "")
    
    def test_invalid_zip_code_non_numeric(self):
        """Test invalid zip code (contains letters)"""
        is_valid, country = validate_zip_code("9021A")
        self.assertFalse(is_valid)
        self.assertEqual(country, "")
    
    def test_empty_zip_code(self):
        """Test empty zip code"""
        is_valid, country = validate_zip_code("")
        self.assertFalse(is_valid)
        self.assertEqual(country, "")
    
    def test_detect_country_from_zip(self):
        """Test country detection from zip code"""
        self.assertEqual(detect_country_from_zip("90210"), "US")
        self.assertEqual(detect_country_from_zip("110001"), "IN")
        self.assertEqual(detect_country_from_zip("123"), "")


class TestConfigurationManagement(unittest.TestCase):
    """Test configuration file operations"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_config = {
            "default_zip_code": "90210",
            "default_country": "US"
        }
    
    @patch("weather_cli.Path.home")
    def test_load_config_file_exists(self, mock_home):
        """Test loading configuration when file exists"""
        with tempfile.TemporaryDirectory() as temp_dir:
            mock_home.return_value = Path(temp_dir)
            config_file = Path(temp_dir) / ".weather_cli_config.json"
            
            # Create test config file
            with open(config_file, 'w') as f:
                json.dump(self.test_config, f)
            
            config = load_config()
            self.assertEqual(config, self.test_config)
    
    @patch("weather_cli.Path.home")
    def test_load_config_file_not_exists(self, mock_home):
        """Test loading configuration when file doesn't exist"""
        with tempfile.TemporaryDirectory() as temp_dir:
            mock_home.return_value = Path(temp_dir)
            config = load_config()
            self.assertEqual(config, {})
    
    @patch("weather_cli.Path.home")
    def test_save_config(self, mock_home):
        """Test saving configuration"""
        with tempfile.TemporaryDirectory() as temp_dir:
            mock_home.return_value = Path(temp_dir)
            config_file = Path(temp_dir) / ".weather_cli_config.json"
            
            save_config(self.test_config)
            
            # Verify file was created and contains correct data
            self.assertTrue(config_file.exists())
            with open(config_file, 'r') as f:
                saved_config = json.load(f)
            self.assertEqual(saved_config, self.test_config)
    
    @patch("weather_cli.load_config")
    def test_get_default_zip_exists(self, mock_load):
        """Test getting default zip code when it exists"""
        mock_load.return_value = self.test_config
        zip_code = get_default_zip()
        self.assertEqual(zip_code, "90210")
    
    @patch("weather_cli.load_config")
    def test_get_default_zip_not_exists(self, mock_load):
        """Test getting default zip code when it doesn't exist"""
        mock_load.return_value = {}
        zip_code = get_default_zip()
        self.assertIsNone(zip_code)


class TestTemperatureConversion(unittest.TestCase):
    """Test temperature conversion functions"""
    
    def test_fahrenheit_to_celsius_freezing(self):
        """Test conversion at freezing point"""
        self.assertAlmostEqual(fahrenheit_to_celsius(32.0), 0.0, places=1)
    
    def test_fahrenheit_to_celsius_boiling(self):
        """Test conversion at boiling point"""
        self.assertAlmostEqual(fahrenheit_to_celsius(212.0), 100.0, places=1)
    
    def test_fahrenheit_to_celsius_room_temp(self):
        """Test conversion at room temperature"""
        self.assertAlmostEqual(fahrenheit_to_celsius(75.0), 23.9, places=1)
    
    def test_fahrenheit_to_celsius_negative(self):
        """Test conversion with negative temperature"""
        self.assertAlmostEqual(fahrenheit_to_celsius(-40.0), -40.0, places=1)


class TestOutputFormatting(unittest.TestCase):
    """Test output formatting functions"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.weather_data = {
            "temperature_f": 75.5,
            "temperature_c": 24.2,
            "feels_like_f": 78.2,
            "feels_like_c": 25.7,
            "humidity": 65,
            "description": "Partly Cloudy",
            "location": "Beverly Hills",
            "rain_chance": 20
        }
        
        self.alerts = [
            {
                "event": "Heat Warning",
                "severity": "Severe",
                "description": "Excessive heat warning in effect until 8 PM.",
                "start": 1234567890,
                "end": 1234567890
            }
        ]
    
    def test_format_weather_output(self):
        """Test weather output formatting"""
        output = format_weather_output(self.weather_data, "90210")
        
        self.assertIn("Beverly Hills (90210)", output)
        self.assertIn("75.5°F", output)
        self.assertIn("24.2°C", output)
        self.assertIn("78.2°F", output)
        self.assertIn("25.7°C", output)
        self.assertIn("Partly Cloudy", output)
        self.assertIn("65%", output)
        self.assertIn("20%", output)
    
    def test_format_alerts_output_with_alerts(self):
        """Test alerts output formatting with active alerts"""
        output = format_alerts_output(self.alerts)
        
        self.assertIn("ACTIVE WEATHER ADVISORIES", output)
        self.assertIn("Heat Warning", output)
        self.assertIn("Severe", output)
        self.assertIn("Excessive heat warning", output)
    
    def test_format_alerts_output_no_alerts(self):
        """Test alerts output formatting with no alerts"""
        output = format_alerts_output([])
        self.assertIn("No active weather advisories", output)
    
    def test_format_error_message(self):
        """Test error message formatting"""
        error_msg = format_error_message("Network", "Connection timeout")
        self.assertEqual(error_msg, "Error (Network): Connection timeout")


if __name__ == "__main__":
    unittest.main()