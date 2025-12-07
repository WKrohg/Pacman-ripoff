"""
Player and Enemy entities for Byte Runner.
"""

import pygame
import math
import config
from level import pixel_to_tile, tile_to_pixel


class Player:
    """Player entity that moves around the maze."""
    
    def __init__(self, start_col, start_row):
        """Initialize player at spawn position."""
        x, y = tile_to_pixel(start_col, start_row)
        self.x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.desired_dir = config.DIR_NONE
        self.lives = config.INITIAL_LIVES
        self.score = 0
        self.radius = config.TILE_SIZE // 2 - 2
    
    def update(self, dt, level):
        """
        Update player position and movement.
        dt: delta time in seconds (or frames, if using frame-based movement).
        """
        # Handle desired direction change
        if self.desired_dir != config.DIR_NONE:
            dx, dy = self.desired_dir
            # Check if we can move in desired direction
            next_col, next_row = pixel_to_tile(
                self.x + dx * config.PLAYER_SPEED * 2,
                self.y + dy * config.PLAYER_SPEED * 2
            )
            
            # Only change direction if next tile is not a wall
            if not level.is_wall(next_col, next_row):
                self.vx = dx * config.PLAYER_SPEED
                self.vy = dy * config.PLAYER_SPEED
        
        # Move based on current velocity
        new_x = self.x + self.vx * dt
        new_y = self.y + self.vy * dt
        
        # Check for wall collisions
        # Get current tile
        current_col, current_row = pixel_to_tile(self.x, self.y)
        
        # Check next position
        next_col, next_row = pixel_to_tile(new_x, new_y)
        
        # If moving into a wall, clamp position and stop movement
        if level.is_wall(next_col, next_row):
            # Snap to tile center and stop
            tile_x, tile_y = tile_to_pixel(current_col, current_row)
            self.x = float(tile_x)
            self.y = float(tile_y)
            self.vx = 0
            self.vy = 0
        else:
            # Update position
            self.x = new_x
            self.y = new_y
        
        # Wrap around screen edges (optional, for continuous movement)
        # For now, we'll keep player within bounds
        
        # Keep player centered on tiles for smoother movement
        # This helps with pellet collection
        self._snap_to_tile_center(level)
    
    def _snap_to_tile_center(self, level):
        """Snap player to tile center when moving to improve pellet collection."""
        col, row = pixel_to_tile(self.x, self.y)
        tile_x, tile_y = tile_to_pixel(col, row)
        
        # If very close to center, snap to it
        dist = math.sqrt((self.x - tile_x)**2 + (self.y - tile_y)**2)
        if dist < 1.0 and (self.vx == 0 and self.vy == 0):
            self.x = float(tile_x)
            self.y = float(tile_y)
    
    def draw(self, surface):
        """Draw player as a circle."""
        pygame.draw.circle(surface, config.COLOR_PLAYER,
                         (int(self.x), int(self.y)), self.radius)


class Enemy:
    """Enemy (ghost) entity that chases the player."""
    
    def __init__(self, start_col, start_row, color_offset=0):
        """Initialize enemy at spawn position."""
        x, y = tile_to_pixel(start_col, start_row)
        self.x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.mode = "chase"  # "chase" or "frightened"
        self.spawn_col = start_col
        self.spawn_row = start_row
        self.frightened_timer = 0.0
        self.color_offset = color_offset  # For visual variety
        self.radius = config.TILE_SIZE // 2 - 2
        self.last_dir = config.DIR_NONE
    
    def set_frightened(self):
        """Switch to frightened mode and reset timer."""
        self.mode = "frightened"
        self.frightened_timer = config.FRIGHTENED_TIME
        # Reverse direction when frightened
        self.vx = -self.vx
        self.vy = -self.vy
    
    def reset_to_spawn(self):
        """Return to starting position and default mode."""
        x, y = tile_to_pixel(self.spawn_col, self.spawn_row)
        self.x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.mode = "chase"
        self.frightened_timer = 0.0
        self.last_dir = config.DIR_NONE
    
    def update(self, dt, level, player):
        """
        Update enemy position and AI.
        dt: delta time in seconds.
        """
        # Update frightened timer
        if self.mode == "frightened":
            self.frightened_timer -= dt
            if self.frightened_timer <= 0:
                self.mode = "chase"
        
        # Check if at an intersection (center of tile)
        col, row = pixel_to_tile(self.x, self.y)
        tile_x, tile_y = tile_to_pixel(col, row)
        
        # If close to tile center, check for direction change
        dist_to_center = math.sqrt((self.x - tile_x)**2 + (self.y - tile_y)**2)
        at_intersection = dist_to_center < 2.0
        
        if at_intersection:
            # Snap to center
            self.x = float(tile_x)
            self.y = float(tile_y)
            
            # Choose new direction
            self._choose_direction(level, player)
        
        # Move based on current velocity
        new_x = self.x + self.vx * dt
        new_y = self.y + self.vy * dt
        
        # Check for wall collisions
        next_col, next_row = pixel_to_tile(new_x, new_y)
        
        if level.is_wall(next_col, next_row):
            # Stop at wall
            self.x = float(tile_x)
            self.y = float(tile_y)
            self.vx = 0
            self.vy = 0
            self._choose_direction(level, player)
        else:
            self.x = new_x
            self.y = new_y
    
    def _choose_direction(self, level, player):
        """Choose next direction based on mode and position."""
        col, row = pixel_to_tile(self.x, self.y)
        
        # Get valid directions (not walls, avoid reversing unless necessary)
        valid_dirs = []
        directions = [
            (config.DIR_UP, "up"),
            (config.DIR_DOWN, "down"),
            (config.DIR_LEFT, "left"),
            (config.DIR_RIGHT, "right"),
        ]
        
        # Calculate current direction (normalized)
        current_dx = 0
        current_dy = 0
        if abs(self.vx) > 0.1:
            current_dx = 1 if self.vx > 0 else -1
        if abs(self.vy) > 0.1:
            current_dy = 1 if self.vy > 0 else -1
        
        # First pass: collect all non-reverse valid directions
        reverse_dirs = []
        for (dx, dy), _ in directions:
            next_col = col + dx
            next_row = row + dy
            
            if not level.is_wall(next_col, next_row):
                # Check if this is a reverse direction
                is_reverse = (dx == -current_dx and current_dy == 0) or \
                            (dy == -current_dy and current_dx == 0)
                
                if is_reverse:
                    reverse_dirs.append((dx, dy))
                else:
                    valid_dirs.append((dx, dy))
        
        # If no valid non-reverse directions, allow reverse
        if len(valid_dirs) == 0:
            valid_dirs = reverse_dirs
        
        if len(valid_dirs) == 0:
            # No valid directions, stop
            self.vx = 0
            self.vy = 0
            return
        
        # Choose direction based on mode
        if self.mode == "frightened":
            # Random direction
            import random
            dx, dy = random.choice(valid_dirs)
        else:
            # Chase mode: choose direction that minimizes Manhattan distance to player
            player_col, player_row = pixel_to_tile(player.x, player.y)
            
            best_dir = None
            min_distance = float('inf')
            
            for dx, dy in valid_dirs:
                next_col = col + dx
                next_row = row + dy
                # Manhattan distance
                distance = abs(next_col - player_col) + abs(next_row - player_row)
                if distance < min_distance:
                    min_distance = distance
                    best_dir = (dx, dy)
            
            if best_dir:
                dx, dy = best_dir
            else:
                dx, dy = valid_dirs[0]
        
        # Set velocity
        speed = config.ENEMY_SPEED
        if self.mode == "frightened":
            speed = config.ENEMY_SPEED * 0.5  # Slower when frightened
        
        self.vx = dx * speed
        self.vy = dy * speed
        self.last_dir = (dx, dy)
    
    def draw(self, surface):
        """Draw enemy as a colored circle/square indicating mode."""
        if self.mode == "frightened":
            color = config.COLOR_ENEMY_FRIGHTENED
        else:
            # Use different colors for different enemies
            colors = [
                config.COLOR_ENEMY_CHASE,
                (255, 150, 0),  # Orange
                (255, 0, 255),  # Magenta
            ]
            color = colors[self.color_offset % len(colors)]
        
        pygame.draw.circle(surface, color,
                         (int(self.x), int(self.y)), self.radius)

