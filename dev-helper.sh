#!/bin/bash

# Tennis Simulation Development Helper Script
# Usage: ./dev-helper.sh [command]

set -e  # Exit on any error

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Helper functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python 3 is available
check_python() {
    if ! command -v python3 &> /dev/null; then
        log_error "python3 is not installed or not in PATH"
        exit 1
    fi
    log_info "Python version: $(python3 --version)"
}

# Check if PostgreSQL is running
check_postgres() {
    if ! command -v pg_isready &> /dev/null; then
        log_warning "pg_isready not found. Make sure PostgreSQL is installed."
        return 1
    fi
    
    if pg_isready -h localhost -p 5432 &> /dev/null; then
        log_success "PostgreSQL is running"
        return 0
    else
        log_error "PostgreSQL is not running or not accessible"
        return 1
    fi
}

# Setup virtual environment
setup_venv() {
    log_info "Setting up virtual environment..."
    
    if [ ! -d "venv" ]; then
        log_info "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    log_info "Activating virtual environment..."
    source venv/bin/activate
    
    log_info "Installing dependencies..."
    pip install -r requirements.txt
    
    log_success "Virtual environment setup complete"
}

# Start the development server
start_server() {
    log_info "Starting Tennis Simulation server..."
    
    check_python
    
    if [ ! -d "venv" ]; then
        log_warning "Virtual environment not found. Setting up..."
        setup_venv
    fi
    
    log_info "Activating virtual environment..."
    source venv/bin/activate
    
    # Check if server is already running
    if lsof -i :5001 &> /dev/null; then
        log_warning "Port 5001 is already in use. Server might already be running."
        log_info "Visit: http://127.0.0.1:5001"
        return 1
    fi
    
    log_info "Starting Flask server on port 5001..."
    export FLASK_APP=app.py
    export FLASK_ENV=development
    export FLASK_DEBUG=1
    
    python3 app.py
}

# Setup database
setup_db() {
    log_info "Setting up database..."
    
    check_python
    check_postgres || {
        log_error "PostgreSQL is required but not running. Please start PostgreSQL first."
        exit 1
    }
    
    source venv/bin/activate
    
    log_info "Creating database tables..."
    python3 scripts/create_tables.py
    
    log_info "Creating sample players..."
    python3 scripts/create_sample_players.py
    
    log_success "Database setup complete"
}

# Run tests
run_tests() {
    log_info "Running tests..."
    
    check_python
    source venv/bin/activate
    
    if [ -f "tests/test_point_by_point.py" ]; then
        python3 -m pytest tests/test_point_by_point.py -v
    fi
    
    if [ -f "debug_tiebreak.py" ]; then
        log_info "Running tiebreak debug script..."
        python3 debug_tiebreak.py
    fi
    
    log_success "Tests completed"
}

# Show project status
show_status() {
    log_info "Tennis Simulation Project Status"
    echo "=================================="
    
    # Python version
    check_python
    
    # PostgreSQL status
    check_postgres
    
    # Virtual environment
    if [ -d "venv" ]; then
        log_success "Virtual environment exists"
    else
        log_warning "Virtual environment not found"
    fi
    
    # Server status
    if lsof -i :5001 &> /dev/null; then
        log_success "Server is running on port 5001"
        log_info "Visit: http://127.0.0.1:5001"
    else
        log_info "Server is not running"
    fi
    
    # Database connection
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
        if python3 -c "from backend.config.database import DatabaseConfig; DatabaseConfig()" &> /dev/null; then
            log_success "Database connection successful"
        else
            log_warning "Database connection failed"
        fi
    fi
}

# Clean up processes
cleanup() {
    log_info "Cleaning up..."
    
    # Kill any Flask processes
    pkill -f "python3 app.py" 2>/dev/null || true
    
    log_success "Cleanup complete"
}

# Show help
show_help() {
    echo "Tennis Simulation Development Helper"
    echo "Usage: ./dev-helper.sh [command]"
    echo ""
    echo "Commands:"
    echo "  start        Start the development server"
    echo "  setup        Setup virtual environment and dependencies"
    echo "  setup-db     Setup database tables and sample data"
    echo "  test         Run tests and debug scripts"
    echo "  status       Show project status"
    echo "  cleanup      Clean up running processes"
    echo "  help         Show this help message"
    echo ""
    echo "Examples:"
    echo "  ./dev-helper.sh start"
    echo "  ./dev-helper.sh setup-db"
    echo "  ./dev-helper.sh status"
}

# Main script logic
case "${1:-help}" in
    "start")
        start_server
        ;;
    "setup")
        setup_venv
        ;;
    "setup-db")
        setup_db
        ;;
    "test")
        run_tests
        ;;
    "status")
        show_status
        ;;
    "cleanup")
        cleanup
        ;;
    "help"|*)
        show_help
        ;;
esac
