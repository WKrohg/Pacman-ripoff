"""
Game orchestrator class for Byte Runner.
"""

import pygame
import math
import config
from level import Level, pixel_to_tile, tile_to_pixel
from entities import Player, Enemy


class Game:
    """Main game class that manages state and orchestration."""
    
    def __init__(self):
        """Initialize game, Pygame, and all game objects."""
        pygame.init()
        
        self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        pygame.display.set_caption("Byte Runner")
        self.clock = pygame.time.Clock()
        
        # Initialize level
        self.level = Level()
        
        # Initialize player
        start_col, start_row = self.level.player_start
        self.player = Player(start_col, start_row)
        self.player.lives = config.INITIAL_LIVES
        self.player.score = 0
        
        # Initialize enemies
        self.enemies = []
        for i, (col, row) in enumerate(self.level.enemy_starts[:3]):  # Limit to 3 enemies
            enemy = Enemy(col, row, color_offset=i)
            self.enemies.append(enemy)
        
        # Ensure we have at least 3 enemies
        while len(self.enemies) < 3:
            default_col, default_row = self.level.player_start
            enemy = Enemy(default_col + len(self.enemies) - 1, default_row - 2, 
                         color_offset=len(self.enemies))
            self.enemies.append(enemy)
        
        # Game state
        self.state = "RUNNING"  # "RUNNING", "LEVEL_COMPLETE", "GAME_OVER"
        
        # Font for UI
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
    
    def handle_input(self):
        """Handle user input events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                
                # Player movement input
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.player.desired_dir = config.DIR_UP
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.player.desired_dir = config.DIR_DOWN
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    self.player.desired_dir = config.DIR_LEFT
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    self.player.desired_dir = config.DIR_RIGHT
        
        return True
    
    def update(self, dt):
        """Update game state."""
        if self.state != "RUNNING":
            return
        
        # Update player
        self.player.update(dt, self.level)
        
        # Update enemies
        for enemy in self.enemies:
            enemy.update(dt, self.level, self.player)
        
        # Check for pellet collection
        player_col, player_row = pixel_to_tile(self.player.x, self.player.y)
        pellet_type = self.level.eat_pellet_at(player_col, player_row)
        
        if pellet_type == 'pellet':
            self.player.score += config.SCORE_PELLET
        elif pellet_type == 'power':
            self.player.score += config.SCORE_POWER_PELLET
            # Set all enemies to frightened mode
            for enemy in self.enemies:
                enemy.set_frightened()
        
        # Update frightened timers (already handled in enemy.update, but ensure they revert)
        for enemy in self.enemies:
            if enemy.mode == "frightened" and enemy.frightened_timer <= 0:
                enemy.mode = "chase"
        
        # Check collisions between player and enemies
        for enemy in self.enemies:
            # Simple distance-based collision
            dx = self.player.x - enemy.x
            dy = self.player.y - enemy.y
            distance = math.sqrt(dx*dx + dy*dy)
            
            # Collision threshold (both radii)
            collision_distance = (self.player.radius + enemy.radius) * 0.8
            
            if distance < collision_distance:
                if enemy.mode == "frightened":
                    # Player eats enemy
                    self.player.score += config.SCORE_ENEMY
                    enemy.reset_to_spawn()
                else:
                    # Player hit by enemy
                    self.player.lives -= 1
                    
                    if self.player.lives > 0:
                        # Reset positions
                        start_col, start_row = self.level.player_start
                        x, y = tile_to_pixel(start_col, start_row)
                        self.player.x = float(x)
                        self.player.y = float(y)
                        self.player.vx = 0
                        self.player.vy = 0
                        
                        for enemy in self.enemies:
                            enemy.reset_to_spawn()
                    else:
                        # Game over
                        self.state = "GAME_OVER"
        
        # Check for level complete
        if self.level.pellet_count == 0:
            self.state = "LEVEL_COMPLETE"
    
    def draw(self):
        """Draw everything to the screen."""
        # Fill background
        self.screen.fill(config.COLOR_BACKGROUND)
        
        # Draw level
        self.level.draw(self.screen)
        
        # Draw player
        self.player.draw(self.screen)
        
        # Draw enemies
        for enemy in self.enemies:
            enemy.draw(self.screen)
        
        # Draw UI (score and lives)
        score_text = self.small_font.render(f"Score: {self.player.score}", True, config.COLOR_TEXT)
        lives_text = self.small_font.render(f"Lives: {self.player.lives}", True, config.COLOR_TEXT)
        
        self.screen.blit(score_text, (10, 10))
        self.screen.blit(lives_text, (10, 35))
        
        # Draw game state messages
        if self.state == "GAME_OVER":
            game_over_text = self.font.render("GAME OVER", True, config.COLOR_TEXT)
            text_rect = game_over_text.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2))
            self.screen.blit(game_over_text, text_rect)
            
            restart_text = self.small_font.render("Press ESC to quit", True, config.COLOR_TEXT)
            restart_rect = restart_text.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2 + 40))
            self.screen.blit(restart_text, restart_rect)
        
        elif self.state == "LEVEL_COMPLETE":
            complete_text = self.font.render("LEVEL COMPLETE!", True, config.COLOR_TEXT)
            text_rect = complete_text.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2))
            self.screen.blit(complete_text, text_rect)
    
    def run(self):
        """Main game loop."""
        running = True
        
        while running:
            # Handle input
            running = self.handle_input()
            
            # Calculate delta time (frame-based, assuming 60 FPS)
            dt = 1.0 / 60.0  # Fixed timestep
            
            # Update game
            self.update(dt)
            
            # Draw everything
            self.draw()
            
            # Update display
            pygame.display.flip()
            
            # Cap at 60 FPS
            self.clock.tick(60)
        
        pygame.quit()

