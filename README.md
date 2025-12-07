# Byte Runner

A small maze-chase game built with Pygame, inspired by classic arcade games.

## Installation

1. Install Pygame:
   ```bash
   pip install pygame
   ```

## Running the Game

Run the game with:
```bash
python main.py
```

## Controls

- **Arrow Keys** or **WASD** - Move player
- **ESC** - Quit game

## Game Rules

- Collect all pellets (small dots) to complete the level
- Avoid enemies (ghosts) - contact with a normal enemy costs a life
- Power-pellets (larger dots) make enemies vulnerable - eat them for extra points!
- You start with 3 lives
- Game over when lives reach zero

## Project Structure

- `main.py` - Entry point and game initialization
- `config.py` - Game constants (screen size, speeds, colors, etc.)
- `level.py` - Level/maze representation and rendering
- `entities.py` - Player and Enemy classes with movement and AI
- `game.py` - Main Game class that orchestrates everything

## Features

- Smooth player movement with wall collision detection
- Three enemy AI with chase and frightened modes
- Pellet collection and scoring system
- Power-pellet mechanics (frightened mode)
- Lives system
- Level complete and game over states

Enjoy the game!
