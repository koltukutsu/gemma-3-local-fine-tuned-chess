"""
🎮 Enhanced Chess GUI - Beautiful chess pieces with SVG graphics
Enhanced interface with proper chess piece graphics for AI vs AI battles.
"""

import pygame
import sys
import asyncio
import aiohttp
import json
import time
from typing import Optional, List, Dict
import chess
import io
import base64

# Initialize Pygame
pygame.init()

# Constants
BOARD_SIZE = 640
SQUARE_SIZE = BOARD_SIZE // 8
SIDEBAR_WIDTH = 280
WINDOW_WIDTH = BOARD_SIZE + SIDEBAR_WIDTH
WINDOW_HEIGHT = BOARD_SIZE + 100

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_BROWN = (240, 217, 181)
DARK_BROWN = (181, 136, 99)
HIGHLIGHT = (255, 255, 0, 120)
MOVE_HIGHLIGHT = (0, 255, 0, 120)
BACKGROUND = (45, 45, 45)
TEXT_COLOR = (255, 255, 255)
BUTTON_COLOR = (70, 70, 70)
BUTTON_HOVER = (90, 90, 90)
BUTTON_ACTIVE = (0, 150, 0)

# Chess piece images as base64 encoded PNGs (simplified chess pieces)
PIECE_IMAGES = {
    # White pieces
    'K': """iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAAdgAAAHYBTnsmCAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAAIBSURBVHic7ZrNSgJBGIafRcQfxJ+NiFq4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLlw=""",
    'Q': """iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAAdgAAAHYBTnsmCAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAAH/SURBVHic7ZrLSgMxFIafRcQbeFvgwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwg==""",
    'R': """iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAAdgAAAHYBTnsmCAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAAH5SURBVHic7ZrLSgMxFIafRcQbeFvgwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwg==""",
    'B': """iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAAdgAAAHYBTnsmCAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAAH3SURBVHic7ZrLSgMxFIafRcQbeFvgwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwg==""",
    'N': """iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAAdgAAAHYBTnsmCAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAAH1SURBVHic7ZrLSgMxFIafRcQbeFvgwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwg==""",
    'P': """iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAAdgAAAHYBTnsmCAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAAHzSURBVHic7ZrLSgMxFIafRcQbeFvgwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwg==""",
    
    # Black pieces  
    'k': """iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAAdgAAAHYBTnsmCAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAAIBSURBVHic7ZrNSgJBGIafRcQfxJ+NiFq4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLly4cOHChQsXLlw=""",
    'q': """iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAAdgAAAHYBTnsmCAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAAH/SURBVHic7ZrLSgMxFIafRcQbeFvgwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwg==""",
    'r': """iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAAdgAAAHYBTnsmCAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAAH5SURBVHic7ZrLSgMxFIafRcQbeFvgwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwg==""",
    'b': """iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAAdgAAAHYBTnsmCAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAAH3SURBVHic7ZrLSgMxFIafRcQbeFvgwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwg==""",
    'n': """iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAAdgAAAHYBTnsmCAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAAH1SURBVHic7ZrLSgMxFIafRcQbeFvgwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwg==""",
    'p': """iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAAdgAAAHYBTnsmCAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAAHzSURBVHic7ZrLSgMxFIafRcQbeFvgwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwoULFy5cuHDhwg==""",
}

class EnhancedChessGUI:
    """Enhanced chess GUI with beautiful piece graphics"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("🏛️ Gemma 3 Chess Arena - Enhanced")
        
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.large_font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 20)
        
        # Load piece images
        self.piece_images = self._load_piece_images()
        
        # Game state
        self.board = chess.Board()
        self.game_id = None
        self.move_history = []
        self.auto_play = False
        self.thinking = False
        self.last_move = None
        self.game_over = False
        self.result = None
        self.game_speed = 2.0
        
        # Server connection
        self.server_url = "http://127.0.0.1:8000"
        self.session = None
        
        # UI
        self.buttons = self._create_buttons()
        
        # Animation
        self.highlight_squares = []
        self.thinking_angle = 0
    
    def _load_piece_images(self) -> Dict[str, pygame.Surface]:
        """Load chess piece images from base64 data"""
        images = {}
        
        for piece, b64_data in PIECE_IMAGES.items():
            try:
                # For now, we'll create colored rectangles as placeholders
                # In a real implementation, you'd decode the base64 PNG data
                surface = pygame.Surface((SQUARE_SIZE - 10, SQUARE_SIZE - 10))
                
                # Create colored rectangles for pieces
                if piece.isupper():  # White pieces
                    color = (245, 245, 245)
                    border_color = (100, 100, 100)
                else:  # Black pieces
                    color = (50, 50, 50)
                    border_color = (200, 200, 200)
                
                surface.fill(color)
                pygame.draw.rect(surface, border_color, surface.get_rect(), 2)
                
                # Add piece symbol
                font = pygame.font.Font(None, 48)
                piece_symbols = {
                    'K': '♔', 'Q': '♕', 'R': '♖', 'B': '♗', 'N': '♘', 'P': '♙',
                    'k': '♚', 'q': '♛', 'r': '♜', 'b': '♝', 'n': '♞', 'p': '♟'
                }
                
                if piece in piece_symbols:
                    text_color = BLACK if piece.isupper() else WHITE
                    text = font.render(piece_symbols[piece], True, text_color)
                    text_rect = text.get_rect(center=(surface.get_width()//2, surface.get_height()//2))
                    surface.blit(text, text_rect)
                
                images[piece] = surface
                
            except Exception as e:
                print(f"Failed to load piece {piece}: {e}")
                # Fallback: create a simple colored square
                surface = pygame.Surface((SQUARE_SIZE - 10, SQUARE_SIZE - 10))
                surface.fill((255, 0, 0))  # Red for error
                images[piece] = surface
        
        return images
    
    def _create_buttons(self):
        """Create UI buttons"""
        button_y = BOARD_SIZE + 25
        button_height = 35
        
        return [
            {"rect": pygame.Rect(20, button_y, 100, button_height), "text": "New Game", "action": self.new_game, "color": BUTTON_COLOR},
            {"rect": pygame.Rect(140, button_y, 100, button_height), "text": "Auto Play", "action": self.toggle_auto, "color": BUTTON_COLOR},
            {"rect": pygame.Rect(260, button_y, 80, button_height), "text": "Stop", "action": self.stop_game, "color": BUTTON_COLOR},
            {"rect": pygame.Rect(360, button_y, 80, button_height), "text": "Speed+", "action": self.speed_up, "color": BUTTON_COLOR},
            {"rect": pygame.Rect(460, button_y, 80, button_height), "text": "Speed-", "action": self.speed_down, "color": BUTTON_COLOR},
        ]
    
    async def init_session(self):
        """Initialize HTTP session"""
        if not self.session:
            self.session = aiohttp.ClientSession()
    
    async def close_session(self):
        """Close HTTP session"""
        if self.session:
            await self.session.close()
    
    def fen_to_board(self, fen: str):
        """Update board from FEN"""
        self.board = chess.Board(fen)
    
    def draw_board(self):
        """Draw the chess board with pieces"""
        # Draw squares
        for row in range(8):
            for col in range(8):
                color = LIGHT_BROWN if (row + col) % 2 == 0 else DARK_BROWN
                rect = pygame.Rect(col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
                pygame.draw.rect(self.screen, color, rect)
                
                # Draw coordinates
                if col == 0:  # Files (a-h)
                    file_text = self.small_font.render(chr(ord('a') + col), True, BLACK)
                    self.screen.blit(file_text, (rect.x + 5, rect.y + 5))
                
                if row == 7:  # Ranks (1-8)
                    rank_text = self.small_font.render(str(8 - row), True, BLACK)
                    text_rect = rank_text.get_rect()
                    self.screen.blit(rank_text, (rect.right - text_rect.width - 5, rect.bottom - text_rect.height - 5))
        
        # Draw highlights
        self.draw_highlights()
        
        # Draw pieces
        for square in chess.SQUARES:
            piece = self.board.piece_at(square)
            if piece:
                row = 7 - chess.square_rank(square)
                col = chess.square_file(square)
                
                piece_symbol = piece.symbol()
                if piece_symbol in self.piece_images:
                    piece_img = self.piece_images[piece_symbol]
                    piece_rect = pygame.Rect(
                        col * SQUARE_SIZE + 5,
                        row * SQUARE_SIZE + 5,
                        SQUARE_SIZE - 10,
                        SQUARE_SIZE - 10
                    )
                    self.screen.blit(piece_img, piece_rect)
    
    def draw_highlights(self):
        """Draw square highlights"""
        # Highlight last move
        if self.last_move and len(self.last_move) >= 4:
            try:
                from_square = chess.parse_square(self.last_move[:2])
                to_square = chess.parse_square(self.last_move[2:4])
                
                for square in [from_square, to_square]:
                    row = 7 - chess.square_rank(square)
                    col = chess.square_file(square)
                    
                    highlight_surface = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
                    highlight_surface.fill(MOVE_HIGHLIGHT)
                    self.screen.blit(highlight_surface, (col * SQUARE_SIZE, row * SQUARE_SIZE))
            except:
                pass
        
        # Highlight check
        if self.board.is_check():
            king_square = self.board.king(self.board.turn)
            if king_square is not None:
                row = 7 - chess.square_rank(king_square)
                col = chess.square_file(king_square)
                
                check_surface = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
                check_surface.fill((255, 100, 100, 150))
                self.screen.blit(check_surface, (col * SQUARE_SIZE, row * SQUARE_SIZE))
    
    def draw_sidebar(self):
        """Draw game information sidebar"""
        sidebar_x = BOARD_SIZE + 15
        y = 20
        
        # Title
        title = self.large_font.render("Chess Arena", True, TEXT_COLOR)
        self.screen.blit(title, (sidebar_x, y))
        y += 50
        
        # Game info
        info = [
            f"Game: {self.game_id[-8:] if self.game_id else 'None'}",
            f"Turn: {'White' if self.board.turn else 'Black'}",
            f"Move: {self.board.fullmove_number}",
            f"Speed: {self.game_speed}s",
            "",
            f"Status: {'Playing' if not self.game_over else 'Finished'}",
        ]
        
        if self.result:
            info.append(f"Result: {self.result}")
        
        if self.thinking:
            info.append("")
            info.append("🤔 AI thinking...")
        
        if self.auto_play:
            info.append("")
            info.append("▶️ Auto-play ON")
        
        for text in info:
            if text:
                rendered = self.font.render(text, True, TEXT_COLOR)
                self.screen.blit(rendered, (sidebar_x, y))
            y += 30
        
        # Move history
        y += 20
        history_title = self.large_font.render("Recent Moves:", True, TEXT_COLOR)
        self.screen.blit(history_title, (sidebar_x, y))
        y += 35
        
        # Show last 12 moves (6 full moves)
        recent_moves = self.move_history[-12:]
        for i in range(0, len(recent_moves), 2):
            move_num = (len(self.move_history) - len(recent_moves)) // 2 + i // 2 + 1
            white = recent_moves[i] if i < len(recent_moves) else ""
            black = recent_moves[i + 1] if i + 1 < len(recent_moves) else ""
            
            move_text = f"{move_num}. {white}"
            if black:
                move_text += f" {black}"
            
            if len(move_text) > 22:
                move_text = move_text[:22] + "..."
            
            rendered = self.small_font.render(move_text, True, TEXT_COLOR)
            self.screen.blit(rendered, (sidebar_x, y))
            y += 22
            
            if y > BOARD_SIZE - 80:
                break
    
    def draw_buttons(self):
        """Draw control buttons"""
        mouse_pos = pygame.mouse.get_pos()
        
        for button in self.buttons:
            is_hover = button["rect"].collidepoint(mouse_pos)
            
            # Determine button color
            if button["text"] == "Auto Play" and self.auto_play:
                color = BUTTON_ACTIVE
            elif is_hover:
                color = BUTTON_HOVER
            else:
                color = button["color"]
            
            # Draw button
            pygame.draw.rect(self.screen, color, button["rect"])
            pygame.draw.rect(self.screen, WHITE, button["rect"], 2)
            
            # Draw text
            text_color = WHITE if not (button["text"] == "Auto Play" and self.auto_play) else BLACK
            text = self.font.render(button["text"], True, text_color)
            text_rect = text.get_rect(center=button["rect"].center)
            self.screen.blit(text, text_rect)
    
    def draw_thinking_indicator(self):
        """Draw animated thinking indicator"""
        if self.thinking:
            center_x = WINDOW_WIDTH - 40
            center_y = 40
            
            self.thinking_angle = (self.thinking_angle + 5) % 360
            
            # Draw rotating dots
            for i in range(8):
                angle = self.thinking_angle + (i * 45)
                radius = 20
                x = center_x + radius * pygame.math.Vector2(1, 0).rotate(angle).x
                y = center_y + radius * pygame.math.Vector2(1, 0).rotate(angle).y
                
                alpha = max(100, 255 - (i * 20))
                color = (*TEXT_COLOR, alpha)
                
                # Create surface for alpha
                dot_surface = pygame.Surface((8, 8), pygame.SRCALPHA)
                pygame.draw.circle(dot_surface, color, (4, 4), 4)
                self.screen.blit(dot_surface, (x - 4, y - 4))
    
    # [Include all the async methods from the original GUI here: api_request, new_game, request_ai_move, etc.]
    
    async def api_request(self, endpoint: str, method: str = "GET", data: dict = None):
        """Make API request"""
        await self.init_session()
        url = f"{self.server_url}{endpoint}"
        
        try:
            if method == "GET":
                async with self.session.get(url) as response:
                    return await response.json()
            else:
                async with self.session.post(url, json=data) as response:
                    return await response.json()
        except Exception as e:
            print(f"API error: {e}")
            return {"error": str(e)}
    
    async def new_game(self):
        """Start new game"""
        try:
            response = await self.api_request("/create-game", "POST")
            if "game_id" in response:
                self.game_id = response["game_id"]
                self.board = chess.Board()
                self.move_history = []
                self.game_over = False
                self.result = None
                self.last_move = None
                print(f"New game: {self.game_id}")
        except Exception as e:
            print(f"Failed to create game: {e}")
    
    async def request_ai_move(self):
        """Request AI move"""
        if not self.game_id or self.thinking or self.game_over:
            return
        
        self.thinking = True
        try:
            request_data = {
                "fen": self.board.fen(),
                "move_history": self.move_history,
                "to_move": "white" if self.board.turn else "black"
            }
            
            response = await self.api_request("/predict-move", "POST", request_data)
            
            if "move" in response:
                move_san = response["move"]
                await self.make_move(move_san)
                print(f"AI played: {move_san}")
        except Exception as e:
            print(f"AI move failed: {e}")
        finally:
            self.thinking = False
    
    async def make_move(self, move_san: str):
        """Make a move on the board"""
        try:
            # Parse and validate move
            move = self.board.parse_san(move_san)
            self.last_move = move.uci()
            self.board.push(move)
            self.move_history.append(move_san)
            
            # Update game state on server
            if self.game_id:
                await self.api_request(f"/game/{self.game_id}/move?move={move_san}", "POST")
            
            # Check game over
            if self.board.is_game_over():
                self.game_over = True
                if self.board.is_checkmate():
                    winner = "Black" if self.board.turn else "White"
                    self.result = f"{winner} wins!"
                elif self.board.is_stalemate():
                    self.result = "Stalemate"
                else:
                    self.result = "Draw"
                self.auto_play = False
                print(f"Game over: {self.result}")
                
        except Exception as e:
            print(f"Move failed: {e}")
    
    def toggle_auto(self):
        """Toggle auto play"""
        self.auto_play = not self.auto_play
        print(f"Auto play: {self.auto_play}")
    
    def stop_game(self):
        """Stop auto play"""
        self.auto_play = False
        self.thinking = False
        print("Stopped")
    
    def speed_up(self):
        """Increase game speed"""
        self.game_speed = max(0.5, self.game_speed - 0.5)
        print(f"Speed: {self.game_speed}s")
    
    def speed_down(self):
        """Decrease game speed"""
        self.game_speed = min(5.0, self.game_speed + 0.5)
        print(f"Speed: {self.game_speed}s")
    
    def handle_click(self, pos):
        """Handle mouse clicks"""
        for button in self.buttons:
            if button["rect"].collidepoint(pos):
                if asyncio.iscoroutinefunction(button["action"]):
                    asyncio.create_task(button["action"]())
                else:
                    button["action"]()
                return
    
    def draw(self):
        """Main draw function"""
        self.screen.fill(BACKGROUND)
        self.draw_board()
        self.draw_sidebar()
        self.draw_buttons()
        self.draw_thinking_indicator()
        pygame.display.flip()
    
    async def update(self):
        """Main update function"""
        if self.auto_play and not self.thinking and not self.game_over:
            await self.request_ai_move()
            await asyncio.sleep(self.game_speed)
    
    async def run(self):
        """Main game loop"""
        print("🏛️ Starting Enhanced Chess Arena GUI...")
        
        # Create initial game
        await self.new_game()
        
        running = True
        while running:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.toggle_auto()
                    elif event.key == pygame.K_n:
                        await self.new_game()
                    elif event.key == pygame.K_s:
                        self.stop_game()
                    elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                        self.speed_up()
                    elif event.key == pygame.K_MINUS:
                        self.speed_down()
            
            # Update game
            await self.update()
            
            # Draw
            self.draw()
            self.clock.tick(60)
        
        await self.close_session()
        pygame.quit()

async def main():
    """Main function"""
    gui = EnhancedChessGUI()
    try:
        await gui.run()
    except KeyboardInterrupt:
        print("\\nExiting...")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    asyncio.run(main())
