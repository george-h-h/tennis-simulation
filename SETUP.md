# Tennis Simulation Project Setup Guide

This guide will help you set up the Tennis Simulation project on a new computer from scratch.

## 📋 Prerequisites

Before starting, ensure you have the following installed on your system:

- **Python 3.11+** (recommended 3.13)
- **PostgreSQL** (version 12 or higher)
- **Node.js** (optional, for any frontend package management if needed later)

### macOS Installation (Recommended)
```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python and PostgreSQL
brew install python@3.13 postgresql@15

# Start PostgreSQL service
brew services start postgresql@15
```

**Important for macOS:** When you install PostgreSQL via Homebrew, it automatically:
- Creates a PostgreSQL superuser with your macOS username (e.g., `george.hett`)
- Allows password-less local connections for the superuser
- No additional user setup required!

### Ubuntu/Debian Installation
```bash
# Update package list
sudo apt update

# Install Python, pip, and PostgreSQL
sudo apt install python3.13 python3.13-venv python3-pip postgresql postgresql-contrib
```

### Windows Installation
- Download and install Python from [python.org](https://www.python.org/downloads/)
- Download and install PostgreSQL from [postgresql.org](https://www.postgresql.org/download/windows/)

## 🚀 Project Setup

### 1. Download and Extract Project Files
```bash
# Navigate to your desired directory
cd ~/PycharmProjects  # or your preferred location

# Extract the TennisSimulation folder from Google Drive to this location
# Your folder structure should look like:
# ~/PycharmProjects/TennisSimulation/
#   ├── app.py
#   ├── requirements.txt
#   ├── SETUP.md (this file)
#   ├── backend/
#   ├── frontend/
#   └── scripts/

cd TennisSimulation
```

### 2. Create and Activate Virtual Environment

#### macOS/Linux
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
```

#### Windows
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate
```

### 3. Install Python Dependencies
```bash
# Ensure you're in the project root and venv is activated
pip install --upgrade pip
pip install -r requirements.txt
```

If `requirements.txt` doesn't exist, install the core dependencies manually:
```bash
pip install flask psycopg2-binary python-dotenv
```

### 4. Database Setup

#### Start PostgreSQL Service

**macOS (Homebrew):**
```bash
brew services start postgresql@15
```

**Ubuntu/Debian:**
```bash
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

**Windows:**
- PostgreSQL should start automatically after installation
- If not, start it from Services or pgAdmin

#### Create Database

**For macOS Users (Recommended - No Password Setup Needed):**
Since Homebrew PostgreSQL automatically creates a superuser with your macOS username, you can simply create the database:

```bash
# Create the database (no password required)
psql postgres -c "CREATE DATABASE tennis_simulation;"

# Verify it was created
psql -l
```

That's it! Your macOS username (e.g., `george.hett`) automatically has full database privileges.

**For Ubuntu/Debian/Windows Users (Password Setup Required):**
```bash
# Connect to PostgreSQL as superuser
sudo -u postgres psql

# Create database and user with password
CREATE DATABASE tennis_simulation;
CREATE USER your_username WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE tennis_simulation TO your_username;

# Exit PostgreSQL
\q
```

### 5. Environment Configuration (Optional for macOS)

**For macOS Users:** The `.env` file is optional! The application has built-in defaults that work with Homebrew PostgreSQL:
- `DB_HOST=localhost`
- `DB_PORT=5432` 
- `DB_NAME=tennis_simulation`
- `DB_USER=your_macos_username`
- `DB_PASSWORD=` (empty - no password needed)

**For Other Systems or Custom Setups:** Create a `.env` file in the project root:
```bash
touch .env  # macOS/Linux
# or create manually on Windows
```

Add the following content to `.env`:
```env
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=tennis_simulation
DB_USER=your_username_here
DB_PASSWORD=your_password_here

# Flask Configuration (Optional - has defaults)
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your_secret_key_here

# Application Configuration (Optional - has defaults)
HOST=127.0.0.1
PORT=5000
```

### 6. Initialize Database Tables

Run the application once to create the tables:
```bash
# Ensure virtual environment is activated
python app.py
```

The database tables will be created automatically when the app starts.

### 7. Create Sample Data (Optional)

If you want sample tennis players for testing:
```bash
python scripts/create_sample_players.py
```

## 🏃‍♂️ Running the Application

### Start the Backend Server
```bash
# Method 1: Using the start script (macOS/Linux)
chmod +x start_server.sh
./start_server.sh

# Method 2: Direct Python execution
python app.py

# Method 3: Using Flask command
export FLASK_APP=app.py  # Linux/macOS
set FLASK_APP=app.py     # Windows
flask run
```

### Access the Application
Open your web browser and navigate to:
- **Main Application:** http://localhost:5000
- **Health Check:** http://localhost:5000/api/health
- **Players Page:** http://localhost:5000/players
- **Matches Page:** http://localhost:5000/matches

## 📁 Project Structure

```
TennisSimulation/
├── app.py                    # Main Flask application
├── requirements.txt          # Python dependencies
├── start_server.sh          # Server startup script
├── .env                     # Environment variables (create this)
├── backend/
│   ├── config/              # Database and app configuration
│   ├── models/              # Data models (Player, Match, etc.)
│   ├── routes/              # API endpoints
│   └── services/            # Business logic services
├── frontend/                # HTML, CSS, JavaScript files
├── scripts/                 # Utility scripts
└── venv/                    # Virtual environment (created during setup)
```

## 🔧 Common Issues and Solutions

### Issue: "ModuleNotFoundError"
**Solution:** Ensure virtual environment is activated and dependencies are installed:
```bash
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

### Issue: Database Connection Error
**Solutions:**
1. Check if PostgreSQL is running
2. Verify database credentials in `.env` file
3. Ensure database and user exist
4. Test connection: `psql -h localhost -U your_username -d tennis_simulation` (replace `your_username` with your actual DB_USER)

### Issue: "Permission Denied" on start_server.sh
**Solution:**
```bash
chmod +x start_server.sh
```

### Issue: Port 5000 Already in Use
**Solution:** Either:
1. Kill the process using port 5000: `lsof -ti:5000 | xargs kill -9`
2. Or change the port in `.env` file: `PORT=5001`

## 🧪 Testing the Setup

### 1. Test Health Endpoint
```bash
curl http://localhost:5000/api/health
```
Should return: `{"status": "healthy", "database": "connected"}`

### 2. Test Player Creation
```bash
curl -X POST http://localhost:5000/api/players \
  -H "Content-Type: application/json" \
  -d '{"first_name": "Test", "last_name": "Player", "country": "USA", "handedness": "RIGHT", "backhand": "TWO_HANDED"}'
```

### 3. Test Frontend
Visit http://localhost:5000 and try:
- Creating a player
- Creating a match between two players
- Viewing the match results

## 🔄 Development Workflow

### Daily Development
```bash
# 1. Activate virtual environment
source venv/bin/activate

# 2. Start the server
python app.py

# 3. Make your changes...

# 4. Deactivate when done
deactivate
```

### Database Reset (if needed)
```bash
# Drop all tables and recreate
python scripts/drop_tables.py

# Recreate sample data
python scripts/create_sample_players.py
```

## 📚 Additional Resources

- **Flask Documentation:** https://flask.palletsprojects.com/
- **PostgreSQL Documentation:** https://www.postgresql.org/docs/
- **psycopg2 Documentation:** https://www.psycopg.org/docs/

## 🆘 Getting Help

If you encounter issues:
1. Check the console output for error messages
2. Verify all prerequisites are installed
3. Ensure the virtual environment is activated
4. Check database connection and credentials
5. Review the application logs in the terminal

---

**Happy Coding! 🎾**
