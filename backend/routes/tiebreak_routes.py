from flask import Blueprint, request, jsonify
from backend.services.tiebreak_service import TiebreakService

# Create a blueprint for tiebreak routes
tiebreak_bp = Blueprint('tiebreaks', __name__)
tiebreak_service = TiebreakService()

@tiebreak_bp.route('/tiebreaks', methods=['GET'])
def get_all_tiebreaks():
    """Get all tiebreaks."""
    try:
        # This endpoint might not be commonly used, but included for completeness
        return jsonify({
            'success': True,
            'message': 'Use /sets/{set_id}/tiebreaks to get tiebreaks for a specific set'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@tiebreak_bp.route('/tiebreaks/<int:tiebreak_id>', methods=['GET'])
def get_tiebreak(tiebreak_id):
    """Get a specific tiebreak by ID."""
    try:
        tiebreak = tiebreak_service.get_tiebreak_by_id(tiebreak_id)
        if tiebreak:
            return jsonify({
                'success': True,
                'data': tiebreak.to_dict()
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Tiebreak not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@tiebreak_bp.route('/sets/<int:set_id>/tiebreaks', methods=['GET'])
def get_tiebreaks_for_set(set_id):
    """Get all tiebreaks for a specific set."""
    try:
        tiebreaks = tiebreak_service.get_tiebreaks_by_set_id(set_id)
        return jsonify({
            'success': True,
            'data': [tiebreak.to_dict() for tiebreak in tiebreaks]
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@tiebreak_bp.route('/tiebreaks', methods=['POST'])
def create_tiebreak():
    """Create a new tiebreak."""
    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['set_id', 'player1_id', 'player2_id']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400

        tiebreak = tiebreak_service.create_tiebreak(
            data['set_id'],
            data['player1_id'],
            data['player2_id']
        )

        return jsonify({
            'success': True,
            'data': tiebreak.to_dict()
        }), 201

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
