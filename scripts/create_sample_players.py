#!/usr/bin/env python3
"""
Script to create sample tennis players in the database.
This will populate the database with the top 50 ATP players with realistic ratings.
"""

import os
import sys

# Add the parent directory to the Python path so we can import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.player_service import PlayerService

def create_sample_players():
    """Create the top 50 ATP players with their real characteristics and ratings."""

    player_service = PlayerService()

    # Top 50 ATP players with realistic skill ratings (0-100 scale)
    # Ratings based on playing style: serve, return, forehand, backhand, volley, power, feel, speed, clutch
    players_data = [
        {
            'first_name': 'Jannik', 'last_name': 'Sinner', 'country': 'Italy',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 85, 'return_rating': 92, 'forehand_rating': 94, 'backhand_rating': 96,
            'volley_rating': 78, 'power_rating': 90, 'feel_rating': 88, 'speed_rating': 85, 'clutch_rating': 95
        },
        {
            'first_name': 'Alexander', 'last_name': 'Zverev', 'country': 'Germany',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 94, 'return_rating': 85, 'forehand_rating': 88, 'backhand_rating': 90,
            'volley_rating': 75, 'power_rating': 92, 'feel_rating': 82, 'speed_rating': 80, 'clutch_rating': 78
        },
        {
            'first_name': 'Carlos', 'last_name': 'Alcaraz', 'country': 'Spain',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 88, 'return_rating': 90, 'forehand_rating': 96, 'backhand_rating': 92,
            'volley_rating': 85, 'power_rating': 94, 'feel_rating': 92, 'speed_rating': 98, 'clutch_rating': 96
        },
        {
            'first_name': 'Novak', 'last_name': 'Djokovic', 'country': 'Serbia',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 88, 'return_rating': 98, 'forehand_rating': 92, 'backhand_rating': 95,
            'volley_rating': 82, 'power_rating': 85, 'feel_rating': 96, 'speed_rating': 85, 'clutch_rating': 99
        },
        {
            'first_name': 'Daniil', 'last_name': 'Medvedev', 'country': 'Russia',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 85, 'return_rating': 95, 'forehand_rating': 85, 'backhand_rating': 92,
            'volley_rating': 70, 'power_rating': 82, 'feel_rating': 90, 'speed_rating': 82, 'clutch_rating': 88
        },
        {
            'first_name': 'Taylor', 'last_name': 'Fritz', 'country': 'United States',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 90, 'return_rating': 82, 'forehand_rating': 88, 'backhand_rating': 85,
            'volley_rating': 78, 'power_rating': 90, 'feel_rating': 80, 'speed_rating': 80, 'clutch_rating': 82
        },
        {
            'first_name': 'Casper', 'last_name': 'Ruud', 'country': 'Norway',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 80, 'return_rating': 85, 'forehand_rating': 90, 'backhand_rating': 88,
            'volley_rating': 75, 'power_rating': 85, 'feel_rating': 88, 'speed_rating': 78, 'clutch_rating': 85
        },
        {
            'first_name': 'Andrey', 'last_name': 'Rublev', 'country': 'Russia',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 82, 'return_rating': 80, 'forehand_rating': 95, 'backhand_rating': 85,
            'volley_rating': 72, 'power_rating': 96, 'feel_rating': 75, 'speed_rating': 82, 'clutch_rating': 78
        },
        {
            'first_name': 'Alex', 'last_name': 'de Minaur', 'country': 'Australia',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 75, 'return_rating': 88, 'forehand_rating': 82, 'backhand_rating': 85,
            'volley_rating': 78, 'power_rating': 75, 'feel_rating': 85, 'speed_rating': 95, 'clutch_rating': 82
        },
        {
            'first_name': 'Grigor', 'last_name': 'Dimitrov', 'country': 'Bulgaria',
            'handedness': 'RIGHT', 'backhand': 'ONE_HANDED',
            'serve_rating': 85, 'return_rating': 82, 'forehand_rating': 88, 'backhand_rating': 90,
            'volley_rating': 85, 'power_rating': 82, 'feel_rating': 92, 'speed_rating': 80, 'clutch_rating': 80
        },
        {
            'first_name': 'Stefanos', 'last_name': 'Tsitsipas', 'country': 'Greece',
            'handedness': 'RIGHT', 'backhand': 'ONE_HANDED',
            'serve_rating': 88, 'return_rating': 78, 'forehand_rating': 92, 'backhand_rating': 85,
            'volley_rating': 80, 'power_rating': 88, 'feel_rating': 85, 'speed_rating': 78, 'clutch_rating': 75
        },
        {
            'first_name': 'Tommy', 'last_name': 'Paul', 'country': 'United States',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 82, 'return_rating': 85, 'forehand_rating': 85, 'backhand_rating': 82,
            'volley_rating': 78, 'power_rating': 80, 'feel_rating': 82, 'speed_rating': 82, 'clutch_rating': 80
        },
        {
            'first_name': 'Holger', 'last_name': 'Rune', 'country': 'Denmark',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 80, 'return_rating': 88, 'forehand_rating': 88, 'backhand_rating': 90,
            'volley_rating': 75, 'power_rating': 85, 'feel_rating': 85, 'speed_rating': 85, 'clutch_rating': 82
        },
        {
            'first_name': 'Lorenzo', 'last_name': 'Musetti', 'country': 'Italy',
            'handedness': 'RIGHT', 'backhand': 'ONE_HANDED',
            'serve_rating': 78, 'return_rating': 82, 'forehand_rating': 85, 'backhand_rating': 88,
            'volley_rating': 82, 'power_rating': 78, 'feel_rating': 90, 'speed_rating': 80, 'clutch_rating': 78
        },
        {
            'first_name': 'Jack', 'last_name': 'Draper', 'country': 'United Kingdom',
            'handedness': 'LEFT', 'backhand': 'TWO_HANDED',
            'serve_rating': 88, 'return_rating': 80, 'forehand_rating': 85, 'backhand_rating': 82,
            'volley_rating': 75, 'power_rating': 90, 'feel_rating': 78, 'speed_rating': 85, 'clutch_rating': 78
        },
        {
            'first_name': 'Ugo', 'last_name': 'Humbert', 'country': 'France',
            'handedness': 'LEFT', 'backhand': 'TWO_HANDED',
            'serve_rating': 85, 'return_rating': 80, 'forehand_rating': 82, 'backhand_rating': 80,
            'volley_rating': 78, 'power_rating': 82, 'feel_rating': 80, 'speed_rating': 82, 'clutch_rating': 75
        },
        {
            'first_name': 'Karen', 'last_name': 'Khachanov', 'country': 'Russia',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 88, 'return_rating': 78, 'forehand_rating': 85, 'backhand_rating': 82,
            'volley_rating': 75, 'power_rating': 90, 'feel_rating': 75, 'speed_rating': 75, 'clutch_rating': 78
        },
        {
            'first_name': 'Frances', 'last_name': 'Tiafoe', 'country': 'United States',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 85, 'return_rating': 80, 'forehand_rating': 88, 'backhand_rating': 78,
            'volley_rating': 80, 'power_rating': 88, 'feel_rating': 82, 'speed_rating': 88, 'clutch_rating': 82
        },
        {
            'first_name': 'Arthur', 'last_name': 'Fils', 'country': 'France',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 82, 'return_rating': 78, 'forehand_rating': 85, 'backhand_rating': 80,
            'volley_rating': 75, 'power_rating': 85, 'feel_rating': 78, 'speed_rating': 85, 'clutch_rating': 75
        },
        {
            'first_name': 'Sebastian', 'last_name': 'Korda', 'country': 'United States',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 85, 'return_rating': 78, 'forehand_rating': 85, 'backhand_rating': 80,
            'volley_rating': 78, 'power_rating': 85, 'feel_rating': 80, 'speed_rating': 80, 'clutch_rating': 75
        },
        {
            'first_name': 'Ben', 'last_name': 'Shelton', 'country': 'United States',
            'handedness': 'LEFT', 'backhand': 'TWO_HANDED',
            'serve_rating': 95, 'return_rating': 75, 'forehand_rating': 88, 'backhand_rating': 78,
            'volley_rating': 75, 'power_rating': 95, 'feel_rating': 75, 'speed_rating': 88, 'clutch_rating': 78
        },
        {
            'first_name': 'Matteo', 'last_name': 'Berrettini', 'country': 'Italy',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 92, 'return_rating': 75, 'forehand_rating': 92, 'backhand_rating': 78,
            'volley_rating': 80, 'power_rating': 94, 'feel_rating': 78, 'speed_rating': 75, 'clutch_rating': 80
        },
        {
            'first_name': 'Felix', 'last_name': 'Auger-Aliassime', 'country': 'Canada',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 90, 'return_rating': 75, 'forehand_rating': 85, 'backhand_rating': 80,
            'volley_rating': 75, 'power_rating': 88, 'feel_rating': 78, 'speed_rating': 85, 'clutch_rating': 72
        },
        {
            'first_name': 'Alejandro', 'last_name': 'Tabilo', 'country': 'Chile',
            'handedness': 'LEFT', 'backhand': 'TWO_HANDED',
            'serve_rating': 78, 'return_rating': 80, 'forehand_rating': 82, 'backhand_rating': 78,
            'volley_rating': 75, 'power_rating': 78, 'feel_rating': 80, 'speed_rating': 80, 'clutch_rating': 75
        },
        {
            'first_name': 'Flavio', 'last_name': 'Cobolli', 'country': 'Italy',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 75, 'return_rating': 78, 'forehand_rating': 80, 'backhand_rating': 78,
            'volley_rating': 75, 'power_rating': 75, 'feel_rating': 80, 'speed_rating': 78, 'clutch_rating': 75
        },
        {
            'first_name': 'Giovanni', 'last_name': 'Mpetshi Perricard', 'country': 'France',
            'handedness': 'RIGHT', 'backhand': 'ONE_HANDED',
            'serve_rating': 98, 'return_rating': 70, 'forehand_rating': 78, 'backhand_rating': 72,
            'volley_rating': 75, 'power_rating': 92, 'feel_rating': 70, 'speed_rating': 75, 'clutch_rating': 75
        },
        {
            'first_name': 'Jordan', 'last_name': 'Thompson', 'country': 'Australia',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 78, 'return_rating': 80, 'forehand_rating': 78, 'backhand_rating': 80,
            'volley_rating': 78, 'power_rating': 72, 'feel_rating': 82, 'speed_rating': 78, 'clutch_rating': 78
        },
        {
            'first_name': 'Francisco', 'last_name': 'Cerundolo', 'country': 'Argentina',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 75, 'return_rating': 78, 'forehand_rating': 82, 'backhand_rating': 78,
            'volley_rating': 72, 'power_rating': 78, 'feel_rating': 80, 'speed_rating': 80, 'clutch_rating': 75
        },
        {
            'first_name': 'Alexei', 'last_name': 'Popyrin', 'country': 'Australia',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 85, 'return_rating': 75, 'forehand_rating': 82, 'backhand_rating': 75,
            'volley_rating': 72, 'power_rating': 85, 'feel_rating': 75, 'speed_rating': 75, 'clutch_rating': 78
        },
        {
            'first_name': 'Tomas', 'last_name': 'Machac', 'country': 'Czech Republic',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 78, 'return_rating': 80, 'forehand_rating': 80, 'backhand_rating': 82,
            'volley_rating': 78, 'power_rating': 78, 'feel_rating': 78, 'speed_rating': 82, 'clutch_rating': 80
        },
        {
            'first_name': 'Brandon', 'last_name': 'Nakashima', 'country': 'United States',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 78, 'return_rating': 78, 'forehand_rating': 78, 'backhand_rating': 80,
            'volley_rating': 75, 'power_rating': 75, 'feel_rating': 80, 'speed_rating': 78, 'clutch_rating': 75
        },
        {
            'first_name': 'Nicolas', 'last_name': 'Jarry', 'country': 'Chile',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 88, 'return_rating': 72, 'forehand_rating': 80, 'backhand_rating': 75,
            'volley_rating': 75, 'power_rating': 85, 'feel_rating': 72, 'speed_rating': 70, 'clutch_rating': 75
        },
        {
            'first_name': 'Matteo', 'last_name': 'Arnaldi', 'country': 'Italy',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 75, 'return_rating': 78, 'forehand_rating': 80, 'backhand_rating': 78,
            'volley_rating': 75, 'power_rating': 75, 'feel_rating': 78, 'speed_rating': 78, 'clutch_rating': 75
        },
        {
            'first_name': 'Jiri', 'last_name': 'Lehecka', 'country': 'Czech Republic',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 82, 'return_rating': 75, 'forehand_rating': 82, 'backhand_rating': 78,
            'volley_rating': 75, 'power_rating': 82, 'feel_rating': 75, 'speed_rating': 80, 'clutch_rating': 75
        },
        {
            'first_name': 'Adrian', 'last_name': 'Mannarino', 'country': 'France',
            'handedness': 'LEFT', 'backhand': 'TWO_HANDED',
            'serve_rating': 72, 'return_rating': 82, 'forehand_rating': 75, 'backhand_rating': 78,
            'volley_rating': 78, 'power_rating': 68, 'feel_rating': 85, 'speed_rating': 75, 'clutch_rating': 80
        },
        {
            'first_name': 'Jan-Lennard', 'last_name': 'Struff', 'country': 'Germany',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 82, 'return_rating': 75, 'forehand_rating': 80, 'backhand_rating': 75,
            'volley_rating': 75, 'power_rating': 82, 'feel_rating': 72, 'speed_rating': 72, 'clutch_rating': 78
        },
        {
            'first_name': 'Mariano', 'last_name': 'Navone', 'country': 'Argentina',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 75, 'return_rating': 78, 'forehand_rating': 78, 'backhand_rating': 80,
            'volley_rating': 70, 'power_rating': 75, 'feel_rating': 80, 'speed_rating': 75, 'clutch_rating': 75
        },
        {
            'first_name': 'Nuno', 'last_name': 'Borges', 'country': 'Portugal',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 78, 'return_rating': 75, 'forehand_rating': 78, 'backhand_rating': 75,
            'volley_rating': 75, 'power_rating': 75, 'feel_rating': 78, 'speed_rating': 75, 'clutch_rating': 75
        },
        {
            'first_name': 'Zhizhen', 'last_name': 'Zhang', 'country': 'China',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 75, 'return_rating': 78, 'forehand_rating': 78, 'backhand_rating': 78,
            'volley_rating': 75, 'power_rating': 72, 'feel_rating': 78, 'speed_rating': 75, 'clutch_rating': 75
        },
        {
            'first_name': 'Lorenzo', 'last_name': 'Sonego', 'country': 'Italy',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 78, 'return_rating': 75, 'forehand_rating': 80, 'backhand_rating': 75,
            'volley_rating': 78, 'power_rating': 78, 'feel_rating': 78, 'speed_rating': 78, 'clutch_rating': 75
        },
        {
            'first_name': 'Pavel', 'last_name': 'Kotov', 'country': 'Russia',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 75, 'return_rating': 78, 'forehand_rating': 78, 'backhand_rating': 78,
            'volley_rating': 72, 'power_rating': 75, 'feel_rating': 75, 'speed_rating': 75, 'clutch_rating': 75
        },
        {
            'first_name': 'Arthur', 'last_name': 'Rinderknech', 'country': 'France',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 85, 'return_rating': 72, 'forehand_rating': 78, 'backhand_rating': 75,
            'volley_rating': 75, 'power_rating': 82, 'feel_rating': 72, 'speed_rating': 72, 'clutch_rating': 72
        },
        {
            'first_name': 'Tallon', 'last_name': 'Griekspoor', 'country': 'Netherlands',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 80, 'return_rating': 72, 'forehand_rating': 78, 'backhand_rating': 75,
            'volley_rating': 78, 'power_rating': 78, 'feel_rating': 75, 'speed_rating': 72, 'clutch_rating': 75
        },
        {
            'first_name': 'Roberto', 'last_name': 'Carballes Baena', 'country': 'Spain',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 72, 'return_rating': 78, 'forehand_rating': 75, 'backhand_rating': 78,
            'volley_rating': 72, 'power_rating': 68, 'feel_rating': 80, 'speed_rating': 75, 'clutch_rating': 75
        },
        {
            'first_name': 'Christopher', 'last_name': "O'Connell", 'country': 'Australia',
            'handedness': 'RIGHT', 'backhand': 'ONE_HANDED',
            'serve_rating': 75, 'return_rating': 75, 'forehand_rating': 75, 'backhand_rating': 75,
            'volley_rating': 75, 'power_rating': 72, 'feel_rating': 75, 'speed_rating': 75, 'clutch_rating': 75
        },
        {
            'first_name': 'Fabian', 'last_name': 'Marozsan', 'country': 'Hungary',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 75, 'return_rating': 75, 'forehand_rating': 78, 'backhand_rating': 75,
            'volley_rating': 72, 'power_rating': 75, 'feel_rating': 75, 'speed_rating': 78, 'clutch_rating': 72
        },
        {
            'first_name': 'Roman', 'last_name': 'Safiullin', 'country': 'Russia',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 78, 'return_rating': 72, 'forehand_rating': 75, 'backhand_rating': 75,
            'volley_rating': 72, 'power_rating': 78, 'feel_rating': 70, 'speed_rating': 72, 'clutch_rating': 72
        },
        {
            'first_name': 'Luciano', 'last_name': 'Darderi', 'country': 'Italy',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 72, 'return_rating': 75, 'forehand_rating': 78, 'backhand_rating': 75,
            'volley_rating': 70, 'power_rating': 75, 'feel_rating': 78, 'speed_rating': 75, 'clutch_rating': 72
        },
        {
            'first_name': 'Jakub', 'last_name': 'Mensik', 'country': 'Czech Republic',
            'handedness': 'RIGHT', 'backhand': 'TWO_HANDED',
            'serve_rating': 82, 'return_rating': 72, 'forehand_rating': 78, 'backhand_rating': 75,
            'volley_rating': 70, 'power_rating': 80, 'feel_rating': 72, 'speed_rating': 78, 'clutch_rating': 70
        }
    ]

    print("🎾 Creating top 50 ATP players...")
    print("=" * 50)

    created_players = []

    for i, player_data in enumerate(players_data, 1):
        try:
            # Save to database with all rating parameters
            created_player = player_service.create_player(
                first_name=player_data['first_name'],
                last_name=player_data['last_name'],
                country=player_data['country'],
                handedness=player_data['handedness'],
                backhand=player_data['backhand'],
                serve_rating=player_data['serve_rating'],
                return_rating=player_data['return_rating'],
                forehand_rating=player_data['forehand_rating'],
                backhand_rating=player_data['backhand_rating'],
                volley_rating=player_data['volley_rating'],
                power_rating=player_data['power_rating'],
                feel_rating=player_data['feel_rating'],
                speed_rating=player_data['speed_rating'],
                clutch_rating=player_data['clutch_rating']
            )
            created_players.append(created_player)

            # Format output with ranking and key stats
            handedness_emoji = "🤚" if player_data['handedness'] == 'LEFT' else "✋"
            backhand_emoji = "🎾" if player_data['backhand'] == 'ONE_HANDED' else "🏓"

            print(f"#{i:2d} {player_data['first_name']} {player_data['last_name']}")
            print(f"     🌍 {player_data['country']}")
            print(f"     {handedness_emoji} {player_data['handedness'].title()}-handed")
            print(f"     {backhand_emoji} {player_data['backhand'].replace('_', ' ').title()} backhand")
            print(f"     ⚡ Top Skills: S:{player_data['serve_rating']} R:{player_data['return_rating']} F:{player_data['forehand_rating']} B:{player_data['backhand_rating']}")
            print()

        except Exception as e:
            print(f"❌ Error creating #{i} {player_data['first_name']} {player_data['last_name']}: {e}")
            print()

    print("=" * 50)
    print(f"🏆 Successfully created {len(created_players)} ATP players!")
    print(f"📊 Players ranked from #1 to #{len(created_players)} with realistic skill ratings")
    print()
    print("💡 Rating categories (0-100):")
    print("  • Serve: First serve power and accuracy")
    print("  • Return: Return of serve effectiveness")
    print("  • Forehand: Forehand power and consistency")
    print("  • Backhand: Backhand technique and reliability")
    print("  • Volley: Net play and finishing ability")
    print("  • Power: Overall shot power")
    print("  • Feel: Touch and finesse shots")
    print("  • Speed: Court movement and agility")
    print("  • Clutch: Performance under pressure")
    print()

    return created_players

if __name__ == "__main__":
    print("🎾 Tennis Player Creation Script")
    print("=" * 40)
    print("🔄 Automatically creating players via direct database connection...")
    print()

    try:
        create_sample_players()
    except Exception as e:
        print(f"❌ Error: {e}")
        print("💡 Make sure the database is running and accessible")
        sys.exit(1)

    print("✅ Script completed successfully!")
    print("💡 You can now view the players in the web interface at /players")
