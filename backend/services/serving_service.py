"""
Serving logic for tennis matches.
Handles the complex rules for determining who serves each game and point.
"""
import random

class ServingService:
    """Service class for handling tennis serving rules."""

    @staticmethod
    def determine_first_server(player1, player2):
        """Determine who serves first in a match via coin toss.

        Args:
            player1 (Player): First player
            player2 (Player): Second player

        Returns:
            Player: The player who wins the coin toss and serves first
        """
        return random.choice([player1, player2])

    @staticmethod
    def determine_next_game_server(current_server, player1, player2):
        """Determine who serves the next game (alternates from current server).

        Args:
            current_server (Player): Who served the current/last game
            player1 (Player): First player
            player2 (Player): Second player

        Returns:
            Player: The player who should serve next game
        """
        if current_server.id == player1.id:
            return player2
        else:
            return player1

    @staticmethod
    def determine_next_set_first_server(match_games_history, player1, player2):
        """Determine who serves first game of a new set.

        Args:
            match_games_history (list): List of all games played so far in match
            player1 (Player): First player
            player2 (Player): Second player

        Returns:
            Player: Who should serve first game of the new set
        """
        if not match_games_history:
            # First set of match - coin toss
            return ServingService.determine_first_server(player1, player2)

        # Find the last regular game (not tiebreak) to determine next server
        last_regular_game = None
        for game in reversed(match_games_history):
            # Skip tiebreak games - we need the last actual game
            if hasattr(game, 'is_tiebreak') and game.is_tiebreak:
                continue
            last_regular_game = game
            break

        if last_regular_game and last_regular_game.server:
            # Next set starts with whoever didn't serve the last game
            return ServingService.determine_next_game_server(
                last_regular_game.server, player1, player2
            )
        else:
            # Fallback to coin toss if we can't determine
            return ServingService.determine_first_server(player1, player2)

    @staticmethod
    def determine_tiebreak_point_server(point_number, tiebreak_first_server, player1, player2):
        """Determine who serves a specific point in a tiebreak.

        Tiebreak serving rules:
        - First point: whoever didn't serve last game before tiebreak
        - Points 2-3: the other player serves
        - Then alternate every 2 points (after odd-numbered points)

        Args:
            point_number (int): Point number in tiebreak (1, 2, 3...)
            tiebreak_first_server (Player): Who serves first point of tiebreak
            player1 (Player): First player
            player2 (Player): Second player

        Returns:
            Player: Who should serve this tiebreak point
        """
        if point_number == 1:
            return tiebreak_first_server

        # Points 2-3 are served by the other player
        if point_number in [2, 3]:
            return ServingService.determine_next_game_server(
                tiebreak_first_server, player1, player2
            )

        # After point 3, alternate every 2 points
        # Points 4-5: back to first server
        # Points 6-7: other player
        # Points 8-9: first server again, etc.

        # Calculate which "pair" of points we're in (starting from point 4)
        points_after_initial_three = point_number - 3
        pair_number = (points_after_initial_three - 1) // 2  # 0-based pair index

        if pair_number % 2 == 0:
            # Even pair number: same as first server
            return tiebreak_first_server
        else:
            # Odd pair number: other player
            return ServingService.determine_next_game_server(
                tiebreak_first_server, player1, player2
            )

    @staticmethod
    def determine_post_tiebreak_server(pre_tiebreak_server, player1, player2):
        """Determine who serves the first game after a tiebreak.

        Args:
            pre_tiebreak_server (Player): Who served the last regular game before tiebreak
            player1 (Player): First player
            player2 (Player): Second player

        Returns:
            Player: Who should serve first game after the tiebreak
        """
        # After tiebreak, serving returns to normal alternation
        # Next game is served by whoever didn't serve the last regular game
        return ServingService.determine_next_game_server(
            pre_tiebreak_server, player1, player2
        )

    @staticmethod
    def get_serving_summary(match):
        """Get a summary of serving statistics for a match.

        Args:
            match (Match): The completed match

        Returns:
            dict: Serving statistics
        """
        stats = {
            'total_service_games': {match.player1.id: 0, match.player2.id: 0},
            'service_games_won': {match.player1.id: 0, match.player2.id: 0},
            'total_service_points': {match.player1.id: 0, match.player2.id: 0},
            'service_points_won': {match.player1.id: 0, match.player2.id: 0}
        }

        if not hasattr(match, 'sets') or not match.sets:
            return stats

        for set_obj in match.sets:
            if not hasattr(set_obj, 'games') or not set_obj.games:
                continue

            for game in set_obj.games:
                if not game.server:
                    continue

                # Count service games
                stats['total_service_games'][game.server.id] += 1
                if game.winner and game.winner.id == game.server.id:
                    stats['service_games_won'][game.server.id] += 1

                # Count service points
                for point in game.points:
                    if point.server:
                        stats['total_service_points'][point.server.id] += 1
                        if point.winner and point.winner.id == point.server.id:
                            stats['service_points_won'][point.server.id] += 1

        return stats
