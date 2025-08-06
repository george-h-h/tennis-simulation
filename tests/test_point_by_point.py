"""
Unit tests for point-by-point match simulation to debug scoring issues.
"""

import unittest
import sys
import os

# Add the project root directory to the Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from backend.models.match import Match
from backend.models.player import Player
from backend.services.match_simulator import MatchSimulator


class TestPointByPointSimulation(unittest.TestCase):
    """Test point-by-point simulation flow to debug scoring issues."""

    def setUp(self):
        """Set up test fixtures."""
        # Create test players
        self.player1 = Player(
            player_id=1,
            first_name="Test",
            last_name="Player1",
            country="USA",
            handedness="RIGHT",
            backhand="TWO_HANDED"
        )

        self.player2 = Player(
            player_id=2,
            first_name="Test",
            last_name="Player2",
            country="GBR",
            handedness="RIGHT",
            backhand="TWO_HANDED"
        )

    def test_point_by_point_scoring_flow(self):
        """Test that point-by-point simulation maintains correct scoring."""
        print("\n=== Testing Point-by-Point Simulation Flow ===")

        # Create a match for simulation
        match = Match(
            match_id=999,
            player1=self.player1,
            player2=self.player2,
            best_of=3
        )

        # Initialize the simulator
        simulator = MatchSimulator(match)

        print(f"Initial match state:")
        print(f"  - Match in progress: {match.in_progress}")
        print(f"  - Current set: {match.current_set}")
        if match.current_set:
            print(f"  - Current game: {match.current_set.current_game}")

        # Simulate first few points and track scores
        for point_num in range(1, 6):  # Simulate 5 points
            print(f"\n--- Simulating Point {point_num} ---")

            # Get state before point
            print("Before point:")
            if match.current_set and match.current_set.current_game:
                current_game = match.current_set.current_game
                print(f"  - Current game ID: {current_game.id}")
                print(f"  - Game in progress: {current_game.in_progress}")
                print(f"  - Number of points in game: {len(current_game.points)}")
                scores = current_game.get_point_scores()
                print(f"  - Point scores: {scores}")

            # Simulate the point
            result = simulator.simulate_next_point()

            # Get state after point
            print(f"Point result: {result['point_winner']} won")
            print("After point:")
            if match.current_set and match.current_set.current_game:
                current_game = match.current_set.current_game
                print(f"  - Current game ID: {current_game.id}")
                print(f"  - Game in progress: {current_game.in_progress}")
                print(f"  - Number of points in game: {len(current_game.points)}")
                scores = current_game.get_point_scores()
                print(f"  - Point scores: {scores}")

                # Check if this is the same game object
                if point_num > 1:
                    print(f"  - Same game as previous? {current_game.id == previous_game_id}")
            else:
                print("  - No current game!")

            # Store current game ID for next iteration
            if match.current_set and match.current_set.current_game:
                previous_game_id = match.current_set.current_game.id

            # Check if match is complete
            if result['match_complete']:
                print("Match completed!")
                break

        print("\n=== Test Complete ===")

    def test_game_completion_logic(self):
        """Test the game completion logic specifically."""
        print("\n=== Testing Game Completion Logic ===")

        # Create a match and get to the first game
        match = Match(match_id=998, player1=self.player1, player2=self.player2, best_of=3)
        simulator = MatchSimulator(match)

        # Simulate one point to initialize
        simulator.simulate_next_point()

        current_game = match.current_set.current_game
        print(f"Game completion logic test:")
        print(f"  - Initial game in progress: {current_game.in_progress}")
        print(f"  - Initial game complete: {current_game.is_complete()}")

        # Manually add points to test completion logic
        from backend.models.point import Point

        # Add 4 points for player 1 (should win game 4-0)
        for i in range(4):
            point = Point(
                player1=self.player1,
                player2=self.player2,
                winner=self.player1,
                server=current_game.server,
                game_id=current_game.id,
                point_number=i + 1
            )
            current_game.points.append(point)
            current_game._check_game_completion()

            print(f"  - After {i+1} points: in_progress={current_game.in_progress}, complete={current_game.is_complete()}, winner={current_game.winner}")

        print("Game completion logic test complete")

    def test_scoring_calculation(self):
        """Test the scoring calculation specifically."""
        print("\n=== Testing Scoring Calculation ===")

        # Create a game manually and test scoring
        from backend.models.game import Game
        from backend.models.point import Point

        game = Game(
            game_id=777,
            player1=self.player1,
            player2=self.player2,
            server=self.player1,
            game_number=1
        )

        print("Testing point score calculation:")

        # Test with no points
        scores = game.get_point_scores()
        print(f"  - 0 points: {scores}")

        # Add point for player 1
        point1 = Point(
            player1=self.player1,
            player2=self.player2,
            winner=self.player1,
            server=self.player1,
            point_number=1
        )
        game.points.append(point1)
        scores = game.get_point_scores()
        print(f"  - 1 point (Player1): {scores}")

        # Add point for player 2
        point2 = Point(
            player1=self.player1,
            player2=self.player2,
            winner=self.player2,
            server=self.player1,
            point_number=2
        )
        game.points.append(point2)
        scores = game.get_point_scores()
        print(f"  - 2 points (1-1): {scores}")

        print("Scoring calculation test complete")


if __name__ == '__main__':
    # Run the tests with verbose output
    unittest.main(verbosity=2)
