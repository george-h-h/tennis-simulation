# Tennis Simulation 🎾

A comprehensive tennis match simulation system with point-by-point tracking, detailed statistics, and interactive match playback.

## Quick Start

For developers and AI assistants, use the development helper script:

```bash
# Check project status
./dev-helper.sh status

# Setup environment and start server
./dev-helper.sh setup
./dev-helper.sh start

# Setup database with sample data
./dev-helper.sh setup-db
```

## For AI Assistants

⚠️ **Important**: This project uses `python3` (not `python`) on macOS/Linux systems.

### Quick Commands Reference
```bash
# Start server (recommended method)
./dev-helper.sh start

# Alternative server start
source venv/bin/activate && python3 app.py

# Check if server is running
lsof -i :5001

# Database operations
python3 scripts/create_tables.py
python3 scripts/create_sample_players.py

# Debugging
python3 debug_tiebreak.py
```

### Common Issues
1. **Python command not found**: Use `python3` instead of `python`
2. **Server won't start**: Check if port 5001 is in use with `lsof -i :5001`
3. **Database errors**: Ensure PostgreSQL is running with `pg_isready`
4. **Permission errors**: Make scripts executable with `chmod +x script.sh`

See `DEVELOPMENT_GUIDE.md` for detailed setup instructions.

## Features

- **Match Simulation**: Complete tennis matches with realistic scoring
- **Point-by-Point Tracking**: Detailed point progression with serve types
- **Tiebreak Support**: Full tiebreak simulation and display
- **Player Management**: Create and manage tennis players with ratings
- **Match Statistics**: Serve percentages, break point conversions, and more
- **Interactive Display**: View match breakdowns with game-by-game results

## Technology Stack

- **Backend**: Python 3.8+, Flask, PostgreSQL
- **Frontend**: Vanilla JavaScript, HTML5, CSS3
- **Database**: PostgreSQL with connection pooling

## Project Structure

```
├── app.py                 # Flask application entry point
├── dev-helper.sh         # Development utility script
├── DEVELOPMENT_GUIDE.md  # Detailed development instructions
├── backend/              # Python backend code
├── frontend/             # HTML/CSS/JavaScript frontend
├── scripts/              # Database and utility scripts
└── tests/                # Test files
```

## API Endpoints

- `GET /api/matches` - List all matches
- `GET /api/matches/{id}` - Get detailed match data
- `POST /api/matches` - Create new match
- `GET /api/players` - List all players
- `POST /api/players` - Create new player

## Development

1. **Setup**: Run `./dev-helper.sh setup` to create virtual environment
2. **Database**: Run `./dev-helper.sh setup-db` to initialize database
3. **Start**: Run `./dev-helper.sh start` to start the development server
4. **Test**: Visit `http://127.0.0.1:5001` to access the application

## Contributing

1. Check the `DEVELOPMENT_GUIDE.md` for detailed setup instructions
2. Use the `dev-helper.sh` script for common tasks
3. Follow the established code structure and naming conventions
4. Test your changes with the provided debugging scripts

## License

This project is for educational and demonstration purposes.
