class Player:
    """Represents a tennis player with first name, last name, country, handedness, backhand style, and skill ratings."""

    def __init__(self, player_id=None, first_name=None, last_name=None, country=None, handedness=None, backhand=None,
                 serve_rating=50, return_rating=50, forehand_rating=50, backhand_rating=50, volley_rating=50,
                 power_rating=50, feel_rating=50, speed_rating=50, clutch_rating=50):
        """Initialize a player with first name, last name, country, handedness, backhand style, and skill ratings.

        Args:
            player_id (int): The database ID (optional)
            first_name (str): The first name of the player
            last_name (str): The last name of the player
            country (str): The country of the player
            handedness (str): The handedness of the player ('RIGHT' or 'LEFT')
            backhand (str): The backhand style of the player ('ONE_HANDED' or 'TWO_HANDED')
            serve_rating (int): Serve skill rating (0-100, default 50)
            return_rating (int): Return skill rating (0-100, default 50)
            forehand_rating (int): Forehand skill rating (0-100, default 50)
            backhand_rating (int): Backhand skill rating (0-100, default 50)
            volley_rating (int): Volley skill rating (0-100, default 50)
            power_rating (int): Power skill rating (0-100, default 50)
            feel_rating (int): Feel skill rating (0-100, default 50)
            speed_rating (int): Speed skill rating (0-100, default 50)
            clutch_rating (int): Clutch skill rating (0-100, default 50)
        """
        self.id = player_id
        self.first_name = first_name or ""
        self.last_name = last_name or ""
        self.country = country
        self.handedness = handedness
        self.backhand = backhand

        # Skill ratings
        self.serve_rating = serve_rating
        self.return_rating = return_rating
        self.forehand_rating = forehand_rating
        self.backhand_rating = backhand_rating
        self.volley_rating = volley_rating
        self.power_rating = power_rating
        self.feel_rating = feel_rating
        self.speed_rating = speed_rating
        self.clutch_rating = clutch_rating

    @property
    def name(self):
        """Return full name (first + last)."""
        return f"{self.first_name} {self.last_name}".strip()

    @property  
    def display_name(self):
        """Return last name only for compact display."""
        return self.last_name or self.first_name

    def __str__(self):
        """Return string representation of the player."""
        return f"Player: {self.name}"

    def __repr__(self):
        """Return detailed string representation of the player."""
        return f"Player(id={self.id}, first_name='{self.first_name}', last_name='{self.last_name}', country='{self.country}', handedness='{self.handedness}', backhand='{self.backhand}')"

    def to_dict(self):
        """Convert player to dictionary format - includes both formats for frontend compatibility."""
        return {
            'id': self.id,
            'name': self.name,  # Frontend expects this format
            'first_name': self.first_name,  # Backend format
            'last_name': self.last_name,    # Backend format
            'display_name': self.display_name,  # For compact display
            'country': self.country,
            'handedness': self.handedness,
            'backhand': self.backhand,
            'serve_rating': self.serve_rating,
            'return_rating': self.return_rating,
            'forehand_rating': self.forehand_rating,
            'backhand_rating': self.backhand_rating,
            'volley_rating': self.volley_rating,
            'power_rating': self.power_rating,
            'feel_rating': self.feel_rating,
            'speed_rating': self.speed_rating,
            'clutch_rating': self.clutch_rating
        }

    def get_display_name(self):
        """Get display name for UI purposes."""
        return self.display_name or self.name
