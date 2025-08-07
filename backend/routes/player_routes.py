from flask import Blueprint, request, jsonify
from backend.services.player_service import PlayerService

# Create a blueprint for player routes
player_bp = Blueprint('players', __name__)

# Use a single service instance (singleton pattern) for better performance
player_service = PlayerService()

@player_bp.route('/players', methods=['GET'])
def get_all_players():
    """Get all players."""
    try:
        players = player_service.get_all_players()
        return jsonify({
            'success': True,
            'data': [player.to_dict() for player in players]
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@player_bp.route('/players/<int:player_id>', methods=['GET'])
def get_player(player_id):
    """Get a specific player by ID."""
    try:
        player = player_service.get_player_by_id(player_id)
        if player:
            return jsonify({
                'success': True,
                'data': player.to_dict()
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Player not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@player_bp.route('/players', methods=['POST'])
def create_player():
    """Create a new player - supports both single 'name' and 'first_name'/'last_name' formats."""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400

        # Handle both frontend formats for backward compatibility
        if 'name' in data:
            # Frontend sends single name - split it
            name_parts = data['name'].strip().split(' ', 1)
            first_name = name_parts[0]
            last_name = name_parts[1] if len(name_parts) > 1 else ''
        elif 'firstName' in data and 'lastName' in data:
            # Frontend camelCase format
            first_name = data['firstName']
            last_name = data['lastName']
        elif 'first_name' in data and 'last_name' in data:
            # Backend underscore format
            first_name = data['first_name']
            last_name = data['last_name']
        else:
            return jsonify({
                'success': False,
                'error': 'Missing required field: name (or firstName/lastName)'
            }), 400

        # Validate other required fields
        required_fields = ['country', 'handedness', 'backhand']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400

        player = player_service.create_player(
            first_name,
            last_name,
            data['country'],
            data['handedness'],
            data['backhand']
        )

        return jsonify({
            'success': True,
            'data': player.to_dict()
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@player_bp.route('/players/<int:player_id>', methods=['PUT'])
def update_player(player_id):
    """Update an existing player - supports both single 'name' and 'first_name'/'last_name' formats."""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400

        # Handle both frontend formats for backward compatibility
        if 'name' in data:
            # Frontend sends single name - split it
            name_parts = data['name'].strip().split(' ', 1)
            first_name = name_parts[0]
            last_name = name_parts[1] if len(name_parts) > 1 else ''
        elif 'firstName' in data and 'lastName' in data:
            # Frontend camelCase format
            first_name = data['firstName']
            last_name = data['lastName']
        elif 'first_name' in data and 'last_name' in data:
            # Backend underscore format
            first_name = data['first_name']
            last_name = data['last_name']
        else:
            return jsonify({
                'success': False,
                'error': 'Missing required field: name (or firstName/lastName)'
            }), 400

        # Validate other required fields
        required_fields = ['country', 'handedness', 'backhand']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400

        player = player_service.update_player(
            player_id,
            first_name,
            last_name,
            data['country'],
            data['handedness'],
            data['backhand']
        )

        return jsonify({
            'success': True,
            'data': player.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@player_bp.route('/players/<int:player_id>', methods=['DELETE'])
def delete_player(player_id):
    """Delete a player by ID."""
    try:
        player_service.delete_player(player_id)
        return jsonify({
            'success': True,
            'message': 'Player deleted successfully'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@player_bp.route('/players/country/<country>', methods=['GET'])
def get_players_by_country(country):
    """Get all players from a specific country."""
    try:
        players = player_service.get_players_by_country(country)
        return jsonify({
            'success': True,
            'data': [player.to_dict() for player in players],
            'country': country
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@player_bp.route('/countries', methods=['GET'])
def get_countries():
    """Get list of all unique countries."""
    try:
        countries = player_service.get_countries()
        return jsonify({
            'success': True,
            'data': countries
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@player_bp.route('/players/initialize', methods=['POST'])
def initialize_database():
    """Initialize the database tables."""
    try:
        player_service.initialize_database()
        return jsonify({
            'success': True,
            'message': 'Database initialized successfully'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
