"""
Level representation and loading for Byte Runner.
"""

import config


def tile_to_pixel(col, row):
    """Convert tile coordinates to pixel coordinates (center of tile)."""
    x = col * config.TILE_SIZE + config.TILE_SIZE // 2
    y = row * config.TILE_SIZE + config.TILE_SIZE // 2
    return (x, y)


def pixel_to_tile(x, y):
    """Convert pixel coordinates to tile coordinates."""
    col = int(x // config.TILE_SIZE)
    row = int(y // config.TILE_SIZE)
    return (col, row)


class Level:
    """Represents a game level with tiles, pellets, and spawn points."""
    
    def __init__(self):
        """Initialize level with a simple but valid maze layout."""
        # Create a simple maze layout (28 cols x 31 rows)
        layout = [
            "############################",
            "#............##............#",
            "#.####.#####.##.#####.####.#",
            "#o####.#####.##.#####.####o#",
            "#..........................#",
            "#.####.##.########.##.####.#",
            "#......##....##....##......#",
            "######.#####.##.#####.######",
            "######.#####.##.#####.######",
            "######.##..........##.######",
            "######.##.########.##.######",
            "######.##.########.##.######",
            "      .##.########.##.     ",
            "######.##.########.##.######",
            "######.##..........##.######",
            "######.##.########.##.######",
            "######.##.########.##.######",
            "######.##..........##.######",
            "############################",
            "#............##............#",
            "#.####.#####.##.#####.####.#",
            "#o..##................##..o#",
            "###.##.##.########.##.##.###",
            "#......##....##....##......#",
            "#.##########.##.##########.#",
            "#..........................#",
            "############################",
            "                            ",
            "                            ",
            "                            ",
            "                            ",
        ]
        
        # Ensure layout matches NUM_ROWS
        while len(layout) < config.NUM_ROWS:
            layout.append(" " * config.NUM_COLS)
        
        # Trim or pad rows to match NUM_ROWS
        layout = layout[:config.NUM_ROWS]
        
        # Ensure each row matches NUM_COLS
        self.tiles = []
        for row in layout:
            padded_row = row.ljust(config.NUM_COLS)[:config.NUM_COLS]
            self.tiles.append(list(padded_row))
        
        # Find spawn points
        self.player_start = None
        self.enemy_starts = []
        
        for row in range(len(self.tiles)):
            for col in range(len(self.tiles[row])):
                if self.tiles[row][col] == 'P':
                    self.player_start = (col, row)
                    self.tiles[row][col] = ' '  # Replace with empty
                elif self.tiles[row][col] == 'G':
                    self.enemy_starts.append((col, row))
                    self.tiles[row][col] = ' '  # Replace with empty
        
        # Default spawn points if not found
        if self.player_start is None:
            # Place player in open area near bottom center
            self.player_start = (14, 23)
            # Ensure spawn tile is empty
            if 0 <= self.player_start[1] < len(self.tiles) and \
               0 <= self.player_start[0] < len(self.tiles[self.player_start[1]]):
                if self.tiles[self.player_start[1]][self.player_start[0]] != ' ':
                    self.tiles[self.player_start[1]][self.player_start[0]] = ' '
        
        if len(self.enemy_starts) == 0:
            # Place enemies in center area (row 10 has open space at cols 9-18)
            self.enemy_starts = [(12, 10), (14, 10), (16, 10)]
            # Ensure spawn tiles are empty
            for col, row in self.enemy_starts:
                if 0 <= row < len(self.tiles) and 0 <= col < len(self.tiles[row]):
                    # Clear the spawn tile if it has a pellet
                    if self.tiles[row][col] != ' ' and self.tiles[row][col] != '#':
                        # Don't remove pellets, just use the tile as-is
                        pass
        
        # Count pellets
        self.pellet_count = 0
        for row in self.tiles:
            for tile in row:
                if tile == '.' or tile == 'o':
                    self.pellet_count += 1
    
    def is_wall(self, col, row):
        """Check if a tile is a wall."""
        if row < 0 or row >= len(self.tiles) or col < 0 or col >= config.NUM_COLS:
            return True
        return self.tiles[row][col] == '#'
    
    def eat_pellet_at(self, col, row):
        """
        Remove pellet/power-pellet at given tile coordinates.
        Returns 'pellet', 'power', or 'none'.
        """
        if row < 0 or row >= len(self.tiles) or col < 0 or col >= config.NUM_COLS:
            return 'none'
        
        tile = self.tiles[row][col]
        if tile == '.':
            self.tiles[row][col] = ' '
            self.pellet_count -= 1
            return 'pellet'
        elif tile == 'o':
            self.tiles[row][col] = ' '
            self.pellet_count -= 1
            return 'power'
        
        return 'none'
    
    def draw(self, surface):
        """Draw walls, pellets, and power-pellets on the surface."""
        import pygame
        
        # Draw walls
        for row in range(len(self.tiles)):
            for col in range(len(self.tiles[row])):
                tile = self.tiles[row][col]
                x = col * config.TILE_SIZE
                y = row * config.TILE_SIZE
                
                if tile == '#':
                    # Draw wall
                    rect = pygame.Rect(x, y, config.TILE_SIZE, config.TILE_SIZE)
                    pygame.draw.rect(surface, config.COLOR_WALL, rect)
                elif tile == '.':
                    # Draw pellet (small circle)
                    center_x = x + config.TILE_SIZE // 2
                    center_y = y + config.TILE_SIZE // 2
                    pygame.draw.circle(surface, config.COLOR_PELLET, 
                                     (center_x, center_y), 2)
                elif tile == 'o':
                    # Draw power-pellet (larger circle)
                    center_x = x + config.TILE_SIZE // 2
                    center_y = y + config.TILE_SIZE // 2
                    pygame.draw.circle(surface, config.COLOR_POWER_PELLET,
                                     (center_x, center_y), 6)

