import psycopg2
from backend.config.database import DatabaseConfig
from backend.models.point import Point

class PointService:
    """Service class for point database operations."""

    def __init__(self):
        self.db_config = DatabaseConfig()

    def create_points_for_game_with_connection(self, game_obj, player1, player2, connection, cursor):
        """Create and save all points for a game using an existing database connection/transaction."""
        try:
            # Insert each existing point into database using the provided connection
            for point in game_obj.points:
                cursor.execute("""
                    INSERT INTO points (game_id, tiebreak_id, player1_id, player2_id, winner_id, server_id, point_number, serve_number) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s) 
                    RETURNING id
                """, (game_obj.id, None, player1.id, player2.id, point.winner.id, point.server.id, point.point_number, point.serve_number))

                point_id = cursor.fetchone()['id']
                point.id = point_id
                point.game_id = game_obj.id

            return game_obj

        except psycopg2.Error as e:
            raise Exception(f"Failed to create points: {e}")

    def create_points_for_tiebreak_with_connection(self, tiebreak_obj, player1, player2, connection, cursor):
        """Create and save all points for a tiebreak using an existing database connection/transaction."""
        try:
            # Insert each existing point into database using the provided connection
            for point in tiebreak_obj.points:
                cursor.execute("""
                    INSERT INTO points (game_id, tiebreak_id, player1_id, player2_id, winner_id, server_id, point_number, serve_number) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s) 
                    RETURNING id
                """, (None, tiebreak_obj.id, player1.id, player2.id, point.winner.id, point.server.id, point.point_number, point.serve_number))

                point_id = cursor.fetchone()['id']
                point.id = point_id
                point.tiebreak_id = tiebreak_obj.id

            return tiebreak_obj

        except psycopg2.Error as e:
            raise Exception(f"Failed to create tiebreak points: {e}")

    def get_points_for_game(self, game_id, player1, player2):
        """Load all points for a specific game."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                SELECT 
                    p.id as point_id,
                    p.point_number,
                    p.serve_number,
                    w.id as winner_id, w.first_name as winner_first_name, w.last_name as winner_last_name, w.country as winner_country,
                    w.handedness as winner_handedness, w.backhand as winner_backhand,
                    s.id as server_id, s.first_name as server_first_name, s.last_name as server_last_name, s.country as server_country,
                    s.handedness as server_handedness, s.backhand as server_backhand
                FROM points p
                LEFT JOIN players w ON p.winner_id = w.id
                LEFT JOIN players s ON p.server_id = s.id
                WHERE p.game_id = %s
                ORDER BY p.point_number
            """, (game_id,))
            rows = cursor.fetchall()

            points = []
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

                point = Point(
                    point_id=row['point_id'],
                    player1=player1,
                    player2=player2,
                    winner=winner,
                    server=server,
                    game_id=game_id,
                    point_number=row['point_number'],
                    serve_number=row['serve_number'] or 1
                )
                points.append(point)

            return points
        except psycopg2.Error as e:
            raise Exception(f"Failed to load points: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def delete_points_for_game(self, game_id):
        """Delete all points for a specific game."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("DELETE FROM points WHERE game_id = %s", (game_id,))
            connection.commit()
            cursor.close()
            return True
        except psycopg2.Error as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to delete points: {e}")
        finally:
            if connection:
                self.db_config.return_connection(connection)

    def get_points_by_tiebreak_id(self, tiebreak_id):
        """Load all points for a specific tiebreak."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                SELECT 
                    p.id as point_id,
                    p.point_number,
                    p.serve_number,
                    p.player1_id, p.player2_id,
                    w.id as winner_id, w.first_name as winner_first_name, w.last_name as winner_last_name, w.country as winner_country,
                    w.handedness as winner_handedness, w.backhand as winner_backhand,
                    s.id as server_id, s.first_name as server_first_name, s.last_name as server_last_name, s.country as server_country,
                    s.handedness as server_handedness, s.backhand as server_backhand,
                    p1.id as p1_id, p1.first_name as p1_first_name, p1.last_name as p1_last_name, p1.country as p1_country,
                    p1.handedness as p1_handedness, p1.backhand as p1_backhand,
                    p2.id as p2_id, p2.first_name as p2_first_name, p2.last_name as p2_last_name, p2.country as p2_country,
                    p2.handedness as p2_handedness, p2.backhand as p2_backhand
                FROM points p
                JOIN players p1 ON p.player1_id = p1.id
                JOIN players p2 ON p.player2_id = p2.id
                LEFT JOIN players w ON p.winner_id = w.id
                LEFT JOIN players s ON p.server_id = s.id
                WHERE p.tiebreak_id = %s
                ORDER BY p.point_number
            """, (tiebreak_id,))
            rows = cursor.fetchall()

            points = []
            for row in rows:
                from backend.models.player import Player

                player1 = Player(
                    player_id=row['p1_id'],
                    first_name=row['p1_first_name'],
                    last_name=row['p1_last_name'],
                    country=row['p1_country'],
                    handedness=row['p1_handedness'],
                    backhand=row['p1_backhand']
                )

                player2 = Player(
                    player_id=row['p2_id'],
                    first_name=row['p2_first_name'],
                    last_name=row['p2_last_name'],
                    country=row['p2_country'],
                    handedness=row['p2_handedness'],
                    backhand=row['p2_backhand']
                )

                winner = None
                if row['winner_id']:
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
                    server = Player(
                        player_id=row['server_id'],
                        first_name=row['server_first_name'],
                        last_name=row['server_last_name'],
                        country=row['server_country'],
                        handedness=row['server_handedness'],
                        backhand=row['server_backhand']
                    )

                point = Point(
                    point_id=row['point_id'],
                    player1=player1,
                    player2=player2,
                    winner=winner,
                    server=server,
                    tiebreak_id=tiebreak_id,
                    point_number=row['point_number'],
                    serve_number=row['serve_number'] or 1
                )
                points.append(point)

            return points
        except psycopg2.Error as e:
            raise Exception(f"Failed to load tiebreak points: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def delete_points_for_tiebreak(self, tiebreak_id):
        """Delete all points for a specific tiebreak."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("DELETE FROM points WHERE tiebreak_id = %s", (tiebreak_id,))
            connection.commit()
            cursor.close()
            return True
        except psycopg2.Error as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to delete tiebreak points: {e}")
        finally:
            if connection:
                self.db_config.return_connection(connection)

    def _save_point_to_database(self, point, cursor):
        """Save a new point to the database during point-by-point simulation."""
        try:
            # Insert point into database
            cursor.execute("""
                INSERT INTO points (game_id, tiebreak_id, player1_id, player2_id, winner_id, server_id, point_number, serve_number) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s) 
                RETURNING id
            """, (
                point.game_id,
                point.tiebreak_id,
                point.player1.id,
                point.player2.id,
                point.winner.id if point.winner else None,
                point.server.id if point.server else None,
                point.point_number,
                point.serve_number
            ))

            point_id = cursor.fetchone()['id']
            point.id = point_id

        except Exception as e:
            raise Exception(f"Failed to save point to database: {e}")
