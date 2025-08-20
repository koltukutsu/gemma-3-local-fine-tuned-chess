"""
🏛️ Gemma 3 Chess Arena - Simple Intelligence Server
Simplified FastAPI server for chess AI vs AI battles using fine-tuned Gemma 3 270m.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import asyncio
import uvicorn
import logging
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import time
import os
import chess
import random

# ===== DATA MODELS =====

class MoveRequest(BaseModel):
    """Request for AI move prediction"""
    fen: str
    move_history: List[str] = []
    to_move: str  # "white" or "black"

class MoveResponse(BaseModel):
    """Response containing predicted move"""
    move: str
    confidence: float
    thinking_time: float

class GameState(BaseModel):
    """Current game state"""
    game_id: str
    fen: str
    move_history: List[str]
    to_move: str
    game_over: bool
    result: Optional[str] = None

# ===== CHESS AI CLASS =====

class ChessAI:
    """Simple chess AI using fine-tuned Gemma model"""
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.device = None
        self.is_loaded = False

    async def load_model(self, model_path: str = "./chess_gemma_model"):
        """Load the fine-tuned Gemma model"""
        try:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            logging.info(f"Loading model from {model_path}...")
            
            self.tokenizer = AutoTokenizer.from_pretrained(model_path)
            self.model = AutoModelForCausalLM.from_pretrained(
                model_path,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else None
            )
            
            if not torch.cuda.is_available():
                self.model = self.model.to(self.device)
            
            self.model.eval()
            self.is_loaded = True
            logging.info(f"✓ Model loaded successfully on {self.device}")
            
        except Exception as e:
            logging.error(f"Failed to load model: {e}")
            self.is_loaded = False

    async def predict_move(self, fen: str, move_history: List[str], to_move: str) -> MoveResponse:
        """Predict next chess move"""
        start_time = time.time()
        
        try:
            # Create chess board from FEN
            board = chess.Board(fen)
            legal_moves = [board.san(move) for move in board.legal_moves]
            
            if not legal_moves:
                raise Exception("No legal moves available")
            
            if self.is_loaded:
                # Create prompt for AI
                history_str = " ".join(move_history[-10:]) if move_history else "Starting position"
                prompt = f"""Chess position: {fen}
Recent moves: {history_str}
Player to move: {to_move}
Legal moves: {', '.join(legal_moves[:15])}

Best move:"""
                
                # Generate move with AI
                inputs = self.tokenizer(prompt, return_tensors="pt", max_length=512, truncation=True)
                inputs = {k: v.to(self.device) for k, v in inputs.items()}
                
                with torch.no_grad():
                    outputs = self.model.generate(
                        **inputs,
                        max_new_tokens=20,
                        temperature=0.7,
                        do_sample=True,
                        pad_token_id=self.tokenizer.eos_token_id
                    )
                
                response = self.tokenizer.decode(outputs[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True)
                predicted_move = self._extract_move(response, legal_moves)
                confidence = 0.8
            else:
                # Fallback to random move
                predicted_move = random.choice(legal_moves)
                confidence = 0.3
            
            thinking_time = time.time() - start_time
            
            return MoveResponse(
                move=predicted_move,
                confidence=confidence,
                thinking_time=thinking_time
            )
            
        except Exception as e:
            # Emergency fallback
            board = chess.Board(fen)
            legal_moves = [board.san(move) for move in board.legal_moves]
            if legal_moves:
                return MoveResponse(
                    move=random.choice(legal_moves),
                    confidence=0.1,
                    thinking_time=time.time() - start_time
                )
            raise Exception(f"Move prediction failed: {e}")
    
    def _extract_move(self, response: str, legal_moves: List[str]) -> str:
        """Extract chess move from AI response"""
        response = response.strip().lower()
        
        # Look for move in response
        for move in legal_moves:
            if move.lower() in response:
                return move
        
        # Fallback to first legal move
        return random.choice(legal_moves) if legal_moves else "e2e4"

# ===== GLOBAL STATE =====

chess_ai = ChessAI()
active_games: Dict[str, GameState] = {}

# ===== FASTAPI APP =====

app = FastAPI(
    title="🏛️ Gemma 3 Chess Arena - Simple Server",
    description="Simplified chess AI server for AI vs AI battles",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== STARTUP =====

@app.on_event("startup")
async def startup_event():
    """Load model on startup"""
    await chess_ai.load_model()

# ===== ENDPOINTS =====

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "🏛️ Gemma 3 Chess Arena - Simple Server",
        "status": "running",
        "model_loaded": chess_ai.is_loaded
    }

@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "model_loaded": chess_ai.is_loaded}

@app.post("/predict-move", response_model=MoveResponse)
async def predict_move(request: MoveRequest):
    """Predict next chess move"""
    try:
        response = await chess_ai.predict_move(request.fen, request.move_history, request.to_move)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/create-game")
async def create_game():
    """Create new chess game"""
    game_id = f"game_{int(time.time())}"
    game_state = GameState(
        game_id=game_id,
        fen="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
        move_history=[],
        to_move="white",
        game_over=False
    )
    active_games[game_id] = game_state
    return game_state

@app.get("/game/{game_id}")
async def get_game(game_id: str):
    """Get game state"""
    if game_id not in active_games:
        raise HTTPException(status_code=404, detail="Game not found")
    return active_games[game_id]

@app.post("/game/{game_id}/move")
async def make_move(game_id: str, move: str):
    """Make a move in the game"""
    if game_id not in active_games:
        raise HTTPException(status_code=404, detail="Game not found")
    
    game = active_games[game_id]
    board = chess.Board(game.fen)
    
    try:
        # Parse and make the move
        chess_move = board.parse_san(move)
        board.push(chess_move)
        
        # Update game state
        game.fen = board.fen()
        game.move_history.append(move)
        game.to_move = "black" if game.to_move == "white" else "white"
        
        # Check if game is over
        if board.is_game_over():
            game.game_over = True
            if board.is_checkmate():
                winner = "black" if board.turn else "white"  # Opposite of current turn
                game.result = f"{winner} wins by checkmate"
            elif board.is_stalemate():
                game.result = "draw by stalemate"
            else:
                game.result = "draw"
        
        return {
            "success": True,
            "new_fen": game.fen,
            "game_over": game.game_over,
            "result": game.result
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid move: {e}")

@app.delete("/game/{game_id}")
async def delete_game(game_id: str):
    """Delete a game"""
    if game_id in active_games:
        del active_games[game_id]
        return {"message": f"Game {game_id} deleted"}
    raise HTTPException(status_code=404, detail="Game not found")

@app.get("/games")
async def list_games():
    """List all active games"""
    return {"games": list(active_games.keys()), "count": len(active_games)}

# ===== MAIN =====

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    uvicorn.run("server_simple:app", host="127.0.0.1", port=8000, reload=True)
