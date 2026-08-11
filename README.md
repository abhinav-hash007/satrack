# 🛰️ satrack - Professional Satellite Tracker CLI

A modern, real-time satellite tracking application for the Linux terminal. Track the ISS, Starlink, weather satellites, and thousands of other objects directly from your command line.

## Features

- **Live dashboard** - Real-time updating terminal interface showing satellite positions
- **Pass prediction** - Calculate upcoming visible passes for your location
- **Multiple groups** - Track space stations, Starlink, GPS, weather satellites, and more
- **Location aware** - Configure your observer position for accurate azimuth/elevation data
- **Async architecture** - Fast concurrent TLE data fetching with disk caching
- **Modern Python** - Built with type hints, Pydantic settings, Rich TUI, and asyncio

## Prerequisites

- Python 3.10 or higher
- Linux operating system
- Internet connection (first run only, data is cached)

## Quick Start

```bash
# Clone and enter project
cd satrack

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install package
pip install -e .

# Create config directory
mkdir -p ~/.config/satrack

# Create configuration file with your location
cat > ~/.config/satrack/config.toml << 'CONFIG'
[observer]
latitude = 28.4921
longitude = 77.1967
elevation_m = 25
name = "Maidan garhi"

[tle]
default_groups = ["stations"]
cache_dir = "~/.cache/satrack/tle"
max_age_hours = 6
CONFIG

# Start tracking
satrack track

Configuration
Config File
Location: ~/.config/satrack/config.toml

Live tracking commands
# Track default groups from config
satrack track

# Track specific groups
satrack track -g stations
satrack track -g visual
satrack track -g starlink
satrack track -g gps-ops
satrack track -g weather
satrack track -g active

# Track multiple groups
satrack track -g stations -g visual -g starlink

# Exit dashboard
Ctrl+C


Pass predictions
# Upcoming passes (next 24 hours)
satrack passes

# Specify time window in hours
satrack passes -t 6
satrack passes -t 12

# Passes for specific groups
satrack passes -g visual -t 6

Module Execution
# Run without installing CLI entry point
python3 -m satrack track
python3 -m satrack passes -t 3


Built for Linux. Not tested on Windows. Intentionally.
