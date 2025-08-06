#!/usr/bin/env python3
"""
Script to drop all tennis simulation database tables automatically.
This will allow them to be recreated with the updated schema including server support.
"""

import os
import sys

# Add the parent directory to the Python path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.config.database import DatabaseConfig

def drop_all_tables():
    """Drop all tennis simulation tables automatically in the correct order (respecting foreign keys)."""

    db_config = DatabaseConfig()

    try:
        connection = db_config.get_connection()
        cursor = connection.cursor()

        print("🗑️  Dropping all tennis simulation tables...")

        # Drop tables in reverse order of dependencies (child tables first)
        tables_to_drop = [
            'points',      # References games and tiebreaks
            'tiebreaks',   # References sets and players
            'games',       # References sets and players
            'sets',        # References matches and players
            'matches',     # References players
            'players'      # Base table
        ]

        for table in tables_to_drop:
            try:
                cursor.execute(f"DROP TABLE IF EXISTS {table} CASCADE")
                print(f"✅ Dropped table: {table}")
            except Exception as e:
                print(f"⚠️  Warning dropping {table}: {e}")

        connection.commit()
        print("🎾 All tennis simulation tables dropped successfully!")
        print("💡 Tables will be recreated with server_id columns when server restarts")

    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals():
            connection.close()

    return True

if __name__ == "__main__":
    print("🚨 Automatically dropping ALL tennis simulation data...")
    print("This includes all players, matches, sets, games, and points.")
    print()

    success = drop_all_tables()
    if success:
        print()
        print("🔄 Next steps:")
        print("1. Restart your server with 'python app.py'")
        print("2. Tables will be recreated with server_id columns")
        print("3. You can then create matches with serving functionality")
    else:
        print("❌ Failed to drop tables")
        sys.exit(1)
