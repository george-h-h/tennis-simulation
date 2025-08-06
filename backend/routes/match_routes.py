from flask import Blueprint, request, jsonify
from backend.services.match_service import MatchService
from backend.services.player_service import PlayerService

# Create a blueprint for match routes
match_bp = Blueprint('matches', __name__)

# Use singleton service instances for better performance
match_service = MatchService()
player_service = PlayerService()

@match_bp.route('/matches', methods=['GET'])
def get_all_matches():
    """Get all matches with optimized performance."""
    try:
        matches = match_service.get_all_matches()
        return jsonify({
            'success': True,
            'data': [match.to_dict() for match in matches]
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@match_bp.route('/matches/<int:match_id>', methods=['GET'])
def get_match(match_id):
    """Get a specific match by ID with optimized performance."""
    try:
        match = match_service.get_match_by_id(match_id)
        if match:
            return jsonify({
                'success': True,
                'data': match.to_dict()
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Match not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@match_bp.route('/matches', methods=['POST'])
def create_match():
    """Create a new match between two players with optimized performance."""
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400

        # Validate required fields
        required_fields = ['player1_id', 'player2_id', 'best_of']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400

        # Validate best_of value
        if data['best_of'] not in [3, 5]:
            return jsonify({
                'success': False,
                'error': 'best_of must be either 3 or 5'
            }), 400

        # Validate players exist and are different
        if data['player1_id'] == data['player2_id']:
            return jsonify({
                'success': False,
                'error': 'Players must be different'
            }), 400

        # Verify players exist (this also validates the IDs)
        player1 = player_service.get_player_by_id(data['player1_id'])
        player2 = player_service.get_player_by_id(data['player2_id'])

        if not player1:
            return jsonify({
                'success': False,
                'error': f'Player with ID {data["player1_id"]} not found'
            }), 404

        if not player2:
            return jsonify({
                'success': False,
                'error': f'Player with ID {data["player2_id"]} not found'
            }), 404

        # Create and simulate the match
        match = match_service.create_match(
            player1,
            player2,
            data['best_of']
        )

        return jsonify({
            'success': True,
            'data': match.to_dict(),
            'message': f'Match created successfully between {player1.get_display_name()} and {player2.get_display_name()}'
        }), 201

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@match_bp.route('/matches/<int:match_id>', methods=['DELETE'])
def delete_match(match_id):
    """Delete a match by ID with optimized performance."""
    try:
        success = match_service.delete_match(match_id)
        if success:
            return jsonify({
                'success': True,
                'message': 'Match deleted successfully'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Match not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@match_bp.route('/players/<int:player_id>/matches', methods=['GET'])
def get_player_matches(player_id):
    """Get all matches for a specific player."""
    try:
        # Verify player exists
        player = player_service.get_player_by_id(player_id)
        if not player:
            return jsonify({
                'success': False,
                'error': 'Player not found'
            }), 404

        matches = match_service.get_player_matches(player_id)
        return jsonify({
            'success': True,
            'data': [match.to_dict() for match in matches],
            'player': player.to_dict()
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@match_bp.route('/matches/simulate', methods=['POST'])
def create_match_for_simulation():
    """Create a new match for point-by-point simulation."""
    try:
        data = request.get_json()

        # Validate required fields
        if not data or 'player1_id' not in data or 'player2_id' not in data:
            return jsonify({'error': 'player1_id and player2_id are required'}), 400

        # Get best_of with default
        best_of = data.get('best_of', 3)

        # Get players
        player1 = player_service.get_player_by_id(data['player1_id'])
        player2 = player_service.get_player_by_id(data['player2_id'])

        if not player1:
            return jsonify({'error': f'Player with ID {data["player1_id"]} not found'}), 404
        if not player2:
            return jsonify({'error': f'Player with ID {data["player2_id"]} not found'}), 404

        # Create match for simulation
        match = match_service.create_match_for_simulation(player1, player2, best_of)

        return jsonify({
            'message': 'Match created for simulation',
            'match': {
                'id': match.id,
                'player1': player1.to_dict(),
                'player2': player2.to_dict(),
                'best_of': match.best_of,
                'in_progress': match.in_progress
            }
        }), 201

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@match_bp.route('/matches/<int:match_id>/next-point', methods=['POST'])
def simulate_next_point(match_id):
    """Simulate the next point in a match."""
    try:
        result = match_service.simulate_next_point(match_id)
        return jsonify(result), 200

    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@match_bp.route('/matches/<int:match_id>/state', methods=['GET'])
def get_match_simulation_state(match_id):
    """Get the current simulation state of a match."""
    try:
        state = match_service.get_match_simulation_state(match_id)
        return jsonify(state), 200

    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@match_bp.route('/matches/<int:match_id>/simulate-to-end', methods=['POST'])
def simulate_match_to_end(match_id):
    """Simulate a match to completion (multiple points at once)."""
    try:
        # Get the match
        match = match_service.get_match(match_id)
        if not match:
            return jsonify({'error': f'Match with ID {match_id} not found'}), 404

        if not match.in_progress:
            return jsonify({'error': 'Match is already complete'}), 400

        # Keep simulating points until match is complete
        points_simulated = 0
        max_points = 1000  # Safety limit to prevent infinite loops

        while match.in_progress and points_simulated < max_points:
            result = match_service.simulate_next_point(match_id)
            points_simulated += 1

            if result['match_complete']:
                break

        # Get final state
        final_state = match_service.get_match_simulation_state(match_id)

        return jsonify({
            'message': f'Match completed after {points_simulated} points',
            'points_simulated': points_simulated,
            'final_state': final_state
        }), 200

    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@match_bp.route('/matches/in-progress', methods=['GET'])
def get_in_progress_matches():
    """Get all matches that are currently in progress for resuming simulation."""
    try:
        matches = match_service.get_in_progress_matches()

        # Convert matches to a format suitable for the frontend
        matches_data = []
        for match in matches:
            # Get current score summary for each match
            try:
                summary = match_service.get_match_summary_for_resume(match.id)
                matches_data.append({
                    'id': match.id,
                    'player1': match.player1.to_dict(),
                    'player2': match.player2.to_dict(),
                    'best_of': match.best_of,
                    'current_score': summary['current_score'],
                    'status': summary['status'],
                    'created_at': summary.get('created_at')
                })
            except Exception as e:
                # If we can't get summary, still include basic match info
                matches_data.append({
                    'id': match.id,
                    'player1': match.player1.to_dict(),
                    'player2': match.player2.to_dict(),
                    'best_of': match.best_of,
                    'current_score': None,
                    'status': 'Match in progress',
                    'created_at': None
                })

        return jsonify({
            'success': True,
            'matches': matches_data
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@match_bp.route('/matches/<int:match_id>/resume', methods=['POST'])
def resume_match_simulation(match_id):
    """Resume point-by-point simulation for an existing in-progress match."""
    try:
        # Validate that match exists and is in progress
        match = match_service.get_match(match_id)
        if not match:
            return jsonify({
                'success': False,
                'error': f'Match with ID {match_id} not found'
            }), 404

        if not match.in_progress:
            return jsonify({
                'success': False,
                'error': f'Match {match_id} is already complete and cannot be resumed'
            }), 400

        # Get current state
        state = match_service.get_match_simulation_state(match_id)

        return jsonify({
            'success': True,
            'message': 'Match resumed successfully',
            'match': {
                'id': match.id,
                'player1': match.player1.to_dict(),
                'player2': match.player2.to_dict(),
                'best_of': match.best_of,
                'in_progress': match.in_progress
            },
            'current_state': state
        }), 200

    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
