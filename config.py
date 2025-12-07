"""
Configuration constants for Byte Runner game.
"""

# Screen and grid dimensions
TILE_SIZE = 24
NUM_COLS = 28
NUM_ROWS = 31
SCREEN_WIDTH = TILE_SIZE * NUM_COLS
SCREEN_HEIGHT = TILE_SIZE * NUM_ROWS

# Colors (RGB tuples)
COLOR_BACKGROUND = (0, 0, 0)  # Black
COLOR_WALL = (33, 33, 222)  # Blue
COLOR_PELLET = (255, 255, 150)  # Light yellow
COLOR_POWER_PELLET = (255, 200, 200)  # Light red/pink
COLOR_PLAYER = (255, 255, 0)  # Yellow
COLOR_ENEMY_CHASE = (255, 0, 0)  # Red
COLOR_ENEMY_FRIGHTENED = (0, 0, 255)  # Blue (dark blue)
COLOR_TEXT = (255, 255, 255)  # White

# Movement speeds (pixels per frame)
PLAYER_SPEED = 4
ENEMY_SPEED = 3

# Game settings
INITIAL_LIVES = 3
FRIGHTENED_TIME = 6.0  # seconds

# Scoring
SCORE_PELLET = 10
SCORE_POWER_PELLET = 50
SCORE_ENEMY = 200

# Directions (for easier direction handling)
DIR_UP = (0, -1)
DIR_DOWN = (0, 1)
DIR_LEFT = (-1, 0)
DIR_RIGHT = (1, 0)
DIR_NONE = (0, 0)

# Direction mapping for input
DIRECTION_MAP = {
    'UP': DIR_UP,
    'DOWN': DIR_DOWN,
    'LEFT': DIR_LEFT,
    'RIGHT': DIR_RIGHT,
    'NONE': DIR_NONE,
}

