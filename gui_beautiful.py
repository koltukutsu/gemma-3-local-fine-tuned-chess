"""
🎮 Beautiful Chess GUI - Professional chess interface with proper piece graphics
The ultimate chess viewing experience for AI vs AI battles.
"""

import pygame
import sys
import asyncio
import aiohttp
import json
import time
from typing import Optional, List, Dict
import chess
import os

# Import piece loader
try:
    from download_pieces import load_piece_images, create_piece_images
except ImportError:
    print("Piece loader not available, using fallback graphics")
    load_piece_images = None

# Initialize Pygame
pygame.init()

# Constants
BOARD_SIZE = 640
SQUARE_SIZE = BOARD_SIZE // 8
SIDEBAR_WIDTH = 300
WINDOW_WIDTH = BOARD_SIZE + SIDEBAR_WIDTH
WINDOW_HEIGHT = BOARD_SIZE + 120

# Enhanced Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_SQUARE = (240, 217, 181)  # Light wooden color
DARK_SQUARE = (181, 136, 99)   # Dark wooden color
HIGHLIGHT_MOVE = (255, 255, 100, 150)  # Yellow highlight
HIGHLIGHT_CHECK = (255, 100, 100, 180)  # Red for check
HIGHLIGHT_LAST = (100, 255, 100, 120)   # Green for last move
BACKGROUND = (45, 45, 50)       # Dark professional background
SIDEBAR_BG = (35, 35, 40)       # Darker sidebar
TEXT_COLOR = (255, 255, 255)
TEXT_SECONDARY = (200, 200, 200)
BUTTON_COLOR = (70, 70, 80)
BUTTON_HOVER = (90, 90, 100)
BUTTON_ACTIVE = (50, 150, 50)
BUTTON_DANGER = (150, 50, 50)

class BeautifulChessGUI:
    """Professional chess GUI with beautiful graphics"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("🏛️ Gemma 3 Chess Arena - Professional Edition")
        
        self.clock = pygame.time.Clock()
        
        # Fonts
        self.title_font = pygame.font.Font(None, 36)
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)
        self.large_font = pygame.font.Font(None, 28)
        
        # Load chess piece images
        self.piece_images = self._load_chess_pieces()
        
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
        
        # UI state
        self.buttons = self._create_buttons()
        self.thinking_animation = 0
        self.last_update = time.time()
        
        # Status messages
        self.status_message = "Welcome to Chess Arena"
        self.status_time = time.time()
    
    def _load_chess_pieces(self) -> Dict[str, pygame.Surface]:
        """Load beautiful chess piece images from PNG files"""
        images = {}
        piece_size = SQUARE_SIZE - 8
        
        # List of all chess pieces
        pieces = ['K', 'Q', 'R', 'B', 'N', 'P', 'k', 'q', 'r', 'b', 'n', 'p']
        
        # Get the directory where the script is located
        script_dir = os.path.dirname(os.path.abspath(__file__))
        pieces_dir = os.path.join(script_dir, "pieces")
        
        print(f"🔍 Looking for pieces in: {pieces_dir}")
        
        # Try to load PNG images from pieces folder
        pieces_loaded = 0
        for piece in pieces:
            # Try multiple possible paths
            possible_paths = [
                os.path.join(pieces_dir, f"{piece}.png"),  # Absolute path
                f"pieces/{piece}.png",  # Relative path
                f".//pieces/{piece}.png",  # Current dir with ./
                os.path.join(os.getcwd(), "pieces", f"{piece}.png")  # Current working dir
            ]
            
            loaded = False
            for png_path in possible_paths:
                if os.path.exists(png_path):
                    try:
                        # Load and scale the image
                        image = pygame.image.load(png_path)
                        # Convert for better performance
                        image = image.convert_alpha()
                        # Scale to fit square with some padding
                        image = pygame.transform.scale(image, (piece_size, piece_size))
                        images[piece] = image
                        pieces_loaded += 1
                        loaded = True
                        break
                    except Exception as e:
                        print(f"Failed to load {png_path}: {e}")
                        continue
            
            if not loaded:
                print(f"⚠️ PNG not found for piece {piece}, creating fallback")
                # Create fallback for this piece
                images[piece] = self._create_single_fallback_piece(piece, piece_size)
        
        if pieces_loaded > 0:
            print(f"🎯 Successfully loaded {pieces_loaded}/12 chess piece images!")
        else:
            print("⚠️ No PNG pieces found, using fallback graphics")
        
        return images
    
    def _create_single_fallback_piece(self, piece: str, piece_size: int) -> pygame.Surface:
        """Create a single fallback piece"""
        surface = pygame.Surface((piece_size, piece_size), pygame.SRCALPHA)
        
        piece_symbols = {
            'K': '♔', 'Q': '♕', 'R': '♖', 'B': '♗', 'N': '♘', 'P': '♙',
            'k': '♚', 'q': '♛', 'r': '♜', 'b': '♝', 'n': '♞', 'p': '♟'
        }
        
        font = pygame.font.Font(None, int(piece_size * 0.8))
        
        # Colors
        if piece.isupper():  # White pieces
            bg_color = (250, 250, 250, 240)
            text_color = (20, 20, 20)
            shadow_color = (100, 100, 100, 100)
        else:  # Black pieces
            bg_color = (40, 40, 40, 240)
            text_color = (240, 240, 240)
            shadow_color = (200, 200, 200, 100)
        
        # Draw shadow
        shadow_surface = pygame.Surface((piece_size, piece_size), pygame.SRCALPHA)
        pygame.draw.circle(shadow_surface, shadow_color, 
                         (piece_size//2 + 2, piece_size//2 + 2), piece_size//2 - 4)
        surface.blit(shadow_surface, (0, 0))
        
        # Draw piece background
        pygame.draw.circle(surface, bg_color, 
                         (piece_size//2, piece_size//2), piece_size//2 - 4)
        
        # Draw piece symbol
        if piece in piece_symbols:
            text = font.render(piece_symbols[piece], True, text_color)
            text_rect = text.get_rect(center=(piece_size//2, piece_size//2))
            surface.blit(text, text_rect)
        
        return surface
    
    def _create_fallback_pieces(self) -> Dict[str, pygame.Surface]:
        """Create simple fallback chess pieces"""
        images = {}
        piece_size = SQUARE_SIZE - 8
        
        piece_symbols = {
            'K': '♔', 'Q': '♕', 'R': '♖', 'B': '♗', 'N': '♘', 'P': '♙',
            'k': '♚', 'q': '♛', 'r': '♜', 'b': '♝', 'n': '♞', 'p': '♟'
        }
        
        font = pygame.font.Font(None, int(piece_size * 0.8))
        
        for piece, symbol in piece_symbols.items():
            surface = pygame.Surface((piece_size, piece_size), pygame.SRCALPHA)
            
            # Colors
            if piece.isupper():  # White pieces
                bg_color = (250, 250, 250, 240)
                text_color = (20, 20, 20)
                shadow_color = (100, 100, 100, 100)
            else:  # Black pieces
                bg_color = (40, 40, 40, 240)
                text_color = (240, 240, 240)
                shadow_color = (200, 200, 200, 100)
            
            # Draw shadow
            shadow_surface = pygame.Surface((piece_size, piece_size), pygame.SRCALPHA)
            pygame.draw.circle(shadow_surface, shadow_color, 
                             (piece_size//2 + 2, piece_size//2 + 2), piece_size//2 - 4)
            surface.blit(shadow_surface, (0, 0))
            
            # Draw piece background
            pygame.draw.circle(surface, bg_color, 
                             (piece_size//2, piece_size//2), piece_size//2 - 4)
            
            # Draw piece symbol
            text = font.render(symbol, True, text_color)
            text_rect = text.get_rect(center=(piece_size//2, piece_size//2))
            surface.blit(text, text_rect)
            
            images[piece] = surface
        
        return images
    
    def _create_buttons(self):
        """Create beautiful UI buttons"""
        button_y = BOARD_SIZE + 30
        button_height = 40
        button_width = 90
        spacing = 10
        
        buttons = [
            {"rect": pygame.Rect(20, button_y, button_width, button_height), 
             "text": "New Game", "action": self.new_game, "type": "primary"},
            {"rect": pygame.Rect(20 + (button_width + spacing), button_y, button_width, button_height), 
             "text": "Auto Play", "action": self.toggle_auto, "type": "toggle"},
            {"rect": pygame.Rect(20 + 2*(button_width + spacing), button_y, button_width, button_height), 
             "text": "Stop", "action": self.stop_game, "type": "danger"},
            {"rect": pygame.Rect(20 + 3*(button_width + spacing), button_y, 70, button_height), 
             "text": "Speed+", "action": self.speed_up, "type": "secondary"},
            {"rect": pygame.Rect(20 + 3*(button_width + spacing) + 80, button_y, 70, button_height), 
             "text": "Speed-", "action": self.speed_down, "type": "secondary"},
        ]
        
        return buttons
    
    def set_status(self, message: str):
        """Set status message"""
        self.status_message = message
        self.status_time = time.time()
    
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
        """Draw the beautiful chess board"""
        # Draw board background
        board_rect = pygame.Rect(0, 0, BOARD_SIZE, BOARD_SIZE)
        pygame.draw.rect(self.screen, DARK_SQUARE, board_rect)
        
        # Draw squares
        for row in range(8):
            for col in range(8):
                color = LIGHT_SQUARE if (row + col) % 2 == 0 else DARK_SQUARE
                rect = pygame.Rect(col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
                pygame.draw.rect(self.screen, color, rect)
        
        # Draw coordinates
        coord_font = pygame.font.Font(None, 16)
        for i in range(8):
            # Files (a-h)
            file_char = chr(ord('a') + i)
            text = coord_font.render(file_char, True, BLACK)
            self.screen.blit(text, (i * SQUARE_SIZE + 5, BOARD_SIZE - 16))
            
            # Ranks (1-8)
            rank_char = str(8 - i)
            text = coord_font.render(rank_char, True, BLACK)
            self.screen.blit(text, (5, i * SQUARE_SIZE + 5))
        
        # Draw highlights
        self.draw_highlights()
        
        # Draw pieces
        self.draw_pieces()
        
        # Draw board border
        pygame.draw.rect(self.screen, BLACK, board_rect, 3)
    
    def draw_highlights(self):
        """Draw square highlights with beautiful effects"""
        # Last move highlight
        if self.last_move and len(self.last_move) >= 4:
            try:
                from_square = chess.parse_square(self.last_move[:2])
                to_square = chess.parse_square(self.last_move[2:4])
                
                for square in [from_square, to_square]:
                    row = 7 - chess.square_rank(square)
                    col = chess.square_file(square)
                    
                    highlight_surface = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
                    highlight_surface.fill(HIGHLIGHT_LAST)
                    self.screen.blit(highlight_surface, (col * SQUARE_SIZE, row * SQUARE_SIZE))
            except:
                pass
        
        # Check highlight
        if self.board.is_check():
            king_square = self.board.king(self.board.turn)
            if king_square is not None:
                row = 7 - chess.square_rank(king_square)
                col = chess.square_file(king_square)
                
                check_surface = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
                check_surface.fill(HIGHLIGHT_CHECK)
                self.screen.blit(check_surface, (col * SQUARE_SIZE, row * SQUARE_SIZE))
                
                # Add pulsing effect
                pulse = abs(pygame.math.Vector2(1, 0).rotate(time.time() * 180).x)
                alpha = int(100 + pulse * 100)
                pulse_surface = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
                pulse_surface.fill((*HIGHLIGHT_CHECK[:3], alpha))
                self.screen.blit(pulse_surface, (col * SQUARE_SIZE, row * SQUARE_SIZE))
    
    def draw_pieces(self):
        """Draw chess pieces with shadows"""
        for square in chess.SQUARES:
            piece = self.board.piece_at(square)
            if piece:
                row = 7 - chess.square_rank(square)
                col = chess.square_file(square)
                
                piece_symbol = piece.symbol()
                if piece_symbol in self.piece_images:
                    piece_img = self.piece_images[piece_symbol]
                    
                    # Calculate position (centered in square)
                    img_rect = piece_img.get_rect()
                    x = col * SQUARE_SIZE + (SQUARE_SIZE - img_rect.width) // 2
                    y = row * SQUARE_SIZE + (SQUARE_SIZE - img_rect.height) // 2
                    
                    self.screen.blit(piece_img, (x, y))

    
    def draw_sidebar(self):
        """Draw beautiful sidebar with game information"""
        # Sidebar background
        sidebar_rect = pygame.Rect(BOARD_SIZE, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT)
        pygame.draw.rect(self.screen, SIDEBAR_BG, sidebar_rect)
        
        x = BOARD_SIZE + 15
        y = 20
        
        # Title with icon
        title = self.title_font.render("🏛️ Chess Arena", True, TEXT_COLOR)
        self.screen.blit(title, (x, y))
        y += 50
        
        # Game information box
        info_rect = pygame.Rect(x, y, SIDEBAR_WIDTH - 30, 160)
        pygame.draw.rect(self.screen, BUTTON_COLOR, info_rect)
        pygame.draw.rect(self.screen, TEXT_SECONDARY, info_rect, 1)
        
        info_y = y + 15
        info_x = x + 15
        
        # Game status
        status_items = [
            ("Game ID", self.game_id[-8:] if self.game_id else "None"),
            ("Turn", "White" if self.board.turn else "Black"),
            ("Move", str(self.board.fullmove_number)),
            ("Speed", f"{self.game_speed}s"),
            ("Status", "Playing" if not self.game_over else "Finished"),
        ]
        
        for label, value in status_items:
            label_text = self.small_font.render(f"{label}:", True, TEXT_SECONDARY)
            value_text = self.font.render(str(value), True, TEXT_COLOR)
            
            self.screen.blit(label_text, (info_x, info_y))
            self.screen.blit(value_text, (info_x + 80, info_y))
            info_y += 25
        
        y += 180
        
        # Game result
        if self.result:
            result_text = self.large_font.render(self.result, True, BUTTON_ACTIVE)
            self.screen.blit(result_text, (x, y))
            y += 35
        
        # AI status
        if self.thinking:
            thinking_text = self.font.render("🤔 AI Thinking...", True, TEXT_COLOR)
            self.screen.blit(thinking_text, (x, y))
            y += 30
        
        if self.auto_play:
            auto_text = self.font.render("▶️ Auto-play Active", True, BUTTON_ACTIVE)
            self.screen.blit(auto_text, (x, y))
            y += 30
        
        y += 10
        
        # Move history
        history_title = self.large_font.render("Move History", True, TEXT_COLOR)
        self.screen.blit(history_title, (x, y))
        y += 35
        
        # History box
        history_rect = pygame.Rect(x, y, SIDEBAR_WIDTH - 30, 200)
        pygame.draw.rect(self.screen, BUTTON_COLOR, history_rect)
        pygame.draw.rect(self.screen, TEXT_SECONDARY, history_rect, 1)
        
        history_y = y + 10
        history_x = x + 10
        
        # Show recent moves
        recent_moves = self.move_history[-16:]  # Last 16 half-moves
        for i in range(0, len(recent_moves), 2):
            move_num = (len(self.move_history) - len(recent_moves)) // 2 + i // 2 + 1
            white_move = recent_moves[i] if i < len(recent_moves) else ""
            black_move = recent_moves[i + 1] if i + 1 < len(recent_moves) else ""
            
            # Move number
            num_text = self.small_font.render(f"{move_num}.", True, TEXT_SECONDARY)
            self.screen.blit(num_text, (history_x, history_y))
            
            # White move
            if white_move:
                white_text = self.small_font.render(white_move, True, TEXT_COLOR)
                self.screen.blit(white_text, (history_x + 25, history_y))
            
            # Black move
            if black_move:
                black_text = self.small_font.render(black_move, True, TEXT_COLOR)
                self.screen.blit(black_text, (history_x + 90, history_y))
            
            history_y += 20
            
            if history_y > y + 180:
                break
        
        # Status message
        if time.time() - self.status_time < 5:  # Show for 5 seconds
            status_y = WINDOW_HEIGHT - 80
            status_text = self.small_font.render(self.status_message, True, TEXT_SECONDARY)
            self.screen.blit(status_text, (x, status_y))
    
    def draw_buttons(self):
        """Draw beautiful buttons"""
        mouse_pos = pygame.mouse.get_pos()
        
        for button in self.buttons:
            is_hover = button["rect"].collidepoint(mouse_pos)
            
            # Determine button color
            if button["text"] == "Auto Play" and self.auto_play:
                color = BUTTON_ACTIVE
            elif button["type"] == "danger":
                color = BUTTON_DANGER if is_hover else (100, 40, 40)
            elif is_hover:
                color = BUTTON_HOVER
            else:
                color = BUTTON_COLOR
            
            # Draw button with rounded corners effect
            pygame.draw.rect(self.screen, color, button["rect"])
            pygame.draw.rect(self.screen, TEXT_SECONDARY, button["rect"], 2)
            
            # Draw text
            text_color = WHITE if not (button["text"] == "Auto Play" and self.auto_play) else BLACK
            text = self.font.render(button["text"], True, text_color)
            text_rect = text.get_rect(center=button["rect"].center)
            self.screen.blit(text, text_rect)
    
    def draw_thinking_animation(self):
        """Draw beautiful thinking animation"""
        if not self.thinking:
            return
        
        center_x = WINDOW_WIDTH - 50
        center_y = 50
        
        self.thinking_animation += 4
        
        # Draw rotating neural network pattern
        for i in range(6):
            angle = self.thinking_animation + (i * 60)
            radius = 15 + 5 * pygame.math.Vector2(1, 0).rotate(angle * 2).x
            
            x = center_x + radius * pygame.math.Vector2(1, 0).rotate(angle).x
            y = center_y + radius * pygame.math.Vector2(1, 0).rotate(angle).y
            
            # Fade effect
            alpha = max(50, 255 - (i * 30))
            color = (*TEXT_COLOR, alpha)
            
            # Draw node
            node_surface = pygame.Surface((8, 8), pygame.SRCALPHA)
            pygame.draw.circle(node_surface, color, (4, 4), 4)
            self.screen.blit(node_surface, (x - 4, y - 4))
            
            # Draw connections
            if i > 0:
                prev_angle = self.thinking_animation + ((i-1) * 60)
                prev_radius = 15 + 5 * pygame.math.Vector2(1, 0).rotate(prev_angle * 2).x
                prev_x = center_x + prev_radius * pygame.math.Vector2(1, 0).rotate(prev_angle).x
                prev_y = center_y + prev_radius * pygame.math.Vector2(1, 0).rotate(prev_angle).y
                
                pygame.draw.line(self.screen, (*TEXT_SECONDARY, alpha//2), 
                               (prev_x, prev_y), (x, y), 1)
    
    # [Include all async methods from the simple GUI]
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
            self.set_status(f"API Error: {e}")
            return {"error": str(e)}
    
    async def new_game(self):
        """Start new game"""
        try:
            self.set_status("Creating new game...")
            response = await self.api_request("/create-game", "POST")
            if "game_id" in response:
                self.game_id = response["game_id"]
                self.board = chess.Board()
                self.move_history = []
                self.game_over = False
                self.result = None
                self.last_move = None
                self.set_status("New game started!")
        except Exception as e:
            self.set_status(f"Failed to create game: {e}")
    
    async def request_ai_move(self):
        """Request AI move"""
        if not self.game_id or self.thinking or self.game_over:
            return
        
        self.thinking = True
        try:
            current_player = "White" if self.board.turn else "Black"
            self.set_status(f"{current_player} AI thinking...")
            
            request_data = {
                "fen": self.board.fen(),
                "move_history": self.move_history,
                "to_move": "white" if self.board.turn else "black"
            }
            
            response = await self.api_request("/predict-move", "POST", request_data)
            
            if "move" in response:
                move_san = response["move"]
                await self.make_move(move_san)
                confidence = response.get("confidence", 0)
                self.set_status(f"{current_player} played {move_san} (confidence: {confidence:.2f})")
        except Exception as e:
            self.set_status(f"AI move failed: {e}")
        finally:
            self.thinking = False
    
    async def make_move(self, move_san: str):
        """Make a move on the board"""
        try:
            move = self.board.parse_san(move_san)
            self.last_move = move.uci()
            self.board.push(move)
            self.move_history.append(move_san)
            
            if self.game_id:
                await self.api_request(f"/game/{self.game_id}/move?move={move_san}", "POST")
            
            if self.board.is_game_over():
                self.game_over = True
                if self.board.is_checkmate():
                    winner = "Black" if self.board.turn else "White"
                    self.result = f"{winner} wins by checkmate!"
                elif self.board.is_stalemate():
                    self.result = "Draw by stalemate"
                else:
                    self.result = "Draw"
                self.auto_play = False
                self.set_status(f"Game Over: {self.result}")
                
        except Exception as e:
            self.set_status(f"Move failed: {e}")
    
    def toggle_auto(self):
        """Toggle auto play"""
        self.auto_play = not self.auto_play
        status = "enabled" if self.auto_play else "disabled"
        self.set_status(f"Auto-play {status}")
    
    def stop_game(self):
        """Stop auto play"""
        self.auto_play = False
        self.thinking = False
        self.set_status("Game stopped")
    
    def speed_up(self):
        """Increase game speed"""
        self.game_speed = max(0.5, self.game_speed - 0.5)
        self.set_status(f"Game speed: {self.game_speed}s per move")
    
    def speed_down(self):
        """Decrease game speed"""
        self.game_speed = min(5.0, self.game_speed + 0.5)
        self.set_status(f"Game speed: {self.game_speed}s per move")
    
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
        self.draw_thinking_animation()
        pygame.display.flip()
    
    async def update(self):
        """Main update function"""
        if self.auto_play and not self.thinking and not self.game_over:
            await self.request_ai_move()
            await asyncio.sleep(self.game_speed)
    
    async def run(self):
        """Main game loop"""
        print("🏛️ Starting Beautiful Chess Arena...")
        
        await self.new_game()
        
        running = True
        while running:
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
            
            await self.update()
            self.draw()
            self.clock.tick(60)
        
        await self.close_session()
        pygame.quit()

async def main():
    """Main function"""
    gui = BeautifulChessGUI()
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
