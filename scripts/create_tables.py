#!/usr/bin/env python3
"""
Script to create all database tables for the Tennis Simulation application.
Run this script to initialize your database schema.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.config.database import DatabaseConfig

def main():
    """Create all database tables."""
    try:
        print("Initializing database connection...")
        db_config = DatabaseConfig()

        print("Creating database tables...")
        db_config.create_tables()

        print("Database tables created successfully!")
        print("You can now run the application and create players.")

    except Exception as e:
        print(f"Error creating database tables: {e}")
        return 1

    return 0

if __name__ == "__main__":
    exit(main())
