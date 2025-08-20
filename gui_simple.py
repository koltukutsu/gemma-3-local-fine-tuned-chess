"""
🎮 Simple Chess GUI - Minimal Pygame interface for AI vs AI battles
Clean, focused interface for watching chess AI battles.
"""

import pygame
import sys
import asyncio
import aiohttp
import json
import time
import os
from typing import Optional, List
import chess

# Initialize Pygame
pygame.init()

# Constants
BOARD_SIZE = 512
SQUARE_SIZE = BOARD_SIZE // 8
SIDEBAR_WIDTH = 250
WINDOW_WIDTH = BOARD_SIZE + SIDEBAR_WIDTH
WINDOW_HEIGHT = BOARD_SIZE + 80

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_BROWN = (240, 217, 181)
DARK_BROWN = (181, 136, 99)
HIGHLIGHT = (255, 255, 0, 100)
BACKGROUND = (40, 40, 40)
TEXT_COLOR = (255, 255, 255)
BUTTON_COLOR = (60, 60, 60)
BUTTON_HOVER = (80, 80, 80)

# Piece symbols
PIECES = {
    'K': '♔', 'Q': '♕', 'R': '♖', 'B': '♗', 'N': '♘', 'P': '♙',
    'k': '♚', 'q': '♛', 'r': '♜', 'b': '♝', 'n': '♞', 'p': '♟'
}

class SimpleChessGUI:
    """Simple chess GUI for AI vs AI battles"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("🏛️ Gemma 3 Chess Arena")
        
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 32)
        self.piece_font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 20)
        
        # Game state
        self.board = chess.Board()
        self.game_id = None
        self.move_history = []
        self.auto_play = False
        self.thinking = False
        self.last_move = None
        self.game_over = False
        self.result = None
        
        # Server connection
        self.server_url = "http://127.0.0.1:8000"
        self.session = None
        
        # UI
        self.buttons = self._create_buttons()
    
    def _create_buttons(self):
        """Create UI buttons"""
        button_y = BOARD_SIZE + 20
        return [
            {"rect": pygame.Rect(20, button_y, 80, 30), "text": "New Game", "action": self.new_game},
            {"rect": pygame.Rect(120, button_y, 80, 30), "text": "Auto Play", "action": self.toggle_auto},
            {"rect": pygame.Rect(220, button_y, 60, 30), "text": "Stop", "action": self.stop_game},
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
        """Draw the chess board"""
        for row in range(8):
            for col in range(8):
                color = LIGHT_BROWN if (row + col) % 2 == 0 else DARK_BROWN
                rect = pygame.Rect(col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
                pygame.draw.rect(self.screen, color, rect)
                
                # Draw pieces
                square = chess.square(col, 7 - row)
                piece = self.board.piece_at(square)
                if piece:
                    piece_symbol = piece.symbol()
                    
                    # Try to load PNG piece image first with multiple paths
                    piece_loaded = False
                    possible_paths = [
                        f"pieces/{piece_symbol}.png",  # Relative path
                        f"./pieces/{piece_symbol}.png",  # Current dir with ./
                        os.path.join(os.getcwd(), "pieces", f"{piece_symbol}.png"),  # Current working dir
                        os.path.join(os.path.dirname(os.path.abspath(__file__)), "pieces", f"{piece_symbol}.png")  # Script dir
                    ]
                    
                    for png_path in possible_paths:
                        if os.path.exists(png_path):
                            try:
                                piece_img = pygame.image.load(png_path)
                                piece_img = pygame.transform.scale(piece_img, (SQUARE_SIZE - 10, SQUARE_SIZE - 10))
                                piece_rect = pygame.Rect(rect.x + 5, rect.y + 5, SQUARE_SIZE - 10, SQUARE_SIZE - 10)
                                self.screen.blit(piece_img, piece_rect)
                                piece_loaded = True
                                break
                            except:
                                continue
                    
                    # Fallback to Unicode symbol if PNG not loaded
                    if not piece_loaded:
                        symbol = PIECES.get(piece_symbol, piece_symbol)
                        text = self.piece_font.render(symbol, True, BLACK)
                        text_rect = text.get_rect(center=rect.center)
                        self.screen.blit(text, text_rect)
        
        # Highlight last move
        if self.last_move:
            try:
                move = chess.Move.from_uci(self.last_move)
                for square in [move.from_square, move.to_square]:
                    col = chess.square_file(square)
                    row = 7 - chess.square_rank(square)
                    highlight_surface = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
                    highlight_surface.fill(HIGHLIGHT)
                    self.screen.blit(highlight_surface, (col * SQUARE_SIZE, row * SQUARE_SIZE))
            except:
                pass
    
    def draw_sidebar(self):
        """Draw game information sidebar"""
        sidebar_x = BOARD_SIZE + 10
        y = 20
        
        # Title
        title = self.font.render("Chess Arena", True, TEXT_COLOR)
        self.screen.blit(title, (sidebar_x, y))
        y += 40
        
        # Game info
        info = [
            f"Game: {self.game_id or 'None'}",
            f"Turn: {'White' if self.board.turn else 'Black'}",
            f"Move: {self.board.fullmove_number}",
            f"Status: {'Playing' if not self.game_over else 'Finished'}",
        ]
        
        if self.result:
            info.append(f"Result: {self.result}")
        
        if self.thinking:
            info.append("AI thinking...")
        
        for text in info:
            rendered = self.small_font.render(text, True, TEXT_COLOR)
            self.screen.blit(rendered, (sidebar_x, y))
            y += 25
        
        # Move history (last 10 moves)
        y += 20
        history_title = self.font.render("Recent Moves:", True, TEXT_COLOR)
        self.screen.blit(history_title, (sidebar_x, y))
        y += 30
        
        recent_moves = self.move_history[-20:]  # Last 20 half-moves
        for i in range(0, len(recent_moves), 2):
            move_num = len(self.move_history) // 2 - len(recent_moves) // 2 + i // 2 + 1
            white = recent_moves[i] if i < len(recent_moves) else ""
            black = recent_moves[i + 1] if i + 1 < len(recent_moves) else ""
            
            move_text = f"{move_num}. {white} {black}".strip()
            if len(move_text) > 20:
                move_text = move_text[:20] + "..."
            
            rendered = self.small_font.render(move_text, True, TEXT_COLOR)
            self.screen.blit(rendered, (sidebar_x, y))
            y += 20
            
            if y > BOARD_SIZE - 50:
                break
    
    def draw_buttons(self):
        """Draw control buttons"""
        mouse_pos = pygame.mouse.get_pos()
        
        for button in self.buttons:
            is_hover = button["rect"].collidepoint(mouse_pos)
            color = BUTTON_HOVER if is_hover else BUTTON_COLOR
            
            pygame.draw.rect(self.screen, color, button["rect"])
            pygame.draw.rect(self.screen, WHITE, button["rect"], 1)
            
            text = self.small_font.render(button["text"], True, TEXT_COLOR)
            text_rect = text.get_rect(center=button["rect"].center)
            self.screen.blit(text, text_rect)
    
    def draw_thinking(self):
        """Draw thinking indicator"""
        if self.thinking:
            x, y = WINDOW_WIDTH - 30, 30
            angle = (pygame.time.get_ticks() / 100) % 360
            
            for i in range(6):
                dot_angle = angle + (i * 60)
                dx = 15 * pygame.math.Vector2(1, 0).rotate(dot_angle).x
                dy = 15 * pygame.math.Vector2(1, 0).rotate(dot_angle).y
                
                alpha = max(50, 255 - (i * 40))
                pygame.draw.circle(self.screen, (*TEXT_COLOR, alpha), (int(x + dx), int(y + dy)), 3)
    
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
        self.draw_thinking()
        pygame.display.flip()
    
    async def update(self):
        """Main update function"""
        if self.auto_play and not self.thinking and not self.game_over:
            await self.request_ai_move()
            await asyncio.sleep(1.0)  # Pause between moves
    
    async def run(self):
        """Main game loop"""
        print("🏛️ Starting Chess Arena GUI...")
        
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
            
            # Update game
            await self.update()
            
            # Draw
            self.draw()
            self.clock.tick(60)
        
        await self.close_session()
        pygame.quit()

async def main():
    """Main function"""
    gui = SimpleChessGUI()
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
