import psycopg2
from backend.config.database import DatabaseConfig
from backend.models.set import Set
from backend.services.game_service import GameService

class SetService:
    """Service class for set database operations."""

    def __init__(self):
        self.db_config = DatabaseConfig()
        self.game_service = GameService()

    def create_sets_for_match(self, match_obj, player1, player2):
        """Create and save all sets for a match, returning the populated match object."""
        connection = self.db_config.get_connection()
        try:
            cursor = connection.cursor()

            # The match should already be simulated with proper serving logic
            # All games and points already have correct servers assigned

            # Insert each set and its games into database
            for i, set_obj in enumerate(match_obj.sets):
                # Insert set
                cursor.execute("""
                    INSERT INTO sets (match_id, player1_id, player2_id, winner_id, set_number, in_progress) 
                    VALUES (%s, %s, %s, %s, %s, %s) 
                    RETURNING id
                """, (match_obj.id, player1.id, player2.id, set_obj.winner.id, i + 1, set_obj.in_progress))

                set_id = cursor.fetchone()['id']
                set_obj.id = set_id
                set_obj.match_id = match_obj.id

                # Create games for this set - no need to pass match history anymore
                # since serving logic is already handled in the simulation
                self.game_service.create_games_for_set_with_connection(
                    set_obj, player1, player2, connection, cursor
                )

                # If this set has a tiebreak, handle it
                if set_obj.tiebreak:
                    from backend.services.tiebreak_service import TiebreakService
                    from backend.services.point_service import PointService

                    # Insert tiebreak with first_server_id
                    cursor.execute("""
                        INSERT INTO tiebreaks (set_id, player1_id, player2_id, winner_id, first_server_id, in_progress) 
                        VALUES (%s, %s, %s, %s, %s, %s) 
                        RETURNING id
                    """, (set_id, player1.id, player2.id, set_obj.tiebreak.winner.id, set_obj.tiebreak.first_server.id, set_obj.tiebreak.in_progress))

                    tiebreak_id = cursor.fetchone()['id']
                    set_obj.tiebreak.id = tiebreak_id
                    set_obj.tiebreak.set_id = set_id

                    # Create points for the tiebreak
                    point_service = PointService()
                    point_service.create_points_for_tiebreak_with_connection(set_obj.tiebreak, player1, player2, connection, cursor)

            connection.commit()
            return match_obj

        except psycopg2.Error as e:
            connection.rollback()
            raise Exception(f"Failed to create sets: {e}")
        finally:
            cursor.close()
            if connection:
                self.db_config.return_connection(connection)

    def get_sets_for_match(self, match_id, player1, player2):
        """Load all sets for a specific match with their games."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                SELECT 
                    s.id as set_id,
                    s.set_number,
                    s.in_progress,
                    w.id as winner_id, w.first_name as winner_first_name, w.last_name as winner_last_name, w.country as winner_country,
                    w.handedness as winner_handedness, w.backhand as winner_backhand
                FROM sets s
                LEFT JOIN players w ON s.winner_id = w.id
                WHERE s.match_id = %s
                ORDER BY s.set_number
            """, (match_id,))
            rows = cursor.fetchall()

            sets = []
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

                set_obj = Set(
                    set_id=row['set_id'],
                    player1=player1,
                    player2=player2,
                    winner=winner,
                    match_id=match_id
                )

                # Set the in_progress field from database
                set_obj.in_progress = row['in_progress']

                # Load games for this set using GameService
                set_obj.games = self.game_service.get_games_for_set(row['set_id'], player1, player2)

                # Load tiebreak for this set if it exists
                from backend.services.tiebreak_service import TiebreakService
                tiebreak_service = TiebreakService()
                tiebreaks = tiebreak_service.get_tiebreaks_by_set_id(row['set_id'])
                if tiebreaks:
                    set_obj.tiebreak = tiebreaks[0]  # There should only be one tiebreak per set

                # If set is in progress, set current_game
                if set_obj.in_progress and set_obj.games:
                    # Find the last incomplete game or None if all complete
                    for game in reversed(set_obj.games):
                        if game.in_progress:
                            set_obj.current_game = game
                            break

                sets.append(set_obj)

            return sets
        except psycopg2.Error as e:
            raise Exception(f"Failed to load sets: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def delete_sets_for_match(self, match_id):
        """Delete all sets for a specific match (games will be deleted via cascade)."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("DELETE FROM sets WHERE match_id = %s", (match_id,))
            connection.commit()
            cursor.close()
            return True
        except psycopg2.Error as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to delete sets: {e}")
        finally:
            if connection:
                self.db_config.return_connection(connection)

    def _save_set_to_database(self, set_obj, cursor):
        """Save a new set to the database during point-by-point simulation."""
        try:
            # Insert set into database
            cursor.execute("""
                INSERT INTO sets (match_id, player1_id, player2_id, winner_id, set_number, in_progress) 
                VALUES (%s, %s, %s, %s, %s, %s) 
                RETURNING id
            """, (
                set_obj.match_id,
                set_obj.player1.id,
                set_obj.player2.id,
                set_obj.winner.id if set_obj.winner else None,
                set_obj.set_number,
                set_obj.in_progress
            ))

            set_id = cursor.fetchone()['id']
            set_obj.id = set_id

            # Save current game if it exists
            if set_obj.current_game:
                # Ensure the game has the correct set_id before saving
                set_obj.current_game.set_id = set_id
                self.game_service._save_game_to_database(set_obj.current_game, cursor)

            # Save current tiebreak if it exists
            if set_obj.current_tiebreak:
                # Ensure the tiebreak has the correct set_id before saving
                set_obj.current_tiebreak.set_id = set_id
                self._save_tiebreak_to_database(set_obj.current_tiebreak, cursor)

            # Save all completed games
            for game in set_obj.games:
                if not game.id:
                    # Ensure the game has the correct set_id before saving
                    game.set_id = set_id
                    self.game_service._save_game_to_database(game, cursor)

        except Exception as e:
            raise Exception(f"Failed to save set to database: {e}")

    def _update_set_in_database(self, set_obj, cursor):
        """Update an existing set in the database during point-by-point simulation."""
        try:
            # Update set
            cursor.execute("""
                UPDATE sets 
                SET winner_id = %s, in_progress = %s 
                WHERE id = %s
            """, (
                set_obj.winner.id if set_obj.winner else None,
                set_obj.in_progress,
                set_obj.id
            ))

            # Update current game if it exists
            if set_obj.current_game:
                if set_obj.current_game.id:
                    self.game_service._update_game_in_database(set_obj.current_game, cursor)
                else:
                    self.game_service._save_game_to_database(set_obj.current_game, cursor)

            # Update current tiebreak if it exists
            if set_obj.current_tiebreak:
                if set_obj.current_tiebreak.id:
                    self._update_tiebreak_in_database(set_obj.current_tiebreak, cursor)
                else:
                    self._save_tiebreak_to_database(set_obj.current_tiebreak, cursor)

            # Save any new completed games
            for game in set_obj.games:
                if not game.id:
                    self.game_service._save_game_to_database(game, cursor)

        except Exception as e:
            raise Exception(f"Failed to update set in database: {e}")

    def _save_tiebreak_to_database(self, tiebreak, cursor):
        """Save a tiebreak to the database."""
        try:
            cursor.execute("""
                INSERT INTO tiebreaks (set_id, player1_id, player2_id, winner_id, first_server_id, in_progress) 
                VALUES (%s, %s, %s, %s, %s, %s) 
                RETURNING id
            """, (
                tiebreak.set_id,
                tiebreak.player1.id,
                tiebreak.player2.id,
                tiebreak.winner.id if tiebreak.winner else None,
                tiebreak.first_server.id if tiebreak.first_server else None,
                tiebreak.in_progress
            ))

            tiebreak_id = cursor.fetchone()['id']
            tiebreak.id = tiebreak_id

            # Save all points in the tiebreak
            from backend.services.point_service import PointService
            point_service = PointService()
            for point in tiebreak.points:
                if not point.id:
                    point_service._save_point_to_database(point, cursor)

        except Exception as e:
            raise Exception(f"Failed to save tiebreak to database: {e}")

    def _update_tiebreak_in_database(self, tiebreak, cursor):
        """Update an existing tiebreak in the database."""
        try:
            cursor.execute("""
                UPDATE tiebreaks 
                SET winner_id = %s, in_progress = %s 
                WHERE id = %s
            """, (
                tiebreak.winner.id if tiebreak.winner else None,
                tiebreak.in_progress,
                tiebreak.id
            ))

            # Save any new points
            from backend.services.point_service import PointService
            point_service = PointService()
            for point in tiebreak.points:
                if not point.id:
                    point_service._save_point_to_database(point, cursor)

        except Exception as e:
            raise Exception(f"Failed to update tiebreak in database: {e}")
