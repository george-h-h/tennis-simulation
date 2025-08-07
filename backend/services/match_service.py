import psycopg2
from backend.config.database import DatabaseConfig
from backend.models.match import Match
from backend.models.player import Player
from backend.services.set_service import SetService
from backend.services.match_simulator import MatchSimulator

class MatchService:
    """Service class for match database operations."""

    def __init__(self):
        self.db_config = DatabaseConfig()
        self.set_service = SetService()
        from backend.services.game_service import GameService
        self.game_service = GameService()

    def create_match(self, player1, player2, best_of=3):
        """Create a new match between two players and simulate it with sets and games."""
        # Validate that players are different
        if player1.id == player2.id:
            raise ValueError("A player cannot play against themselves")

        # Validate best_of parameter
        if best_of not in [3, 5]:
            raise ValueError("best_of must be either 3 or 5")

        connection = self.db_config.get_connection()
        try:
            cursor = connection.cursor()

            # Create the match object and simulate it FIRST
            match = Match(player1=player1, player2=player2, best_of=best_of)
            match.simulate_match()  # This generates sets and games

            # Insert match into database with winner
            cursor.execute("""
                INSERT INTO matches (player1_id, player2_id, winner_id, best_of) 
                VALUES (%s, %s, %s, %s) 
                RETURNING id
            """, (player1.id, player2.id, match.winner.id, best_of))

            match_id = cursor.fetchone()['id']
            match.id = match_id

            connection.commit()

            # Use SetService to save the already-simulated sets and games
            match = self.set_service.create_sets_for_match(match, player1, player2)

            return match

        except psycopg2.Error as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to create match: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def create_match_for_simulation(self, player1, player2, best_of=3):
        """Create a new match for point-by-point simulation (without auto-simulating)."""
        # Validate that players are different
        if player1.id == player2.id:
            raise ValueError("A player cannot play against themselves")

        # Validate best_of parameter
        if best_of not in [3, 5]:
            raise ValueError("best_of must be either 3 or 5")

        connection = self.db_config.get_connection()
        try:
            cursor = connection.cursor()

            # Create match object without simulating
            match = Match(player1=player1, player2=player2, best_of=best_of)

            # Insert match into database without winner (in_progress = True)
            cursor.execute("""
                INSERT INTO matches (player1_id, player2_id, winner_id, best_of, in_progress) 
                VALUES (%s, %s, %s, %s, %s) 
                RETURNING id
            """, (player1.id, player2.id, None, best_of, True))

            match_id = cursor.fetchone()['id']
            match.id = match_id

            connection.commit()
            return match

        except psycopg2.Error as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to create match: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def simulate_next_point(self, match_id):
        """Simulate the next point in a match and update database."""
        match = self.get_match(match_id)
        if not match:
            raise ValueError(f"Match with ID {match_id} not found")

        simulator = MatchSimulator(match)
        result = simulator.simulate_next_point()

        # Save updated state to database
        self._save_match_state(match)

        return result

    def get_match_simulation_state(self, match_id):
        """Get the current simulation state of a match."""
        match = self.get_match(match_id)
        if not match:
            raise ValueError(f"Match with ID {match_id} not found")

        simulator = MatchSimulator(match)
        return simulator.get_match_summary()

    def _save_match_state(self, match):
        """Save the current match state to database."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()

            # Update match
            cursor.execute("""
                UPDATE matches 
                SET winner_id = %s, in_progress = %s 
                WHERE id = %s
            """, (match.winner.id if match.winner else None, match.in_progress, match.id))

            # Save sets, games, and points through set service
            for set_obj in match.sets:
                if not set_obj.id:
                    # New set needs to be saved
                    self.set_service._save_set_to_database(set_obj, cursor)
                else:
                    # Update existing set and save any new games/points
                    self.set_service._update_set_in_database(set_obj, cursor)

                    # Also check for new games that need to be saved
                    for game in set_obj.games:
                        if not game.id:
                            # This is a new game created during simulation
                            game.set_id = set_obj.id  # Ensure set_id is correct
                            self.game_service._save_game_to_database(game, cursor)
                        else:
                            # Update existing game and save any new points
                            self.game_service._update_game_in_database(game, cursor)

                    # Save the current game if it exists and doesn't have an ID
                    if set_obj.current_game and not set_obj.current_game.id:
                        set_obj.current_game.set_id = set_obj.id
                        self.game_service._save_game_to_database(set_obj.current_game, cursor)

            connection.commit()

        except psycopg2.Error as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to save match state: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def get_all_matches(self):
        """Get all matches from the database with player details and sets."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                SELECT m.id as match_id, m.best_of, m.created_at,
                    p1.id as player1_id, p1.first_name as player1_first_name, p1.last_name as player1_last_name, p1.country as player1_country,
                    p1.handedness as player1_handedness, p1.backhand as player1_backhand,
                    p2.id as player2_id, p2.first_name as player2_first_name, p2.last_name as player2_last_name, p2.country as player2_country,
                    p2.handedness as player2_handedness, p2.backhand as player2_backhand,
                    w.id as winner_id, w.first_name as winner_first_name, w.last_name as winner_last_name, w.country as winner_country,
                    w.handedness as winner_handedness, w.backhand as winner_backhand
                FROM matches m
                JOIN players p1 ON m.player1_id = p1.id
                JOIN players p2 ON m.player2_id = p2.id
                LEFT JOIN players w ON m.winner_id = w.id
                ORDER BY m.created_at DESC
            """)
            rows = cursor.fetchall()

            matches = []
            for row in rows:
                # Create player objects
                player1 = Player(
                    player_id=row['player1_id'],
                    first_name=row['player1_first_name'],
                    last_name=row['player1_last_name'],
                    country=row['player1_country'],
                    handedness=row['player1_handedness'],
                    backhand=row['player1_backhand']
                )

                player2 = Player(
                    player_id=row['player2_id'],
                    first_name=row['player2_first_name'],
                    last_name=row['player2_last_name'],
                    country=row['player2_country'],
                    handedness=row['player2_handedness'],
                    backhand=row['player2_backhand']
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

                # Create match object
                match = Match(
                    match_id=row['match_id'],
                    player1=player1,
                    player2=player2,
                    winner=winner,
                    best_of=row['best_of']
                )

                # Use SetService to load sets and games
                match.sets = self.set_service.get_sets_for_match(match.id, player1, player2)

                matches.append(match)

            return matches
        except psycopg2.Error as e:
            raise Exception(f"Failed to get matches: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def get_match_by_id(self, match_id):
        """Get a specific match by ID."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                SELECT 
                    m.id as match_id,
                    m.created_at,
                    p1.id as player1_id, p1.first_name as player1_first_name, p1.last_name as player1_last_name, p1.country as player1_country,
                    p1.handedness as player1_handedness, p1.backhand as player1_backhand,
                    p2.id as player2_id, p2.first_name as player2_first_name, p2.last_name as player2_last_name, p2.country as player2_country,
                    p2.handedness as player2_handedness, p2.backhand as player2_backhand,
                    w.id as winner_id, w.first_name as winner_first_name, w.last_name as winner_last_name, w.country as winner_country,
                    w.handedness as winner_handedness, w.backhand as winner_backhand
                FROM matches m
                JOIN players p1 ON m.player1_id = p1.id
                JOIN players p2 ON m.player2_id = p2.id
                LEFT JOIN players w ON m.winner_id = w.id
                WHERE m.id = %s
            """, (match_id,))
            row = cursor.fetchone()

            if row:
                # Create player objects
                player1 = Player(
                    player_id=row['player1_id'],
                    first_name=row['player1_first_name'],
                    last_name=row['player1_last_name'],
                    country=row['player1_country'],
                    handedness=row['player1_handedness'],
                    backhand=row['player1_backhand']
                )

                player2 = Player(
                    player_id=row['player2_id'],
                    first_name=row['player2_first_name'],
                    last_name=row['player2_last_name'],
                    country=row['player2_country'],
                    handedness=row['player2_handedness'],
                    backhand=row['player2_backhand']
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

                match = Match(
                    match_id=row['match_id'],
                    player1=player1,
                    player2=player2,
                    winner=winner
                )
                
                # Use SetService to load sets and games (like in get_all_matches)
                match.sets = self.set_service.get_sets_for_match(match.id, player1, player2)
                
                return match
            return None
        except psycopg2.Error as e:
            raise Exception(f"Failed to get match: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def delete_match(self, match_id):
        """Delete a match by ID."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("DELETE FROM matches WHERE id = %s", (match_id,))

            if cursor.rowcount == 0:
                raise Exception("Match not found")

            connection.commit()
            cursor.close()
            return True
        except psycopg2.Error as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to delete match: {e}")
        finally:
            if connection:
                self.db_config.return_connection(connection)

    def get_player_matches(self, player_id):
        """Get all matches for a specific player."""
        connection = self.db_config.get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT 
                    m.id as match_id,
                    m.created_at,
                    p1.id as player1_id, p1.first_name as player1_first_name, p1.last_name as player1_last_name, p1.country as player1_country,
                    p1.handedness as player1_handedness, p1.backhand as player1_backhand,
                    p2.id as player2_id, p2.first_name as player2_first_name, p2.last_name as player2_last_name, p2.country as player2_country,
                    p2.handedness as player2_handedness, p2.backhand as player2_backhand,
                    w.id as winner_id, w.first_name as winner_first_name, w.last_name as winner_last_name, w.country as winner_country,
                    w.handedness as winner_handedness, w.backhand as winner_backhand
                FROM matches m
                JOIN players p1 ON m.player1_id = p1.id
                JOIN players p2 ON m.player2_id = p2.id
                LEFT JOIN players w ON m.winner_id = w.id
                WHERE p1.id = %s OR p2.id = %s
                ORDER BY m.created_at DESC
            """, (player_id, player_id))
            rows = cursor.fetchall()

            matches = []
            for row in rows:
                # Create player objects
                player1 = Player(
                    player_id=row['player1_id'],
                    first_name=row['player1_first_name'],
                    last_name=row['player1_last_name'],
                    country=row['player1_country'],
                    handedness=row['player1_handedness'],
                    backhand=row['player1_backhand']
                )

                player2 = Player(
                    player_id=row['player2_id'],
                    first_name=row['player2_first_name'],
                    last_name=row['player2_last_name'],
                    country=row['player2_country'],
                    handedness=row['player2_handedness'],
                    backhand=row['player2_backhand']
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

                match = Match(
                    match_id=row['match_id'],
                    player1=player1,
                    player2=player2,
                    winner=winner
                )
                matches.append(match)

            return matches
        except psycopg2.Error as e:
            raise Exception(f"Failed to get player matches: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def get_match(self, match_id):
        """Get a match with all its sets, games, and points loaded."""
        connection = self.db_config.get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT m.id as match_id, m.best_of, m.in_progress,
                    p1.id as player1_id, p1.first_name as player1_first_name, p1.last_name as player1_last_name, 
                    p1.country as player1_country, p1.handedness as player1_handedness, p1.backhand as player1_backhand,
                    p2.id as player2_id, p2.first_name as player2_first_name, p2.last_name as player2_last_name, 
                    p2.country as player2_country, p2.handedness as player2_handedness, p2.backhand as player2_backhand,
                    w.id as winner_id, w.first_name as winner_first_name, w.last_name as winner_last_name, 
                    w.country as winner_country, w.handedness as winner_handedness, w.backhand as winner_backhand
                FROM matches m
                JOIN players p1 ON m.player1_id = p1.id
                JOIN players p2 ON m.player2_id = p2.id
                LEFT JOIN players w ON m.winner_id = w.id
                WHERE m.id = %s
            """, (match_id,))
            row = cursor.fetchone()

            if not row:
                return None

            # Create player objects
            player1 = Player(
                player_id=row['player1_id'],
                first_name=row['player1_first_name'],
                last_name=row['player1_last_name'],
                country=row['player1_country'],
                handedness=row['player1_handedness'],
                backhand=row['player1_backhand']
            )

            player2 = Player(
                player_id=row['player2_id'],
                first_name=row['player2_first_name'],
                last_name=row['player2_last_name'],
                country=row['player2_country'],
                handedness=row['player2_handedness'],
                backhand=row['player2_backhand']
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

            # Create match object
            match = Match(
                match_id=row['match_id'],
                player1=player1,
                player2=player2,
                winner=winner,
                best_of=row['best_of']
            )
            match.in_progress = row.get('in_progress', True)

            # Load sets, games, and points
            match.sets = self.set_service.get_sets_for_match(match.id, player1, player2)

            # Set current_set if match is in progress
            if match.in_progress and match.sets:
                # Find the last incomplete set or None if all complete
                for set_obj in reversed(match.sets):
                    if set_obj.in_progress:
                        match.current_set = set_obj
                        break

            return match

        except psycopg2.Error as e:
            raise Exception(f"Failed to get match: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def get_in_progress_matches(self):
        """Get all matches that are currently in progress (for resuming simulation)."""
        connection = None
        try:
            connection = self.db_config.get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                SELECT m.id as match_id, m.best_of, m.created_at,
                    p1.id as player1_id, p1.first_name as player1_first_name, p1.last_name as player1_last_name, p1.country as player1_country,
                    p1.handedness as player1_handedness, p1.backhand as player1_backhand,
                    p2.id as player2_id, p2.first_name as player2_first_name, p2.last_name as player2_last_name, p2.country as player2_country,
                    p2.handedness as player2_handedness, p2.backhand as player2_backhand
                FROM matches m
                JOIN players p1 ON m.player1_id = p1.id
                JOIN players p2 ON m.player2_id = p2.id
                WHERE m.in_progress = true
                ORDER BY m.created_at DESC
            """)
            rows = cursor.fetchall()

            matches = []
            for row in rows:
                # Create player objects
                player1 = Player(
                    player_id=row['player1_id'],
                    first_name=row['player1_first_name'],
                    last_name=row['player1_last_name'],
                    country=row['player1_country'],
                    handedness=row['player1_handedness'],
                    backhand=row['player1_backhand']
                )

                player2 = Player(
                    player_id=row['player2_id'],
                    first_name=row['player2_first_name'],
                    last_name=row['player2_last_name'],
                    country=row['player2_country'],
                    handedness=row['player2_handedness'],
                    backhand=row['player2_backhand']
                )

                # Create match object
                match = Match(
                    match_id=row['match_id'],
                    player1=player1,
                    player2=player2,
                    winner=None,  # In progress matches don't have winners yet
                    best_of=row['best_of']
                )
                match.in_progress = True

                # Load current state for display
                match.sets = self.set_service.get_sets_for_match(match.id, player1, player2)

                matches.append(match)

            return matches
        except psycopg2.Error as e:
            raise Exception(f"Failed to get in-progress matches: {e}")
        finally:
            if connection:
                cursor.close()
                self.db_config.return_connection(connection)

    def get_match_summary_for_resume(self, match_id):
        """Get a summary of match state for resume selection."""
        match = self.get_match(match_id)
        if not match:
            raise ValueError(f"Match with ID {match_id} not found")

        if not match.in_progress:
            raise ValueError(f"Match {match_id} is already complete")

        simulator = MatchSimulator(match)
        return {
            'match_id': match.id,
            'player1': match.player1.to_dict(),
            'player2': match.player2.to_dict(),
            'best_of': match.best_of,
            'current_score': simulator._get_current_score(),
            'status': simulator._get_status_message(),
            'created_at': match.created_at if hasattr(match, 'created_at') else None
        }
