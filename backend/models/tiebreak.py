class Tiebreak:
    """Represents a tennis tiebreak within a set."""

    def __init__(self, tiebreak_id=None, set_id=None, player1=None, player2=None, winner=None, first_server=None):
        """Initialize a tiebreak between two players.

        Args:
            tiebreak_id (int): The database ID (optional)
            set_id (int): The set this tiebreak belongs to
            player1 (Player): The first player
            player2 (Player): The second player
            winner (Player): The winning player (optional, determined by simulation)
            first_server (Player): The player who serves the first point of tiebreak
        """
        self.id = tiebreak_id
        self.set_id = set_id
        self.player1 = player1
        self.player2 = player2
        self.winner = winner
        self.first_server = first_server  # Who serves the first point
        self.points = []  # List to store Point objects
        self.in_progress = True

    def is_complete(self):
        """Check if the tiebreak is complete."""
        return not self.in_progress

    def simulate_next_point(self):
        """Simulate the next point in the tiebreak with realistic serving mechanics."""
        if not self.in_progress:
            return None

        from backend.models.point import Point
        import random

        # Determine who serves this point
        current_server = self._get_current_server()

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
        point_winner = current_server if server_wins_point else self.get_opponent(current_server)

        # Create and add the point
        point_number = len(self.points) + 1
        point = Point(
            player1=self.player1,
            player2=self.player2,
            winner=point_winner,
            server=current_server,
            tiebreak_id=self.id,
            point_number=point_number,
            serve_number=serve_number
        )
        self.points.append(point)

        # Check if tiebreak is won
        self._check_tiebreak_completion()

        return point_winner

    def _get_current_server(self):
        """Determine who serves the current point in tiebreak."""
        point_number = len(self.points) + 1

        # First point is served by first_server
        if point_number == 1:
            return self.first_server

        # In tiebreak: server changes after first point, then every 2 points
        # Points 1: first_server
        # Points 2,3: opponent
        # Points 4,5: first_server
        # Points 6,7: opponent, etc.

        serving_changes = (point_number - 1) // 2
        if serving_changes % 2 == 0:
            return self.first_server
        else:
            return self.get_opponent(self.first_server)

    def _check_tiebreak_completion(self):
        """Check if the tiebreak is complete and set winner."""
        player1_points = sum(1 for point in self.points if point.winner and point.winner.id == self.player1.id)
        player2_points = sum(1 for point in self.points if point.winner and point.winner.id == self.player2.id)

        # Tiebreak won with 7+ points and 2+ point lead
        if player1_points >= 7 and player1_points - player2_points >= 2:
            self.winner = self.player1
            self.in_progress = False
        elif player2_points >= 7 and player2_points - player1_points >= 2:
            self.winner = self.player2
            self.in_progress = False

    def add_point(self, point_winner):
        """Add a point to the tiebreak with the specified winner."""
        from backend.models.point import Point

        current_server = self._get_current_server()
        point_number = len(self.points) + 1
        point = Point(
            player1=self.player1,
            player2=self.player2,
            winner=point_winner,
            server=current_server,
            tiebreak_id=self.id,
            point_number=point_number
        )
        self.points.append(point)
        self._check_tiebreak_completion()

    def __str__(self):
        """Return string representation of the tiebreak."""
        server_info = f" (First server: {self.first_server.display_name})" if self.first_server else ""
        if self.winner:
            points_won = self.get_points_won()
            return f"Tiebreak: {self.player1.name} vs {self.player2.name}{server_info} - Winner: {self.winner.name} ({points_won[self.winner.id]}-{points_won[self.get_opponent(self.winner).id]})"
        return f"Tiebreak: {self.player1.name} vs {self.player2.name}{server_info} - In progress"

    def __repr__(self):
        """Return detailed string representation of the tiebreak."""
        return f"Tiebreak(id={self.id}, set_id={self.set_id}, player1='{self.player1.name}', player2='{self.player2.name}', winner='{self.winner.name if self.winner else None}', first_server='{self.first_server.name if self.first_server else None}')"

    def to_dict(self):
        """Convert tiebreak to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'set_id': self.set_id,
            'player1': self.player1.to_dict() if self.player1 else None,
            'player2': self.player2.to_dict() if self.player2 else None,
            'winner': self.winner.to_dict() if self.winner else None,
            'winner_id': self.winner.id if self.winner else None,
            'points': [point.to_dict() for point in self.points],
            'points_won': self.get_points_won() if self.winner else None,
            'score': self.get_score_string()
        }

    def simulate_complete_tiebreak(self):
        """Simulate the entire tiebreak using realistic point-by-point mechanics.

        Returns:
            Player: The winner of the tiebreak
        """
        while self.in_progress:
            self.simulate_next_point()
        return self.winner

    def get_points_won(self):
        """Get the number of points won by each player in this tiebreak."""
        if not self.points:
            return {self.player1.id: 0, self.player2.id: 0}

        player1_points = sum(1 for point in self.points if point.winner and point.winner.id == self.player1.id)
        player2_points = sum(1 for point in self.points if point.winner and point.winner.id == self.player2.id)

        return {
            self.player1.id: player1_points,
            self.player2.id: player2_points
        }

    def get_score_string(self):
        """Get a formatted score string for the tiebreak (e.g., '7-5')."""
        if not self.winner:
            points_won = self.get_points_won()
            return f"{points_won[self.player1.id]}-{points_won[self.player2.id]}"

        points_won = self.get_points_won()
        return f"{points_won[self.winner.id]}-{points_won[self.get_opponent(self.winner).id]}"

    def get_opponent(self, player):
        """Get the opponent of the specified player."""
        if player.id == self.player1.id:
            return self.player2
        elif player.id == self.player2.id:
            return self.player1
        else:
            raise ValueError("Player is not part of this tiebreak")
