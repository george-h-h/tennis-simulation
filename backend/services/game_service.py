import psycopg2
from backend.config.database import DatabaseConfig
from backend.models.game import Game
from backend.services.point_service import PointService
from backend.services.serving_service import ServingService

class GameService:
    """Service class for game database operations."""

    def __init__(self):
        self.db_config = DatabaseConfig()
        self.point_service = PointService()

    def create_games_for_set_with_connection(self, set_obj, player1, player2, connection, cursor):
        """Create and save all games for a set using an existing database connection/transaction."""
        try:
            # The set should already have games with proper servers assigned from simulation
            # No need for server determination logic here anymore

            # Insert each existing game into database with server information
            for game in set_obj.games:
                cursor.execute("""
                    INSERT INTO games (set_id, player1_id, player2_id, winner_id, server_id, game_number, in_progress) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s) 
                    RETURNING id
                """, (set_obj.id, player1.id, player2.id, game.winner.id, game.server.id, game.game_number, game.in_progress))

                game_id = cursor.fetchone()['id']
                game.id = game_id
                game.set_id = set_obj.id

                # Create points for this game using the same connection/transaction
                self.point_service.create_points_for_game_with_connection(game, player1, player2, connection, cursor)

            return set_obj

        except psycopg2.Error as e:
            raise Exception(f"Failed to create games: {e}")

    def get_games_for_set(self, set_id, player1, player2):
        """Load all games for a specific set."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                SELECT 
                    g.id as game_id,
                    g.game_number,
                    g.in_progress,
                    w.id as winner_id, w.first_name as winner_first_name, w.last_name as winner_last_name, w.country as winner_country,
                    w.handedness as winner_handedness, w.backhand as winner_backhand,
                    s.id as server_id, s.first_name as server_first_name, s.last_name as server_last_name, s.country as server_country,
                    s.handedness as server_handedness, s.backhand as server_backhand
                FROM games g
                LEFT JOIN players w ON g.winner_id = w.id
                LEFT JOIN players s ON g.server_id = s.id
                WHERE g.set_id = %s
                ORDER BY g.game_number
            """, (set_id,))
            rows = cursor.fetchall()

            games = []
            for row in rows:
                winner = None
                if row['winner_id']:
                    from backend.models.player import Player
                    winner = Player(
                        player_id=row['winner_id'],
                        first_name=row['winner_first_name'],
                        last_name=row['winner_last_name'],
                        country=row['winner_country'],
                        handedness=row['winner_handedness'],
                        backhand=row['winner_backhand']
                    )

                server = None
                if row['server_id']:
                    from backend.models.player import Player
                    server = Player(
                        player_id=row['server_id'],
                        first_name=row['server_first_name'],
                        last_name=row['server_last_name'],
                        country=row['server_country'],
                        handedness=row['server_handedness'],
                        backhand=row['server_backhand']
                    )

                game = Game(
                    game_id=row['game_id'],
                    player1=player1,
                    player2=player2,
                    winner=winner,
                    server=server,
                    set_id=set_id,
                    game_number=row['game_number']
                )

                # Set the in_progress field from database
                game.in_progress = row['in_progress']

                # Load points for this game using PointService
                game.points = self.point_service.get_points_for_game(row['game_id'], player1, player2)

                games.append(game)

            cursor.close()
            return games
        except psycopg2.Error as e:
            raise Exception(f"Failed to load games: {e}")
        finally:
            if connection:
                self.db_config.return_connection(connection)

    def delete_games_for_set(self, set_id):
        """Delete all games for a specific set."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("DELETE FROM games WHERE set_id = %s", (set_id,))
            connection.commit()
            cursor.close()
            return True
        except psycopg2.Error as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to delete games: {e}")
        finally:
            if connection:
                self.db_config.return_connection(connection)

    def _save_game_to_database(self, game, cursor):
        """Save a new game to the database during point-by-point simulation."""
        try:
            # Ensure set_id is set - if not, get it from the game's set reference
            if not game.set_id and hasattr(game, 'set_id'):
                # This shouldn't happen, but let's be defensive
                raise ValueError("Game must have set_id before saving to database")

            # Insert game into database
            cursor.execute("""
                INSERT INTO games (set_id, player1_id, player2_id, winner_id, server_id, game_number, in_progress) 
                VALUES (%s, %s, %s, %s, %s, %s, %s) 
                RETURNING id
            """, (
                game.set_id,
                game.player1.id,
                game.player2.id,
                game.winner.id if game.winner else None,
                game.server.id if game.server else None,
                game.game_number,
                game.in_progress
            ))

            game_id = cursor.fetchone()['id']
            game.id = game_id

            # Save all points in the game
            for point in game.points:
                if not point.id:
                    point.game_id = game_id  # Ensure point has the correct game_id
                    self.point_service._save_point_to_database(point, cursor)

        except Exception as e:
            raise Exception(f"Failed to save game to database: {e}")

    def _update_game_in_database(self, game, cursor):
        """Update an existing game in the database during point-by-point simulation."""
        try:
            # Update game
            cursor.execute("""
                UPDATE games 
                SET winner_id = %s, in_progress = %s 
                WHERE id = %s
            """, (
                game.winner.id if game.winner else None,
                game.in_progress,
                game.id
            ))

            # Save any new points
            for point in game.points:
                if not point.id:
                    self.point_service._save_point_to_database(point, cursor)

        except Exception as e:
            raise Exception(f"Failed to update game in database: {e}")
