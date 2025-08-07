import psycopg2
from backend.config.database import DatabaseConfig
from backend.models.player import Player

class PlayerService:
    """Service class for player database operations with connection pooling."""

    def __init__(self):
        self.db_config = DatabaseConfig()

    def get_all_players(self):
        """Get all players from the database with optimized connection handling."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                SELECT id, first_name, last_name, country, handedness, backhand,
                       serve_rating, return_rating, forehand_rating, backhand_rating, volley_rating,
                       power_rating, feel_rating, speed_rating, clutch_rating
                FROM players 
                ORDER BY last_name, first_name
            """)
            rows = cursor.fetchall()

            players = []
            for row in rows:
                player = Player(
                    player_id=row['id'],
                    first_name=row['first_name'],
                    last_name=row['last_name'],
                    country=row['country'],
                    handedness=row['handedness'],
                    backhand=row['backhand'],
                    serve_rating=row['serve_rating'],
                    return_rating=row['return_rating'],
                    forehand_rating=row['forehand_rating'],
                    backhand_rating=row['backhand_rating'],
                    volley_rating=row['volley_rating'],
                    power_rating=row['power_rating'],
                    feel_rating=row['feel_rating'],
                    speed_rating=row['speed_rating'],
                    clutch_rating=row['clutch_rating']
                )
                players.append(player)

            cursor.close()
            return players
        except psycopg2.Error as e:
            raise Exception(f"Failed to get players: {e}")
        finally:
            if connection:
                self.db_config.return_connection(connection)

    def get_player_by_id(self, player_id):
        """Get a specific player by ID with optimized connection handling."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                SELECT id, first_name, last_name, country, handedness, backhand,
                       serve_rating, return_rating, forehand_rating, backhand_rating, volley_rating,
                       power_rating, feel_rating, speed_rating, clutch_rating
                FROM players 
                WHERE id = %s
            """, (player_id,))
            row = cursor.fetchone()

            cursor.close()

            if row:
                return Player(
                    player_id=row['id'],
                    first_name=row['first_name'],
                    last_name=row['last_name'],
                    country=row['country'],
                    handedness=row['handedness'],
                    backhand=row['backhand'],
                    serve_rating=row['serve_rating'],
                    return_rating=row['return_rating'],
                    forehand_rating=row['forehand_rating'],
                    backhand_rating=row['backhand_rating'],
                    volley_rating=row['volley_rating'],
                    power_rating=row['power_rating'],
                    feel_rating=row['feel_rating'],
                    speed_rating=row['speed_rating'],
                    clutch_rating=row['clutch_rating']
                )
            return None
        except psycopg2.Error as e:
            raise Exception(f"Failed to get player: {e}")
        finally:
            if connection:
                self.db_config.return_connection(connection)

    def create_player(self, first_name, last_name, country, handedness, backhand,
                     serve_rating=75, return_rating=75, forehand_rating=75, backhand_rating=75,
                     volley_rating=75, power_rating=75, feel_rating=75, speed_rating=75, clutch_rating=75):
        """Create a new player with optimized connection handling and optional skill ratings."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO players (first_name, last_name, country, handedness, backhand,
                                   serve_rating, return_rating, forehand_rating, backhand_rating, 
                                   volley_rating, power_rating, feel_rating, speed_rating, clutch_rating)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id, first_name, last_name, country, handedness, backhand,
                         serve_rating, return_rating, forehand_rating, backhand_rating, volley_rating,
                         power_rating, feel_rating, speed_rating, clutch_rating
            """, (
                first_name, last_name, country, handedness, backhand,
                serve_rating, return_rating, forehand_rating, backhand_rating,
                volley_rating, power_rating, feel_rating, speed_rating, clutch_rating
            ))

            row = cursor.fetchone()
            connection.commit()
            cursor.close()

            return Player(
                player_id=row['id'],
                first_name=row['first_name'],
                last_name=row['last_name'],
                country=row['country'],
                handedness=row['handedness'],
                backhand=row['backhand'],
                serve_rating=row['serve_rating'],
                return_rating=row['return_rating'],
                forehand_rating=row['forehand_rating'],
                backhand_rating=row['backhand_rating'],
                volley_rating=row['volley_rating'],
                power_rating=row['power_rating'],
                feel_rating=row['feel_rating'],
                speed_rating=row['speed_rating'],
                clutch_rating=row['clutch_rating']
            )
        except psycopg2.Error as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to create player: {e}")
        finally:
            if connection:
                self.db_config.return_connection(connection)

    def update_player(self, player_id, first_name, last_name, country, handedness, backhand,
                     serve_rating=None, return_rating=None, forehand_rating=None, backhand_rating=None,
                     volley_rating=None, power_rating=None, feel_rating=None, speed_rating=None, clutch_rating=None):
        """Update an existing player with optional skill ratings."""
        # Validate handedness
        if handedness not in ['LEFT', 'RIGHT']:
            raise ValueError("Handedness must be either 'LEFT' or 'RIGHT'")

        # Validate backhand
        if backhand not in ['ONE_HANDED', 'TWO_HANDED']:
            raise ValueError("Backhand must be either 'ONE_HANDED' or 'TWO_HANDED'")

        # Validate skill ratings if provided
        skill_ratings = [serve_rating, return_rating, forehand_rating, backhand_rating,
                        volley_rating, power_rating, feel_rating, speed_rating, clutch_rating]
        for rating in skill_ratings:
            if rating is not None and not (0 <= rating <= 100):
                raise ValueError("Skill ratings must be between 0 and 100")

        connection = self.db_config.get_connection()
        try:
            cursor = connection.cursor()

            # Build dynamic update query based on provided skill ratings
            update_fields = ["first_name = %s", "last_name = %s", "country = %s", "handedness = %s", "backhand = %s"]
            values = [first_name, last_name, country, handedness, backhand]

            if serve_rating is not None:
                update_fields.append("serve_rating = %s")
                values.append(serve_rating)
            if return_rating is not None:
                update_fields.append("return_rating = %s")
                values.append(return_rating)
            if forehand_rating is not None:
                update_fields.append("forehand_rating = %s")
                values.append(forehand_rating)
            if backhand_rating is not None:
                update_fields.append("backhand_rating = %s")
                values.append(backhand_rating)
            if volley_rating is not None:
                update_fields.append("volley_rating = %s")
                values.append(volley_rating)
            if power_rating is not None:
                update_fields.append("power_rating = %s")
                values.append(power_rating)
            if feel_rating is not None:
                update_fields.append("feel_rating = %s")
                values.append(feel_rating)
            if speed_rating is not None:
                update_fields.append("speed_rating = %s")
                values.append(speed_rating)
            if clutch_rating is not None:
                update_fields.append("clutch_rating = %s")
                values.append(clutch_rating)

            update_fields.append("updated_at = CURRENT_TIMESTAMP")
            values.append(player_id)

            query = f"""
                UPDATE players 
                SET {', '.join(update_fields)}
                WHERE id = %s
                RETURNING id, first_name, last_name, country, handedness, backhand,
                         serve_rating, return_rating, forehand_rating, backhand_rating, volley_rating,
                         power_rating, feel_rating, speed_rating, clutch_rating
            """

            cursor.execute(query, values)
            row = cursor.fetchone()
            if not row:
                raise Exception("Player not found")

            connection.commit()

            return Player(
                player_id=row['id'],
                first_name=row['first_name'],
                last_name=row['last_name'],
                country=row['country'],
                handedness=row['handedness'],
                backhand=row['backhand'],
                serve_rating=row['serve_rating'],
                return_rating=row['return_rating'],
                forehand_rating=row['forehand_rating'],
                backhand_rating=row['backhand_rating'],
                volley_rating=row['volley_rating'],
                power_rating=row['power_rating'],
                feel_rating=row['feel_rating'],
                speed_rating=row['speed_rating'],
                clutch_rating=row['clutch_rating']
            )
        except psycopg2.IntegrityError as e:
            connection.rollback()
            if 'unique' in str(e).lower():
                raise Exception(f"Player with name '{first_name} {last_name}' already exists")
            else:
                raise Exception(f"Failed to update player: {e}")
        except psycopg2.Error as e:
            connection.rollback()
            raise Exception(f"Failed to update player: {e}")
        finally:
            cursor.close()
            self.db_config.return_connection(connection)

    def delete_player(self, player_id):
        """Delete a player by ID."""
        connection = self.db_config.get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("DELETE FROM players WHERE id = %s", (player_id,))

            if cursor.rowcount == 0:
                raise Exception("Player not found")

            connection.commit()
            return True
        except psycopg2.Error as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to delete player: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def get_players_by_country(self, country):
        """Get all players from a specific country."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                SELECT id, first_name, last_name, country, handedness, backhand 
                FROM players 
                WHERE country = %s
                ORDER BY last_name, first_name
            """, (country,))
            rows = cursor.fetchall()

            players = []
            for row in rows:
                player = Player(
                    player_id=row['id'],
                    first_name=row['first_name'],
                    last_name=row['last_name'],
                    country=row['country'],
                    handedness=row['handedness'],
                    backhand=row['backhand']
                )
                players.append(player)

            return players
        except psycopg2.Error as e:
            raise Exception(f"Failed to get players by country: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def get_countries(self):
        """Get list of all unique countries."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                SELECT DISTINCT country 
                FROM players 
                ORDER BY country
            """)
            rows = cursor.fetchall()

            return [row['country'] for row in rows]
        except psycopg2.Error as e:
            raise Exception(f"Failed to get countries: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def initialize_database(self):
        """Initialize the database by creating necessary tables."""
        self.db_config.create_tables()
