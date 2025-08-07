class Point:
    """Represents a tennis point within a game or tiebreak."""

    def __init__(self, point_id=None, player1=None, player2=None, winner=None, server=None, game_id=None, tiebreak_id=None, point_number=None, serve_number=1):
        """Initialize a point between two players.

        Args:
            point_id (int): The database ID (optional)
            player1 (Player): The first player
            player2 (Player): The second player
            winner (Player): The winning player (optional, determined by simulation)
            server (Player): The player who serves this point
            game_id (int): The ID of the game this point belongs to (optional)
            tiebreak_id (int): The ID of the tiebreak this point belongs to (optional)
            point_number (int): The point number within the game/tiebreak (1, 2, 3, etc.)
            serve_number (int): Which serve this point was won/lost on (1 or 2)
        """
        self.id = point_id
        self.player1 = player1
        self.player2 = player2
        self.winner = winner
        self.server = server
        self.game_id = game_id
        self.tiebreak_id = tiebreak_id
        self.point_number = point_number
        self.serve_number = serve_number

        # Validation: point must belong to either a game or tiebreak, but not both
        # Only validate if both IDs are explicitly provided (not None)
        # During simulation, points are created before game/tiebreak IDs are assigned
        if game_id is not None and tiebreak_id is not None:
            raise ValueError("Point cannot belong to both a game and a tiebreak")

    def __str__(self):
        """Return string representation of the point."""
        context = "Game" if self.game_id else "Tiebreak"
        server_info = f" (Server: {self.server.display_name})" if self.server else ""
        if self.winner:
            return f"{context} Point {self.point_number}: {self.player1.name} vs {self.player2.name}{server_info} - Winner: {self.winner.name}"
        return f"{context} Point {self.point_number}: {self.player1.name} vs {self.player2.name}{server_info} - No winner yet"

    def __repr__(self):
        """Return detailed string representation of the point."""
        return f"Point(id={self.id}, player1='{self.player1.name}', player2='{self.player2.name}', winner='{self.winner.name if self.winner else None}', server='{self.server.name if self.server else None}', game_id={self.game_id}, tiebreak_id={self.tiebreak_id}, point_number={self.point_number})"

    def to_dict(self):
        """Convert point to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'player1': self.player1.to_dict() if self.player1 else None,
            'player2': self.player2.to_dict() if self.player2 else None,
            'winner': self.winner.to_dict() if self.winner else None,
            'winner_id': self.winner.id if self.winner else None,
            'server': self.server.to_dict() if self.server else None,
            'server_id': self.server.id if self.server else None,
            'game_id': self.game_id,
            'tiebreak_id': self.tiebreak_id,
            'point_number': self.point_number,
            'serve_number': self.serve_number
        }

    def get_opponent(self, player):
        """Get the opponent of the specified player."""
        if player.id == self.player1.id:
            return self.player2
        elif player.id == self.player2.id:
            return self.player1
        else:
            raise ValueError("Player is not part of this point")
