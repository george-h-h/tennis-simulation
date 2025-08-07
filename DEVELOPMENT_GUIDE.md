# Development Guide 🛠️

This guide provides essential information for developers and AI assistants working on the Tennis Simulation project.

## Environment Setup

### Python Version
- **Required**: Python 3.8 or higher
- **Command**: Use `python3` (not `python`) on macOS/Linux systems
- **Virtual Environment**: Project uses `venv` located in `./venv/`

### Database
- **Type**: PostgreSQL
- **Database Name**: `tennis_simulation`
- **Default User**: `george.hett`
- **Host**: `localhost:5432`

### Environment Variables
Create a `.env` file in the project root:
```bash
DB_HOST=localhost
DB_PORT=5432
DB_NAME=tennis_simulation
DB_USER=george.hett
DB_PASSWORD=
FLASK_APP=app.py
FLASK_ENV=development
FLASK_DEBUG=1
```

## Quick Start Commands

### 1. Start the Development Server
```bash
# Method 1: Using the startup script (recommended)
./start_server.sh

# Method 2: Manual startup
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

### 2. Database Operations
```bash
# Create tables
python3 scripts/create_tables.py

# Create sample players
python3 scripts/create_sample_players.py

# Drop all tables (careful!)
python3 scripts/drop_tables.py
```

### 3. Testing
```bash
# Run specific tests
python3 -m pytest tests/test_point_by_point.py

# Debug tiebreak functionality
python3 debug_tiebreak.py

# Test tiebreak simulation
python3 test_tiebreak_simulation.py
```

## Project Structure

```
├── app.py                 # Flask application entry point
├── backend/               # Backend Python code
│   ├── config/           # Database and app configuration
│   ├── models/           # Data models (Player, Match, Game, etc.)
│   ├── routes/           # API endpoints
│   └── services/         # Business logic
├── frontend/             # Frontend HTML/CSS/JS
│   ├── js/              # JavaScript modules
│   ├── css/             # Stylesheets
│   └── *.html           # Page templates
├── scripts/             # Utility scripts
└── tests/               # Test files
```

## Common Development Tasks

### Adding New Features
1. **Backend**: Add models → services → routes
2. **Frontend**: Update HTML → add JS logic → style with CSS
3. **Database**: Create migration scripts if needed

### Debugging Match Display Issues
1. Check browser console for JavaScript errors
2. Verify API endpoints return expected data structure
3. Use debugging scripts: `debug_tiebreak.py`
4. Check database data integrity

### API Endpoints
- `GET /api/matches` - List all matches
- `GET /api/matches/{id}` - Get specific match with detailed data
- `POST /api/matches` - Create new match
- `DELETE /api/matches/{id}` - Delete match
- `GET /api/players` - List all players
- `POST /api/players` - Create new player

## Troubleshooting

### Server Won't Start
1. Check if port 5001 is already in use: `lsof -i :5001`
2. Verify PostgreSQL is running: `pg_isready`
3. Check virtual environment: `which python3`

### Database Connection Issues
1. Verify PostgreSQL service is running
2. Check database exists: `psql -l | grep tennis_simulation`
3. Verify user permissions

### Frontend Issues
1. Check browser developer tools console
2. Verify API responses in Network tab
3. Clear browser cache if CSS/JS not updating

## File Naming Conventions
- **Python**: `snake_case.py`
- **JavaScript**: `PascalCase.js` for classes, `camelCase.js` for utilities
- **HTML**: `kebab-case.html`
- **CSS**: `kebab-case.css`

## Git Workflow
1. Work on feature branches
2. Test locally before committing
3. Use descriptive commit messages
4. Keep commits focused and atomic

## For AI Assistants

### Project Context
This is a tennis simulation system with:
- **Frontend**: Vanilla JavaScript with match display components
- **Backend**: Flask API with PostgreSQL database
- **Key Feature**: Point-by-point match tracking with tiebreak support
- **Main Issue Area**: Match breakdown display (`MatchManager.js` and match detail APIs)

### Preferred Commands
- Use `python3` instead of `python`
- Use `./dev-helper.sh start` for reliable server startup (not `./start_server.sh`)
- Use `./dev-helper.sh status` to check environment before starting work
- Check for existing terminals before starting new processes

### Recent Fixes & Known Issues
- **Fixed (Aug 2025)**: Match breakdown "POINT BY POINT" tab now shows content by default
- **Fixed (Aug 2025)**: Backend `get_match_by_id()` now includes detailed set/game data
- **Fixed (Aug 2025)**: Frontend `showTabContent()` regenerates content when tab is clicked
- **Watch Out For**: Empty match data causing blank displays - check browser console first

### Testing Approach
1. Start server in background if needed
2. Open browser to test functionality
3. Check console logs for errors
4. Use debugging scripts for data verification

### Common Pitfalls
- Don't assume `python` command exists (use `python3`)
- Virtual environment must be activated for pip operations
- PostgreSQL must be running for database operations
- Check file permissions for shell scripts (`chmod +x`)
- **NEW**: Use `./dev-helper.sh` instead of `./start_server.sh` for better error handling
- **NEW**: Always check `./dev-helper.sh status` before making changes

## Quick Reference

### Important Files to Check When Debugging
- `app.py` - Server configuration
- `backend/config/database.py` - Database connection
- `frontend/js/MatchManager.js` - Match display logic
- `backend/services/match_service.py` - Match business logic

### Key Dependencies
- Flask (web framework)
- psycopg2 (PostgreSQL adapter)
- No frontend framework (vanilla JS)

### Default URLs
- Development Server: `http://127.0.0.1:5001`
- Matches Page: `http://127.0.0.1:5001/matches`
- Players Page: `http://127.0.0.1:5001/players`
- Dashboard: `http://127.0.0.1:5001/dashboard`
