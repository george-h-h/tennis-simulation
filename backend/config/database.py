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
