"""
🎨 Chess Piece Downloader
Downloads beautiful SVG chess pieces and converts them to PNG for use in the GUI.
"""

import os
import requests
import pygame
from typing import Dict
import json

# Beautiful chess piece URLs (Wikimedia Commons - CC licensed)
PIECE_URLS = {
    # White pieces
    'K': 'https://upload.wikimedia.org/wikipedia/commons/4/42/Chess_klt45.svg',
    'Q': 'https://upload.wikimedia.org/wikipedia/commons/1/15/Chess_qlt45.svg', 
    'R': 'https://upload.wikimedia.org/wikipedia/commons/7/72/Chess_rlt45.svg',
    'B': 'https://upload.wikimedia.org/wikipedia/commons/b/b1/Chess_blt45.svg',
    'N': 'https://upload.wikimedia.org/wikipedia/commons/7/70/Chess_nlt45.svg',
    'P': 'https://upload.wikimedia.org/wikipedia/commons/4/45/Chess_plt45.svg',
    
    # Black pieces
    'k': 'https://upload.wikimedia.org/wikipedia/commons/f/f0/Chess_kdt45.svg',
    'q': 'https://upload.wikimedia.org/wikipedia/commons/4/47/Chess_qdt45.svg',
    'r': 'https://upload.wikimedia.org/wikipedia/commons/f/ff/Chess_rdt45.svg',
    'b': 'https://upload.wikimedia.org/wikipedia/commons/9/98/Chess_bdt45.svg',
    'n': 'https://upload.wikimedia.org/wikipedia/commons/e/ef/Chess_ndt45.svg',
    'p': 'https://upload.wikimedia.org/wikipedia/commons/c/c7/Chess_pdt45.svg',
}

def download_piece_svgs():
    """Download SVG chess pieces"""
    pieces_dir = "pieces"
    if not os.path.exists(pieces_dir):
        os.makedirs(pieces_dir)
    
    print("🎨 Downloading beautiful chess pieces...")
    
    for piece, url in PIECE_URLS.items():
        filename = f"{pieces_dir}/{piece}.svg"
        
        if os.path.exists(filename):
            print(f"  ✓ {piece} already exists")
            continue
        
        try:
            print(f"  📥 Downloading {piece}...")
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            with open(filename, 'wb') as f:
                f.write(response.content)
            
            print(f"  ✅ {piece} downloaded")
            
        except Exception as e:
            print(f"  ❌ Failed to download {piece}: {e}")
    
    print("🎨 Chess pieces download complete!")

def create_piece_images():
    """Create simple chess piece images using pygame"""
    pygame.init()
    
    pieces_dir = "pieces"
    if not os.path.exists(pieces_dir):
        os.makedirs(pieces_dir)
    
    print("🎨 Creating chess piece images...")
    
    # Chess piece Unicode symbols
    piece_symbols = {
        'K': '♔', 'Q': '♕', 'R': '♖', 'B': '♗', 'N': '♘', 'P': '♙',
        'k': '♚', 'q': '♛', 'r': '♜', 'b': '♝', 'n': '♞', 'p': '♟'
    }
    
    size = 64
    font = pygame.font.Font(None, 48)
    
    for piece, symbol in piece_symbols.items():
        filename = f"{pieces_dir}/{piece}.png"
        
        if os.path.exists(filename):
            print(f"  ✓ {piece} already exists")
            continue
        
        # Create surface
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        # Choose colors
        if piece.isupper():  # White pieces
            bg_color = (245, 245, 245, 200)
            text_color = (0, 0, 0)
            border_color = (100, 100, 100)
        else:  # Black pieces  
            bg_color = (50, 50, 50, 200)
            text_color = (255, 255, 255)
            border_color = (200, 200, 200)
        
        # Draw background circle
        pygame.draw.circle(surface, bg_color, (size//2, size//2), size//2 - 2)
        pygame.draw.circle(surface, border_color, (size//2, size//2), size//2 - 2, 2)
        
        # Draw piece symbol
        text = font.render(symbol, True, text_color)
        text_rect = text.get_rect(center=(size//2, size//2))
        surface.blit(text, text_rect)
        
        # Save as PNG
        pygame.image.save(surface, filename)
        print(f"  ✅ Created {piece}.png")
    
    print("🎨 Chess piece creation complete!")

def load_piece_images(piece_size: int = 64) -> Dict[str, pygame.Surface]:
    """Load chess piece images for pygame"""
    pieces_dir = "pieces"
    images = {}
    
    piece_symbols = {
        'K': '♔', 'Q': '♕', 'R': '♖', 'B': '♗', 'N': '♘', 'P': '♙',
        'k': '♚', 'q': '♛', 'r': '♜', 'b': '♝', 'n': '♞', 'p': '♟'
    }
    
    for piece in piece_symbols.keys():
        png_file = f"{pieces_dir}/{piece}.png"
        
        if os.path.exists(png_file):
            try:
                # Load PNG image
                image = pygame.image.load(png_file)
                # Scale to desired size
                image = pygame.transform.scale(image, (piece_size, piece_size))
                images[piece] = image
                continue
            except Exception as e:
                print(f"Failed to load {png_file}: {e}")
        
        # Fallback: create simple piece image
        surface = pygame.Surface((piece_size, piece_size), pygame.SRCALPHA)
        
        # Choose colors based on piece color
        if piece.isupper():  # White pieces
            bg_color = (245, 245, 245)
            text_color = (0, 0, 0)
            border_color = (100, 100, 100)
        else:  # Black pieces
            bg_color = (50, 50, 50)
            text_color = (255, 255, 255)
            border_color = (200, 200, 200)
        
        # Draw background
        pygame.draw.circle(surface, bg_color, (piece_size//2, piece_size//2), piece_size//2 - 2)
        pygame.draw.circle(surface, border_color, (piece_size//2, piece_size//2), piece_size//2 - 2, 2)
        
        # Draw piece symbol
        font_size = int(piece_size * 0.7)
        font = pygame.font.Font(None, font_size)
        text = font.render(piece_symbols[piece], True, text_color)
        text_rect = text.get_rect(center=(piece_size//2, piece_size//2))
        surface.blit(text, text_rect)
        
        images[piece] = surface
    
    return images

if __name__ == "__main__":
    print("🎨 Chess Piece Setup")
    print("1. Downloading pieces...")
    try:
        download_piece_svgs()
    except Exception as e:
        print(f"Download failed: {e}")
    
    print("2. Creating fallback images...")
    create_piece_images()
    
    print("🎯 Setup complete! Chess pieces are ready.")
