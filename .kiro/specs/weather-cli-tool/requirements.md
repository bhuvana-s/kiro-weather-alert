# Requirements Document

## Introduction

A cross-platform Python command-line script that retrieves current weather information (temperature and chance of rain) for a specified zip code in the US or India. The tool should work seamlessly across macOS, Windows, and Linux systems with minimal configuration, and support both a default zip code and command-line argument overrides for travelers.

## Requirements

### Requirement 1

**User Story:** As a user, I want to run a simple command to get current weather information for my default location, so that I can quickly check conditions without having to remember my zip code.

#### Acceptance Criteria

1. WHEN the script is executed without arguments THEN the system SHALL display the current temperature in both Celsius and Fahrenheit and chance of rain for a pre-configured default zip code
2. WHEN the script runs successfully THEN the system SHALL display the temperature information in both Celsius and Fahrenheit in a clear, readable format
3. WHEN the script encounters an error THEN the system SHALL display a helpful error message

### Requirement 2

**User Story:** As a traveler, I want to specify a different zip code as a command-line argument, so that I can check weather for my current location without modifying the script.

#### Acceptance Criteria

1. WHEN the script is executed with a zip code argument THEN the system SHALL retrieve weather data including temperature in both Celsius and Fahrenheit for the specified zip code instead of the default
2. WHEN an invalid zip code format is provided THEN the system SHALL display an error message indicating the correct format for US (5-digit) or India (6-digit) zip codes
3. WHEN a valid zip code is provided THEN the system SHALL override the default zip code for that execution only

### Requirement 3

**User Story:** As a user on different operating systems, I want the script to work identically on macOS, Windows, and Linux, so that I don't need to maintain different versions or configurations.

#### Acceptance Criteria

1. WHEN the script is executed on macOS THEN the system SHALL function identically to other platforms
2. WHEN the script is executed on Windows THEN the system SHALL function identically to other platforms  
3. WHEN the script is executed on Linux THEN the system SHALL function identically to other platforms
4. WHEN the script uses external dependencies THEN the system SHALL use cross-platform compatible libraries only

### Requirement 4

**User Story:** As a user, I want the script to handle network connectivity issues gracefully, so that I receive meaningful feedback when weather data cannot be retrieved.

#### Acceptance Criteria

1. WHEN the script cannot connect to the weather service THEN the system SHALL display a network connectivity error message
2. WHEN the weather service returns an error THEN the system SHALL display an appropriate error message
3. WHEN the script times out waiting for a response THEN the system SHALL display a timeout error message
4. WHEN any network error occurs THEN the system SHALL exit gracefully without crashing

### Requirement 5

**User Story:** As a user, I want to see any active weather advisories for my area (such as heat warnings, cold advisories, wind alerts, etc.), so that I can be aware of potentially dangerous or noteworthy weather conditions.

#### Acceptance Criteria

1. WHEN active weather advisories exist for the specified zip code THEN the system SHALL display all relevant advisory details
2. WHEN no weather advisories are active THEN the system SHALL indicate that no advisories are currently in effect
3. WHEN weather advisory data is unavailable THEN the system SHALL continue to display temperature and rain information without failing
4. WHEN displaying advisories THEN the system SHALL include the advisory type, severity level, and description
5. WHEN multiple advisories are active THEN the system SHALL display all advisories in order of severity

### Requirement 6

**User Story:** As a user, I want to configure my default zip code easily, so that I don't have to specify it every time I run the script.

#### Acceptance Criteria

1. WHEN the script runs for the first time THEN the system SHALL prompt the user to set a default zip code
2. WHEN a default zip code is set THEN the system SHALL store it persistently across script executions
3. WHEN the user wants to change the default zip code THEN the system SHALL provide a way to update the stored value
4. WHEN no default zip code is configured THEN the system SHALL require a zip code argument or prompt for configuration