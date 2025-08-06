from backend.config.database import DatabaseConfig
from backend.models.tiebreak import Tiebreak
from backend.models.player import Player

class TiebreakService:
    """Service class for managing tiebreak operations."""

    def __init__(self):
        self.db_config = DatabaseConfig()

    def create_tiebreak(self, set_id, player1_id, player2_id):
        """Create a new tiebreak."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO tiebreaks (set_id, player1_id, player2_id)
                VALUES (%s, %s, %s)
                RETURNING id
            """, (set_id, player1_id, player2_id))

            tiebreak_id = cursor.fetchone()['id']
            connection.commit()
            cursor.close()

            # Return the created tiebreak
            return self.get_tiebreak_by_id(tiebreak_id)

        except Exception as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to create tiebreak: {e}")
        finally:
            if connection:
                self.db_config.return_connection(connection)

    def get_tiebreak_by_id(self, tiebreak_id):
        """Get a tiebreak by its ID."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT t.*, 
                       p1.id as p1_id, p1.first_name as p1_first_name, p1.last_name as p1_last_name, p1.country as p1_country, 
                       p1.handedness as p1_handedness, p1.backhand as p1_backhand,
                       p2.id as p2_id, p2.first_name as p2_first_name, p2.last_name as p2_last_name, p2.country as p2_country, 
                       p2.handedness as p2_handedness, p2.backhand as p2_backhand,
                       w.id as w_id, w.first_name as w_first_name, w.last_name as w_last_name, w.country as w_country, 
                       w.handedness as w_handedness, w.backhand as w_backhand
                FROM tiebreaks t
                JOIN players p1 ON t.player1_id = p1.id
                JOIN players p2 ON t.player2_id = p2.id
                LEFT JOIN players w ON t.winner_id = w.id
                WHERE t.id = %s
            """, (tiebreak_id,))

            row = cursor.fetchone()
            if not row:
                return None

            # Create player objects
            player1 = Player(row['p1_id'], row['p1_first_name'], row['p1_last_name'], row['p1_country'],
                           row['p1_handedness'], row['p1_backhand'])
            player2 = Player(row['p2_id'], row['p2_first_name'], row['p2_last_name'], row['p2_country'],
                           row['p2_handedness'], row['p2_backhand'])

            winner = None
            if row['w_id']:
                winner = Player(row['w_id'], row['w_first_name'], row['w_last_name'], row['w_country'],
                              row['w_handedness'], row['w_backhand'])

            # Create tiebreak object
            tiebreak = Tiebreak(
                tiebreak_id=row['id'],
                set_id=row['set_id'],
                player1=player1,
                player2=player2,
                winner=winner
            )

            # Load points for this tiebreak
            tiebreak.points = self._load_tiebreak_points(tiebreak_id, player1, player2)

            return tiebreak

        except Exception as e:
            raise Exception(f"Failed to get tiebreak: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def get_tiebreaks_by_set_id(self, set_id):
        """Get all tiebreaks for a specific set."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT t.*, 
                       p1.id as p1_id, p1.first_name as p1_first_name, p1.last_name as p1_last_name, p1.country as p1_country, 
                       p1.handedness as p1_handedness, p1.backhand as p1_backhand,
                       p2.id as p2_id, p2.first_name as p2_first_name, p2.last_name as p2_last_name, p2.country as p2_country, 
                       p2.handedness as p2_handedness, p2.backhand as p2_backhand,
                       w.id as w_id, w.first_name as w_first_name, w.last_name as w_last_name, w.country as w_country, 
                       w.handedness as w_handedness, w.backhand as w_backhand
                FROM tiebreaks t
                JOIN players p1 ON t.player1_id = p1.id
                JOIN players p2 ON t.player2_id = p2.id
                LEFT JOIN players w ON t.winner_id = w.id
                WHERE t.set_id = %s
                ORDER BY t.created_at
            """, (set_id,))

            tiebreaks = []
            for row in cursor.fetchall():
                # Create player objects
                player1 = Player(row['p1_id'], row['p1_first_name'], row['p1_last_name'], row['p1_country'],
                               row['p1_handedness'], row['p1_backhand'])
                player2 = Player(row['p2_id'], row['p2_first_name'], row['p2_last_name'], row['p2_country'],
                               row['p2_handedness'], row['p2_backhand'])

                winner = None
                if row['w_id']:
                    winner = Player(row['w_id'], row['w_first_name'], row['w_last_name'], row['w_country'],
                                  row['w_handedness'], row['w_backhand'])

                # Create tiebreak object
                tiebreak = Tiebreak(
                    tiebreak_id=row['id'],
                    set_id=row['set_id'],
                    player1=player1,
                    player2=player2,
                    winner=winner
                )

                # Set the in_progress field from database
                tiebreak.in_progress = row['in_progress']

                # Load points for this tiebreak
                tiebreak.points = self._load_tiebreak_points(row['id'], player1, player2)
                tiebreaks.append(tiebreak)

            return tiebreaks

        except Exception as e:
            raise Exception(f"Failed to get tiebreaks: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def update_tiebreak_winner(self, tiebreak_id, winner_id):
        """Update the winner of a tiebreak."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE tiebreaks 
                SET winner_id = %s 
                WHERE id = %s
            """, (winner_id, tiebreak_id))

            connection.commit()
            cursor.close()

        except Exception as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to update tiebreak winner: {e}")
        finally:
            if connection:
                self.db_config.return_connection(connection)

    def _load_tiebreak_points(self, tiebreak_id, player1, player2):
        """Load all points for a specific tiebreak."""
        from backend.services.point_service import PointService

        point_service = PointService()
        return point_service.get_points_by_tiebreak_id(tiebreak_id)

    def _save_tiebreak_to_database(self, tiebreak, cursor):
        """Save a new tiebreak to the database during point-by-point simulation."""
        try:
            # Insert tiebreak into database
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
                    # Ensure the point has the correct tiebreak_id before saving
                    point.tiebreak_id = tiebreak_id
                    point_service._save_point_to_database(point, cursor)

        except Exception as e:
            raise Exception(f"Failed to save tiebreak to database: {e}")

    def _update_tiebreak_in_database(self, tiebreak, cursor):
        """Update an existing tiebreak in the database during point-by-point simulation."""
        try:
            # Update tiebreak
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
                    # Ensure the point has the correct tiebreak_id before saving
                    point.tiebreak_id = tiebreak.id
                    point_service._save_point_to_database(point, cursor)

        except Exception as e:
            raise Exception(f"Failed to update tiebreak in database: {e}")
