class Set:
    """Represents a tennis set between two players with simplified, bulletproof logic."""

    def __init__(self, set_id=None, player1=None, player2=None, winner=None, match_id=None, set_number=None):
        self.id = set_id
        self.player1 = player1
        self.player2 = player2
        self.winner = winner
        self.match_id = match_id
        self.games = []
        self.tiebreak = None  # Will contain Tiebreak object if set goes to tiebreak
        self.last_regular_game_server = None  # Initialize here to avoid warning
        self.set_number = set_number  # Track set number in match
        self.in_progress = True
        self.current_game = None
        self.current_tiebreak = None
        self.game_scores = {player1.id if player1 else None: 0, player2.id if player2 else None: 0}

    def is_complete(self):
        """Check if the set is complete."""
        return not self.in_progress

    def get_game_scores(self):
        """Get the current game scores in the set."""
        if not self.player1 or not self.player2:
            return {}

        player1_games = 0
        player2_games = 0

        for game in self.games:
            if game.winner:
                if game.winner.id == self.player1.id:
                    player1_games += 1
                elif game.winner.id == self.player2.id:
                    player2_games += 1

        return {
            self.player1.id: player1_games,
            self.player2.id: player2_games
        }

    def needs_tiebreak(self):
        """Check if the set needs a tiebreak (both players at 6 games)."""
        game_scores = self.get_game_scores()
        return (game_scores.get(self.player1.id, 0) == 6 and
                game_scores.get(self.player2.id, 0) == 6)

    def start_new_game(self, server):
        """Start a new game in the set."""
        if self.in_progress and not self.current_game:
            from backend.models.game import Game
            game_number = len(self.games) + 1
            new_game = Game(
                player1=self.player1,
                player2=self.player2,
                server=server,
                set_id=self.id,
                game_number=game_number
            )
            self.games.append(new_game)
            self.current_game = new_game
            return new_game
        return None

    def start_tiebreak(self, first_server):
        """Start a tiebreak in the set."""
        if self.needs_tiebreak() and not self.current_tiebreak:
            from backend.models.tiebreak import Tiebreak
            tiebreak = Tiebreak(
                player1=self.player1,
                player2=self.player2,
                set_id=self.id,
                first_server=first_server
            )
            self.current_tiebreak = tiebreak
            self.tiebreak = tiebreak  # Keep for backward compatibility
            return tiebreak
        return None

    def complete_current_game(self):
        """Complete the current game and check if set is won."""
        if self.current_game and self.current_game.winner:
            game_scores = self.get_game_scores()
            player1_games = game_scores.get(self.player1.id, 0)
            player2_games = game_scores.get(self.player2.id, 0)

            # Check if set is won
            if player1_games >= 6 or player2_games >= 6:
                if abs(player1_games - player2_games) >= 2:
                    # Set won by 2+ games margin
                    if player1_games > player2_games:
                        self.winner = self.player1
                    else:
                        self.winner = self.player2
                    self.in_progress = False

            self.current_game = None

    def complete_tiebreak(self):
        """Complete the current tiebreak."""
        if self.current_tiebreak and self.current_tiebreak.winner:
            self.winner = self.current_tiebreak.winner
            self.in_progress = False
            self.current_tiebreak = None

    def simulate_winner_with_server(self, first_server):
        """Simulate the entire set by playing games until one player wins.

        Args:
            first_server (Player): The player who serves the first game of this set

        Returns:
            Player: The winner of the set
        """
        from backend.models.game import Game
        from backend.models.tiebreak import Tiebreak
        from backend.services.serving_service import ServingService

        player1_games = 0
        player2_games = 0
        game_number = 1
        current_server = first_server

        # Play games until the set is complete
        while True:
            # Check for tiebreak situation (both players have 6 games)
            if player1_games == 6 and player2_games == 6:
                # Tiebreak needed
                # Store who served the last regular game (for post-tiebreak serving)
                last_regular_game_server = current_server

                tiebreak_first_server = ServingService.determine_next_game_server(
                    current_server, self.player1, self.player2
                )

                tiebreak = Tiebreak(
                    player1=self.player1,
                    player2=self.player2,
                    set_id=self.id,
                    first_server=tiebreak_first_server
                )
                tiebreak_winner = tiebreak.simulate_complete_tiebreak()
                self.tiebreak = tiebreak
                self.winner = tiebreak_winner

                # Store the last regular game server for next set serving logic
                self.last_regular_game_server = last_regular_game_server
                break

            # Create regular game with server
            game = Game(
                player1=self.player1,
                player2=self.player2,
                server=current_server,
                set_id=self.id,
                game_number=game_number
            )

            # Simulate the game using realistic point-by-point mechanics
            game_winner = game.simulate_complete_game()
            self.games.append(game)

            # Update scores
            if game_winner.id == self.player1.id:
                player1_games += 1
            else:
                player2_games += 1

            # Check if set is complete (without tiebreak)
            if self._is_set_complete(player1_games, player2_games):
                self.winner = self.player1 if player1_games > player2_games else self.player2
                break

            # Alternate server for next game
            current_server = ServingService.determine_next_game_server(
                current_server, self.player1, self.player2
            )
            game_number += 1

        return self.winner

    def _is_set_complete(self, p1_games, p2_games):
        """Check if a set is complete using simple, foolproof tennis rules."""

        # Someone must have at least 6 games to win
        max_games = max(p1_games, p2_games)
        min_games = min(p1_games, p2_games)

        if max_games < 6:
            return False

        # Win with 6 games if opponent has 4 or fewer
        if max_games == 6 and min_games <= 4:
            return True

        # Win with 7 games if opponent has 5
        if max_games == 7 and min_games == 5:
            return True

        # If both players have 6 games, we need a tiebreak (don't complete set here)
        if p1_games == 6 and p2_games == 6:
            return False

        # Win by 2 games if both players have 6+
        if max_games >= 6 and min_games >= 6 and (max_games - min_games >= 2):
            return True

        return False

    def get_games_won(self):
        """Get the number of games won by each player."""
        if not self.games:
            return {self.player1.id: 0, self.player2.id: 0}

        player1_games = sum(1 for game in self.games if game.winner and game.winner.id == self.player1.id)
        player2_games = sum(1 for game in self.games if game.winner and game.winner.id == self.player2.id)

        return {
            self.player1.id: player1_games,
            self.player2.id: player2_games
        }

    def get_score_string(self):
        """Get a formatted score string for the set (e.g., '6-4' or '7-6(5)')."""
        if not self.winner:
            games_won = self.get_games_won()
            return f"{games_won[self.player1.id]}-{games_won[self.player2.id]}"

        games_won = self.get_games_won()

        # If there was a tiebreak, show tiebreak score
        if self.tiebreak:
            tiebreak_points = self.tiebreak.get_points_won()
            tiebreak_loser_points = tiebreak_points[self.tiebreak.get_opponent(self.winner).id]
            return f"7-6({tiebreak_loser_points})"

        # Regular set score
        return f"{games_won[self.winner.id]}-{games_won[self.get_opponent(self.winner).id]}"

    def to_dict(self):
        """Convert set to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'player1': self.player1.to_dict() if self.player1 else None,
            'player2': self.player2.to_dict() if self.player2 else None,
            'winner': self.winner.to_dict() if self.winner else None,
            'winner_id': self.winner.id if self.winner else None,
            'match_id': self.match_id,
            'games': [game.to_dict() for game in self.games],
            'tiebreak': self.tiebreak.to_dict() if self.tiebreak else None,
            'games_won': self.get_games_won() if self.winner else None,
            'score': self.get_score_string(),
            'set_number': self.set_number  # Include set number in serialization
        }

    def get_opponent(self, player):
        """Get the opponent of the specified player."""
        if player.id == self.player1.id:
            return self.player2
        elif player.id == self.player2.id:
            return self.player1
        else:
            raise ValueError("Player is not part of this set")

    def __str__(self):
        """Return string representation of the set."""
        if self.winner:
            games_won = self.get_games_won()
            return f"Set: {self.player1.name} vs {self.player2.name} - Winner: {self.winner.name} ({games_won[self.winner.id]}-{games_won[self.get_opponent(self.winner).id]})"
        return f"Set: {self.player1.name} vs {self.player2.name} - No winner yet"

    def __repr__(self):
        """Return detailed string representation of the set."""
        return f"Set(id={self.id}, player1='{self.player1.name}', player2='{self.player2.name}', winner='{self.winner.name if self.winner else None}', match_id={self.match_id})"
