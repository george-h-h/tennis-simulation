class Match:
    """Represents a tennis match between two players."""

    def __init__(self, match_id=None, player1=None, player2=None, winner=None, best_of=3):
        """Initialize a match between two players.

        Args:
            match_id (int): The database ID (optional)
            player1 (Player): The first player
            player2 (Player): The second player
            winner (Player): The winning player (optional, determined by simulation)
            best_of (int): Number of sets the match is best of (default: 3)
        """
        self.id = match_id
        self.player1 = player1
        self.player2 = player2
        self.winner = winner
        self.best_of = best_of
        self.sets = []  # List to store Set objects
        self.in_progress = True
        self.current_set = None
        self.set_scores = {player1.id if player1 else None: 0, player2.id if player2 else None: 0}

    def __str__(self):
        """Return string representation of the match."""
        if self.winner:
            sets_won = self.get_sets_won()
            return f"Match (Best of {self.best_of}): {self.player1.name} vs {self.player2.name} - Winner: {self.winner.name} ({sets_won[self.winner.id]}-{sets_won[self.get_opponent(self.winner).id]})"
        return f"Match (Best of {self.best_of}): {self.player1.name} vs {self.player2.name} - No winner yet"

    def __repr__(self):
        """Return detailed string representation of the match."""
        return f"Match(id={self.id}, player1='{self.player1.name}', player2='{self.player2.name}', winner='{self.winner.name if self.winner else None}', best_of={self.best_of})"

    def to_dict(self):
        """Convert match to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'player1': self.player1.to_dict() if self.player1 else None,
            'player2': self.player2.to_dict() if self.player2 else None,
            'winner': self.winner.to_dict() if self.winner else None,
            'winner_id': self.winner.id if self.winner else None,
            'best_of': self.best_of,
            'sets': [set_obj.to_dict() for set_obj in self.sets],
            'sets_won': self.get_sets_won() if self.winner else None
        }

    def simulate_match(self):
        """Simulate the entire match by playing sets until one player wins the required number.

        For a best-of-3 match, first to win 2 sets wins.
        For a best-of-5 match, first to win 3 sets wins.
        """
        from backend.models.set import Set
        from backend.services.serving_service import ServingService

        sets_to_win = (self.best_of + 1) // 2  # e.g., best of 3 = 2 sets to win, best of 5 = 3 sets to win

        player1_sets_won = 0
        player2_sets_won = 0

        # Determine who serves first in the match (coin toss)
        first_server = ServingService.determine_first_server(self.player1, self.player2)
        current_set_first_server = first_server

        # Keep playing sets until someone wins the match
        set_number = 1  # Track set number
        while player1_sets_won < sets_to_win and player2_sets_won < sets_to_win:
            # Create and simulate a new set with the determined first server
            set_obj = Set(
                player1=self.player1,
                player2=self.player2,
                match_id=self.id,
                set_number=set_number
            )
            set_winner = set_obj.simulate_winner_with_server(current_set_first_server)

            # Add the set to our match
            self.sets.append(set_obj)

            # Update set counts
            if set_winner.id == self.player1.id:
                player1_sets_won += 1
            else:
                player2_sets_won += 1

            # Determine who serves first in the next set
            # If the previous set ended with a tiebreak, use the last regular game server
            # Otherwise, use the last game of the set
            if hasattr(set_obj, 'last_regular_game_server') and set_obj.last_regular_game_server:
                # Set ended with tiebreak - use the stored last regular game server
                last_game_server = set_obj.last_regular_game_server
            elif set_obj.games:
                # Set ended normally - use the last game server
                last_game_server = set_obj.games[-1].server
            else:
                # Fallback (shouldn't happen)
                last_game_server = current_set_first_server

            current_set_first_server = ServingService.determine_next_set_first_server(
                self.get_all_games(), self.player1, self.player2
            )

            set_number += 1  # Increment for next set

        # Determine match winner
        if player1_sets_won >= sets_to_win:
            self.winner = self.player1
        else:
            self.winner = self.player2

        return self.winner

    def get_all_games(self):
        """Get all games from all sets in the match."""
        all_games = []
        for set_obj in self.sets:
            all_games.extend(set_obj.games)
        return all_games

    def is_complete(self):
        """Check if the match is complete."""
        return not self.in_progress

    def get_sets_won(self):
        """Get the number of sets won by each player."""
        if not self.player1 or not self.player2:
            return {}

        player1_sets = 0
        player2_sets = 0

        for set_obj in self.sets:
            if set_obj.winner:
                if set_obj.winner.id == self.player1.id:
                    player1_sets += 1
                elif set_obj.winner.id == self.player2.id:
                    player2_sets += 1

        return {
            self.player1.id: player1_sets,
            self.player2.id: player2_sets
        }

    def complete_current_set(self):
        """Complete the current set and check if match is won."""
        if self.current_set and self.current_set.winner:
            sets_won = self.get_sets_won()
            required_sets = (self.best_of + 1) // 2  # 2 for best-of-3, 3 for best-of-5

            if sets_won[self.current_set.winner.id] >= required_sets:
                self.winner = self.current_set.winner
                self.in_progress = False
            else:
                self.current_set = None  # Ready for next set

    def start_new_set(self):
        """Start a new set if the match is still in progress."""
        if self.in_progress and not self.winner:
            from backend.models.set import Set
            set_number = len(self.sets) + 1
            new_set = Set(
                player1=self.player1,
                player2=self.player2,
                match_id=self.id,
                set_number=set_number
            )
            self.sets.append(new_set)
            self.current_set = new_set
            return new_set
        return None

    def get_score_string(self):
        """Get a formatted score string (e.g., '6-4, 3-6, 6-2')."""
        if not self.winner:
            return "No result yet"

        sets_won = self.get_sets_won()
        return f"{sets_won[self.winner.id]}-{sets_won[self.get_opponent(self.winner).id]}"

    def get_opponent(self, player):
        """Get the opponent of the specified player."""
        if player.id == self.player1.id:
            return self.player2
        elif player.id == self.player2.id:
            return self.player1
        else:
            raise ValueError("Player is not part of this match")
