"""
Main entry point for Byte Runner game.
"""

import pygame
from game import Game


def main():
    """Initialize and run the game."""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()

