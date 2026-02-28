"""
Stockfish Engine Wrapper
Provides chess position analysis functionality
"""

import chess
import chess.engine
import os
import time
from typing import Dict, Any, Optional


class StockfishEngine:
    """Stockfish Engine Wrapper Class"""
    
    def __init__(self, engine_path: str):
        """
        Initialize engine
        
        Args:
            engine_path: Path to Stockfish executable
        """
        self.engine_path = engine_path
        self.engine = None
        self._check_engine()
    
    def _check_engine(self):
        """Check if engine file exists"""
        if not os.path.exists(self.engine_path):
            raise FileNotFoundError(
                f"Stockfish engine not found: {self.engine_path}\n"
                "Please download the engine and set the correct path."
            )
    
    def _ensure_engine(self):
        """Ensure engine is started"""
        if self.engine is None:
            self.engine = chess.engine.SimpleEngine.popen_uci(self.engine_path)
    
    def analyze_position(
        self, 
        fen: str, 
        time_limit: float = 2.0,
        multipv: int = 3
    ) -> Dict[str, Any]:
        """
        Analyze board position
        
        Args:
            fen: FEN format board state
            time_limit: Analysis time limit (seconds)
            multipv: Number of best moves to return
        
        Returns:
            Dictionary containing analysis results
        """
        try:
            # Validate FEN
            board = chess.Board(fen)
            
            # Start engine
            self._ensure_engine()
            
            # Set analysis limit
            limit = chess.engine.Limit(time=time_limit)
            
            # Get best move
            result = self.engine.play(board, limit)
            
            # Get detailed analysis
            info = self.engine.analyse(
                board, 
                limit,
                multipv=multipv,
                info=chess.engine.INFO_ALL
            )
            
            # Get evaluation
            score = info[0]["score"].white()
            if score.is_mate():
                mate_in = score.mate()
                eval_str = f"Mate in {abs(mate_in)}"
                eval_value = 100.0 if mate_in > 0 else -100.0
            else:
                eval_value = score.score() / 100.0
                eval_str = f"{eval_value:+.2f}"
            
            # Get variations
            variations = []
            if "pv" in info[0]:
                pv_moves = []
                for move in info[0]["pv"][:8]:
                    try:
                        pv_moves.append(board.san(move))
                        board.push(move)
                    except:
                        break
                variations.append(" → ".join(pv_moves))
            
            # Get multiple best moves
            best_moves = []
            for i, analysis in enumerate(info[:multipv]):
                move = analysis["pv"][0] if "pv" in analysis else None
                if move:
                    move_san = chess.Board(fen).san(move)
                    score = analysis["score"].white()
                    if score.is_mate():
                        move_eval = f"Mate in {abs(score.mate())}"
                    else:
                        move_eval = f"{score.score()/100:+.2f}"
                    best_moves.append({
                        "rank": i + 1,
                        "move": move_san,
                        "evaluation": move_eval
                    })
            
            return {
                "success": True,
                "fen": fen,
                "best_move": chess.Board(fen).san(result.move),
                "evaluation": eval_str,
                "eval_value": eval_value,
                "variations": variations,
                "best_moves": best_moves,
                "depth": info[0].get("depth", 0),
                "nodes": info[0].get("nodes", 0),
                "time": info[0].get("time", 0)
            }
            
        except ValueError as e:
            return {
                "success": False,
                "error": f"FEN format error: {str(e)}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Analysis failed: {str(e)}"
            }
    
    def quit(self):
        """Close engine"""
        if self.engine:
            self.engine.quit()
            self.engine = None
    
    def __enter__(self):
        self._ensure_engine()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.quit()


# Global singleton
_engine_instance = None

def get_engine(engine_path: str = None) -> StockfishEngine:
    """Get engine singleton"""
    global _engine_instance
    if _engine_instance is None:
        if engine_path is None:
            engine_path = os.getenv("STOCKFISH_PATH")
        _engine_instance = StockfishEngine(engine_path)
    return _engine_instance