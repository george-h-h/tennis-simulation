#!/bin/bash

# Tennis Simulation Server Startup Script

echo "=== Tennis Simulation Server ==="
echo "Setting up environment..."

# Check if virtual environment exists, create if not
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Set environment variables for development
export FLASK_APP=app.py
export FLASK_ENV=development
export FLASK_DEBUG=1

# Database configuration - using actual system settings
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=tennis_simulation
export DB_USER=george.hett
export DB_PASSWORD=""

# Use port 5001 to avoid conflict with macOS AirPlay
export PORT=5001

echo ""
echo "=== Starting Server ==="
echo "Frontend: http://localhost:5001"
echo "API: http://localhost:5001/api"
echo ""
echo "🔗 Connecting to PostgreSQL database (required)..."
echo ""

# Start the Flask application
python app.py
