#!/bin/bash

# Exit immediately if a command exits with a non-zero status.
set -e

# Set up virtual environment directory
VENV_DIR=".venv"

# Create virtual environment if it doesn't exist
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv "$VENV_DIR"
fi

# Activate virtual environment
source "$VENV_DIR/bin/activate"

# Install dependencies
if [ -f requirements.txt ]; then
    echo "Installing Python dependencies in virtual environment..."
    pip install --upgrade pip
    pip install -r requirements.txt
else
    echo "requirements.txt not found! Skipping dependency installation."
fi

# Run the EmergencyMedScraper main script from the parent directory using module syntax
cd ..
echo "Running EmergencyMedScraper using module syntax..."
python3 -m emergency_med_scraper.main
cd emergency_med_scraper

deactivate
