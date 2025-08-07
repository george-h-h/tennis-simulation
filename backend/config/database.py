import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
import os
import threading

class DatabaseConfig:
    """Database configuration and connection management with connection pooling."""

    _instance = None
    _lock = threading.Lock()
    _connection_pool = None

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(DatabaseConfig, cls).__new__(cls)
                    cls._instance._initialize_pool()
        return cls._instance

    def _initialize_pool(self):
        """Initialize the connection pool."""
        try:
            # Database configuration - using your actual credentials
            db_config = {
                'host': os.getenv('DB_HOST', 'localhost'),
                'port': os.getenv('DB_PORT', '5432'),
                'database': os.getenv('DB_NAME', 'tennis_simulation'),
                'user': os.getenv('DB_USER', 'george.hett'),
                'password': os.getenv('DB_PASSWORD', '')
            }

            # Create connection pool
            self._connection_pool = psycopg2.pool.ThreadedConnectionPool(
                minconn=2,  # Minimum connections
                maxconn=10, # Maximum connections
                cursor_factory=RealDictCursor,
                **db_config
            )

            print("Database connection pool initialized successfully")

        except Exception as e:
            print(f"Failed to initialize database connection pool: {e}")
            raise

    def get_connection(self):
        """Get a connection from the pool."""
        if self._connection_pool is None:
            raise Exception("Database connection pool not initialized")

        try:
            connection = self._connection_pool.getconn()
            if connection is None:
                raise Exception("Unable to get connection from pool")
            return connection
        except Exception as e:
            raise Exception(f"Failed to get database connection: {e}")

    def return_connection(self, connection):
        """Return a connection to the pool."""
        if self._connection_pool and connection:
            self._connection_pool.putconn(connection)

    def close_all_connections(self):
        """Close all connections in the pool."""
        if self._connection_pool:
            self._connection_pool.closeall()
            self._connection_pool = None

    def create_tables(self):
        """Create all necessary database tables."""
        connection = None
        try:
            connection = self.get_connection()
            cursor = connection.cursor()

            # Create players table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS players (
                    id SERIAL PRIMARY KEY,
                    first_name VARCHAR(100) NOT NULL,
                    last_name VARCHAR(100) NOT NULL,
                    country VARCHAR(100) NOT NULL,
                    handedness VARCHAR(10) CHECK (handedness IN ('LEFT', 'RIGHT')),
                    backhand VARCHAR(15) CHECK (backhand IN ('ONE_HANDED', 'TWO_HANDED')),
                    serve_rating INTEGER CHECK (serve_rating >= 0 AND serve_rating <= 100) DEFAULT 75,
                    return_rating INTEGER CHECK (return_rating >= 0 AND return_rating <= 100) DEFAULT 75,
                    forehand_rating INTEGER CHECK (forehand_rating >= 0 AND forehand_rating <= 100) DEFAULT 75,
                    backhand_rating INTEGER CHECK (backhand_rating >= 0 AND backhand_rating <= 100) DEFAULT 75,
                    volley_rating INTEGER CHECK (volley_rating >= 0 AND volley_rating <= 100) DEFAULT 75,
                    power_rating INTEGER CHECK (power_rating >= 0 AND power_rating <= 100) DEFAULT 75,
                    feel_rating INTEGER CHECK (feel_rating >= 0 AND feel_rating <= 100) DEFAULT 75,
                    speed_rating INTEGER CHECK (speed_rating >= 0 AND speed_rating <= 100) DEFAULT 75,
                    clutch_rating INTEGER CHECK (clutch_rating >= 0 AND clutch_rating <= 100) DEFAULT 75,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(first_name, last_name)
                )
            """)

            # Create matches table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS matches (
                    id SERIAL PRIMARY KEY,
                    player1_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    player2_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    winner_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    match_format VARCHAR(20) DEFAULT 'BEST_OF_3',
                    surface VARCHAR(20) DEFAULT 'HARD',
                    tournament VARCHAR(200),
                    round VARCHAR(50),
                    date DATE DEFAULT CURRENT_DATE,
                    duration_minutes INTEGER,
                    is_completed BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    CHECK (player1_id != player2_id)
                )
            """)

            # Create sets table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sets (
                    id SERIAL PRIMARY KEY,
                    match_id INTEGER REFERENCES matches(id) ON DELETE CASCADE,
                    set_number INTEGER NOT NULL,
                    player1_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    player2_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    player1_games INTEGER DEFAULT 0,
                    player2_games INTEGER DEFAULT 0,
                    winner_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    is_completed BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(match_id, set_number)
                )
            """)

            # Create games table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS games (
                    id SERIAL PRIMARY KEY,
                    set_id INTEGER REFERENCES sets(id) ON DELETE CASCADE,
                    game_number INTEGER NOT NULL,
                    player1_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    player2_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    server_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    player1_points INTEGER DEFAULT 0,
                    player2_points INTEGER DEFAULT 0,
                    winner_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    is_completed BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(set_id, game_number)
                )
            """)

            # Create tiebreaks table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tiebreaks (
                    id SERIAL PRIMARY KEY,
                    set_id INTEGER REFERENCES sets(id) ON DELETE CASCADE,
                    player1_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    player2_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    server_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    player1_points INTEGER DEFAULT 0,
                    player2_points INTEGER DEFAULT 0,
                    winner_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    is_completed BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create points table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS points (
                    id SERIAL PRIMARY KEY,
                    game_id INTEGER REFERENCES games(id) ON DELETE CASCADE,
                    tiebreak_id INTEGER REFERENCES tiebreaks(id) ON DELETE CASCADE,
                    point_number INTEGER NOT NULL,
                    player1_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    player2_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    server_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    winner_id INTEGER REFERENCES players(id) ON DELETE CASCADE,
                    serve_number INTEGER CHECK (serve_number IN (1, 2)) DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    CHECK ((game_id IS NOT NULL AND tiebreak_id IS NULL) OR (game_id IS NULL AND tiebreak_id IS NOT NULL))
                )
            """)

            connection.commit()
            print("✅ All database tables created successfully!")

        except Exception as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to create tables: {e}")
        finally:
            if connection:
                cursor.close()
                self.return_connection(connection)
