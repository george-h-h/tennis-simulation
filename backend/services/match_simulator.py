"""
MatchSimulator class for point-by-point tennis match simulation.
"""

class MatchSimulator:
    """Controls point-by-point simulation of a tennis match."""

    def __init__(self, match):
        """Initialize the simulator with a match object.

        Args:
            match: Match object to simulate
        """
        self.match = match
        self._initialize_match_if_needed()

    def _initialize_match_if_needed(self):
        """Initialize the match for point-by-point simulation if not already started."""
        if not self.match.in_progress:
            return

        # If match has sets loaded from database, restore current references
        if self.match.sets:
            # Find the current set (the one that's in progress)
            current_set = None
            for set_obj in self.match.sets:
                if set_obj.in_progress:
                    current_set = set_obj
                    break

            if current_set:
                self.match.current_set = current_set

                # Find the current game (the one that's in progress)
                if current_set.games:
                    for game in current_set.games:
                        if game.in_progress:
                            current_set.current_game = game
                            break

                # Check if there's a tiebreak in progress
                if current_set.tiebreak and current_set.tiebreak.in_progress:
                    current_set.current_tiebreak = current_set.tiebreak

                return

        # Only initialize if truly starting from scratch (no sets exist yet)
        if not self.match.current_set and not self.match.sets:
            # Start the first set
            from backend.services.serving_service import ServingService

            first_server = ServingService.determine_first_server(
                self.match.player1, self.match.player2
            )

            new_set = self.match.start_new_set()
            if new_set:
                # Start the first game of the first set
                new_set.start_new_game(first_server)

    def simulate_next_point(self):
        """Simulate the next point in the match.

        Returns:
            dict: Contains point winner, match state, and current scores
        """
        if self.match.is_complete():
            return {
                'point_winner': None,
                'match_complete': True,
                'current_score': self._get_current_score(),
                'message': 'Match is already complete'
            }

        current_set = self.match.current_set
        point_winner = None

        # Check if we need a tiebreak
        if current_set.needs_tiebreak():
            if not current_set.current_tiebreak:
                # Start tiebreak
                next_server = self._determine_tiebreak_server(current_set)
                current_set.start_tiebreak(next_server)

            # Simulate tiebreak point
            point_winner = current_set.current_tiebreak.simulate_next_point()
        else:
            # Regular game
            if not current_set.current_game:
                # Start new game
                next_server = self._determine_next_game_server(current_set)
                current_set.start_new_game(next_server)

            # Simulate game point
            point_winner = current_set.current_game.simulate_next_point()

        # Check for completions and update state
        self._check_completions()

        return {
            'point_winner': point_winner.name if point_winner else None,
            'point_winner_id': point_winner.id if point_winner else None,
            'match_complete': self.match.is_complete(),
            'current_score': self._get_current_score(),
            'message': self._get_status_message()
        }

    def _determine_next_game_server(self, current_set):
        """Determine who should serve the next game."""
        from backend.services.serving_service import ServingService

        if not current_set.games:
            # First game of the set - use match-level logic
            if not self.match.sets:
                # First set of match
                return ServingService.determine_first_server(
                    self.match.player1, self.match.player2
                )
            else:
                # Subsequent set
                return ServingService.determine_next_set_first_server(
                    self.match.get_all_games(),
                    self.match.player1,
                    self.match.player2
                )
        else:
            # Regular game alternation
            last_server = current_set.games[-1].server
            return ServingService.determine_next_game_server(
                last_server, self.match.player1, self.match.player2
            )

    def _determine_tiebreak_server(self, current_set):
        """Determine who should serve first in a tiebreak."""
        from backend.services.serving_service import ServingService

        if current_set.games:
            last_server = current_set.games[-1].server
            return ServingService.determine_next_game_server(
                last_server, self.match.player1, self.match.player2
            )
        else:
            # Fallback (shouldn't happen)
            return self.match.player1

    def _check_completions(self):
        """Check if game/set/match completed and update accordingly."""
        current_set = self.match.current_set

        if not current_set:
            return

        # Check game completion
        if current_set.current_game and current_set.current_game.is_complete():
            current_set.complete_current_game()

            # If set is still in progress after game completion, start a new game
            if current_set.in_progress and not current_set.current_game:
                # Check if we need a tiebreak
                if current_set.needs_tiebreak():
                    # Start tiebreak instead of new game
                    next_server = self._determine_tiebreak_server(current_set)
                    current_set.start_tiebreak(next_server)
                else:
                    # Start new regular game
                    next_server = self._determine_next_game_server(current_set)
                    current_set.start_new_game(next_server)

        # Check tiebreak completion
        if current_set.current_tiebreak and current_set.current_tiebreak.is_complete():
            current_set.complete_tiebreak()

        # Check set completion
        if current_set.is_complete():
            self.match.complete_current_set()
            if not self.match.is_complete():
                # Start new set
                new_set = self.match.start_new_set()
                if new_set:
                    # Start first game of new set
                    next_server = self._determine_next_game_server(new_set)
                    new_set.start_new_game(next_server)

    def _get_current_score(self):
        """Get detailed current score at all levels."""
        result = {
            'sets': self._get_set_scores(),
            'games': None,
            'points': None,
            'tiebreak_points': None
        }

        if self.match.current_set:
            result['games'] = self.match.current_set.get_game_scores()

            if self.match.current_set.current_game:
                result['points'] = self.match.current_set.current_game.get_point_scores()

            if self.match.current_set.current_tiebreak:
                tiebreak_points = self.match.current_set.current_tiebreak.get_points_won()
                result['tiebreak_points'] = tiebreak_points

        return result

    def _get_set_scores(self):
        """Get the current set scores."""
        return self.match.get_sets_won()

    def _get_status_message(self):
        """Get a human-readable status message."""
        if self.match.is_complete():
            return f"Match complete! Winner: {self.match.winner.name}"

        current_set = self.match.current_set
        if not current_set:
            return "Match starting..."

        if current_set.current_tiebreak:
            return "Tiebreak in progress"
        elif current_set.current_game:
            server_name = current_set.current_game.server.name if current_set.current_game.server else "Unknown"
            return f"Game in progress (Server: {server_name})"
        else:
            return "Set in progress"

    def get_match_summary(self):
        """Get a complete summary of the current match state."""
        return {
            'match_id': self.match.id,
            'player1': self.match.player1.to_dict() if self.match.player1 else None,
            'player2': self.match.player2.to_dict() if self.match.player2 else None,
            'winner': self.match.winner.to_dict() if self.match.winner else None,
            'in_progress': self.match.in_progress,
            'current_score': self._get_current_score(),
            'status': self._get_status_message(),
            'sets_completed': len(self.match.sets),
            'best_of': self.match.best_of
        }
