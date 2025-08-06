# Tennis Simulation Scripts

This directory contains utility scripts for managing the Tennis Simulation application.

## Available Scripts

### 🗑️ `drop_tables.py`
Drops all database tables to allow clean recreation with updated schema.

**Usage:**
```bash
cd /Users/george.hett/PycharmProjects/TennisSimulation
python scripts/drop_tables.py
```

**When to use:**
- After schema changes that require table recreation
- When you need to reset all data
- Before major database updates

⚠️ **Warning:** This will delete ALL tennis simulation data!

### 🎾 `create_sample_players.py`
Creates professional tennis players in the database for testing.

**Usage:**
```bash
cd /Users/george.hett/PycharmProjects/TennisSimulation
python scripts/create_sample_players.py
```

**Players included:**
- Carlos Alcaraz (Spain)
- Jannik Sinner (Italy) 
- Novak Djokovic (Serbia)
- Jack Draper (United Kingdom)
- Alexander Zverev (Germany)
- Daniil Medvedev (Russia)
- Stefanos Tsitsipas (Greece) 
- Casper Ruud (Norway)
- Taylor Fritz (United States)
- Grigor Dimitrov (Bulgaria)
- Andrey Rublev (Russia)

**Options:**
1. **Direct database** (recommended) - Works without server running
2. **Via API** - Requires server to be running, tests API endpoints

## Running Scripts

All scripts should be run from the project root directory:

```bash
# Navigate to project root
cd /Users/george.hett/PycharmProjects/TennisSimulation

# Run any script
python scripts/<script_name>.py
```

## Script Development

When creating new scripts:
1. Place them in this `scripts/` directory
2. Add proper import path resolution:
   ```python
   import os
   import sys
   sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
   ```
3. Update this README with documentation
4. Make scripts executable: `chmod +x scripts/<script_name>.py`
