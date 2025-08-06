class Game:
    """Represents a tennis game between two players."""

    def __init__(self, game_id=None, player1=None, player2=None, winner=None, server=None, set_id=None, game_number=None):
        """Initialize a game between two players.

        Args:
            game_id (int): The database ID (optional)
            player1 (Player): The first player
            player2 (Player): The second player
            winner (Player): The winning player (optional, determined by simulation)
            server (Player): The player who serves this game
            set_id (int): The ID of the set this game belongs to
            game_number (int): The game number within the set (1, 2, 3, etc.)
        """
        self.id = game_id
        self.player1 = player1
        self.player2 = player2
        self.winner = winner
        self.server = server
        self.set_id = set_id
        self.game_number = game_number
        self.points = []  # List to store Point objects
        self.in_progress = True

    def __str__(self):
        """Return string representation of the game."""
        server_info = f" (Server: {self.server.display_name})" if self.server else ""
        if self.winner:
            return f"Game {self.game_number}: {self.player1.name} vs {self.player2.name}{server_info} - Winner: {self.winner.name}"
        return f"Game {self.game_number}: {self.player1.name} vs {self.player2.name}{server_info} - No winner yet"

    def __repr__(self):
        """Return detailed string representation of the game."""
        return f"Game(id={self.id}, player1='{self.player1.name}', player2='{self.player2.name}', winner='{self.winner.name if self.winner else None}', server='{self.server.name if self.server else None}', set_id={self.set_id}, game_number={self.game_number})"

    def is_complete(self):
        """Check if the game is complete."""
        return not self.in_progress

    def get_points_won(self):
        """Get the number of points won by each player."""
        if not self.points:
            return {self.player1.id: 0, self.player2.id: 0}

        player1_points = sum(1 for point in self.points if point.winner and point.winner.id == self.player1.id)
        player2_points = sum(1 for point in self.points if point.winner and point.winner.id == self.player2.id)

        return {
            self.player1.id: player1_points,
            self.player2.id: player2_points
        }

    def get_point_scores(self):
        """Get the current point scores in tennis format (0, 15, 30, 40, Deuce, Advantage)."""
        if not self.player1 or not self.player2:
            return {}

        points_won = self.get_points_won()
        player1_points = points_won[self.player1.id]
        player2_points = points_won[self.player2.id]

        # Convert raw points to tennis scoring
        def points_to_tennis_score(p1_points, p2_points):
            # Standard tennis scoring: 0, 15, 30, 40
            score_map = {0: "0", 1: "15", 2: "30", 3: "40"}

            # Handle deuce and advantage situations
            if p1_points >= 3 and p2_points >= 3:
                if p1_points == p2_points:
                    return "40", "40"  # Deuce (displayed as 40-40)
                elif p1_points > p2_points:
                    return "A", "40"   # Advantage player1
                else:
                    return "40", "A"   # Advantage player2

            # Standard scoring
            p1_score = score_map.get(p1_points, "40")
            p2_score = score_map.get(p2_points, "40")

            return p1_score, p2_score

        p1_score, p2_score = points_to_tennis_score(player1_points, player2_points)

        return {
            self.player1.id: p1_score,
            self.player2.id: p2_score
        }

    def simulate_next_point(self):
        """Simulate the next point in the game with realistic serving mechanics."""
        if not self.in_progress:
            return None

        from backend.models.point import Point
        import random

        # Serve mechanics with realistic percentages
        first_serve_percentage = 0.67  # 67% chance of first serve going in
        first_serve_win_percentage = 0.75  # 75% chance of winning point on first serve
        second_serve_win_percentage = 0.50  # 50% chance of winning point on second serve

        # Determine if first serve goes in
        first_serve_goes_in = random.random() < first_serve_percentage

        if first_serve_goes_in:
            # First serve went in - determine point winner based on first serve win percentage
            server_wins_point = random.random() < first_serve_win_percentage
            serve_number = 1
        else:
            # First serve missed - second serve (assume second serve always goes in)
            server_wins_point = random.random() < second_serve_win_percentage
            serve_number = 2

        # Determine point winner
        point_winner = self.server if server_wins_point else (self.player1 if self.server.id == self.player2.id else self.player2)

        # Create and add the point
        point_number = len(self.points) + 1
        point = Point(
            player1=self.player1,
            player2=self.player2,
            winner=point_winner,
            server=self.server,
            game_id=self.id,
            point_number=point_number,
            serve_number=serve_number
        )
        self.points.append(point)

        # Check if game is won
        self._check_game_completion()

        return point_winner

    def _check_game_completion(self):
        """Check if the game is complete and set winner."""
        points_won = self.get_points_won()
        player1_points = points_won[self.player1.id]
        player2_points = points_won[self.player2.id]

        # Game won with 4+ points and 2+ point lead
        if player1_points >= 4 and player1_points - player2_points >= 2:
            self.winner = self.player1
            self.in_progress = False
        elif player2_points >= 4 and player2_points - player1_points >= 2:
            self.winner = self.player2
            self.in_progress = False

    def add_point(self, point_winner):
        """Add a point to the game with the specified winner."""
        from backend.models.point import Point

        point_number = len(self.points) + 1
        point = Point(
            player1=self.player1,
            player2=self.player2,
            winner=point_winner,
            server=self.server,
            game_id=self.id,
            point_number=point_number
        )
        self.points.append(point)
        self._check_game_completion()

    def simulate_complete_game(self):
        """Simulate the entire game using realistic point-by-point mechanics.

        Returns:
            Player: The winner of the game
        """
        while self.in_progress:
            self.simulate_next_point()
        return self.winner

    def _is_game_complete(self, p1_points, p2_points):
        """Check if a game is complete using tennis scoring rules.

        Tennis game rules:
        - Need at least 4 points to win
        - Must lead by at least 2 points
        - If tied at 3-3 or higher, continue until 2-point lead
        """
        max_points = max(p1_points, p2_points)
        min_points = min(p1_points, p2_points)

        # Need at least 4 points to win
        if max_points < 4:
            return False

        # Must lead by at least 2 points
        if max_points - min_points >= 2:
            return True

        return False

    def to_dict(self):
        """Convert game to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'player1': self.player1.to_dict() if self.player1 else None,
            'player2': self.player2.to_dict() if self.player2 else None,
            'winner': self.winner.to_dict() if self.winner else None,
            'winner_id': self.winner.id if self.winner else None,
            'server': self.server.to_dict() if self.server else None,
            'server_id': self.server.id if self.server else None,
            'set_id': self.set_id,
            'game_number': self.game_number,
            'points': [point.to_dict() for point in self.points],
            'points_won': self.get_points_won() if self.winner else None
        }

    def get_opponent(self, player):
        """Get the opponent of the specified player."""
        if player.id == self.player1.id:
            return self.player2
        elif player.id == self.player2.id:
            return self.player1
        else:
            raise ValueError("Player is not part of this game")
