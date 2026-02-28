"""
Session Data Models
"""

import chess
from typing import List, Dict, Any, Optional


class ChessSession:
    """Chess session class, manages board state for a single conversation"""
    
    def __init__(self, session_id: str = "default"):
        """
        Initialize session
        
        Args:
            session_id: Session ID
        """
        self.session_id = session_id
        self.board = chess.Board()
        self.history: List[str] = []
        self.last_analysis: Optional[Dict[str, Any]] = None
        self.created_at = None  # Can add timestamp
        self.updated_at = None
    
    def make_move(self, move_san: str) -> Dict[str, Any]:
        """
        Execute a move
        
        Args:
            move_san: Move in standard algebraic notation
        
        Returns:
            Execution result
        """
        try:
            # Parse move
            move = self.board.parse_san(move_san)
            
            # Check legality
            if move not in self.board.legal_moves:
                return {
                    "success": False,
                    "error": f"Illegal move: {move_san}",
                    "fen": self.board.fen(),
                    "turn": "White" if self.board.turn == chess.WHITE else "Black"
                }
            
            # Execute move
            self.board.push(move)
            self.history.append(move_san)
            
            return {
                "success": True,
                "fen": self.board.fen(),
                "move": move_san,
                "turn": "White" if self.board.turn == chess.WHITE else "Black",
                "move_number": len(self.history)
            }
            
        except ValueError as e:
            return {
                "success": False,
                "error": f"Invalid move format: {move_san} - {str(e)}",
                "fen": self.board.fen()
            }
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current board status
        
        Returns:
            Status information
        """
        # Check special states
        if self.board.is_checkmate():
            winner = "Black" if self.board.turn == chess.WHITE else "White"
            status = f"Checkmate! {winner} wins"
            game_over = True
        elif self.board.is_stalemate():
            status = "Stalemate"
            game_over = True
        elif self.board.is_insufficient_material():
            status = "Insufficient material, draw"
            game_over = True
        elif self.board.is_seventyfive_moves():
            status = "75-move rule draw"
            game_over = True
        elif self.board.is_fivefold_repetition():
            status = "Fivefold repetition draw"
            game_over = True
        elif self.board.is_check():
            status = f"{'White' if self.board.turn == chess.WHITE else 'Black'} is in check"
            game_over = False
        else:
            status = "Normal play"
            game_over = False
        
        # Calculate material values for both sides
        from chess_core.utils import get_piece_value
        white_value, black_value = get_piece_value(self.board)
        
        return {
            "fen": self.board.fen(),
            "turn": "White" if self.board.turn == chess.WHITE else "Black",
            "turn_code": "w" if self.board.turn == chess.WHITE else "b",
            "status": status,
            "game_over": game_over,
            "history": " → ".join(self.history) if self.history else "None",
            "move_count": len(self.history),
            "fullmove_number": self.board.fullmove_number,
            "white_piece_value": white_value,
            "black_piece_value": black_value,
            "material_balance": white_value - black_value,
            "legal_moves": len(list(self.board.legal_moves))
        }
    
    def reset(self) -> Dict[str, Any]:
        """
        Reset board to initial position
        
        Returns:
            Reset result
        """
        self.board = chess.Board()
        self.history = []
        self.last_analysis = None
        
        return {
            "success": True,
            "message": "Board has been reset to initial position",
            "fen": self.board.fen()
        }
    
    def get_move_history(self) -> List[Dict[str, str]]:
        """
        Get formatted move history
        
        Returns:
            List of move history, grouped in pairs
        """
        moves = []
        for i in range(0, len(self.history), 2):
            move_number = i // 2 + 1
            white_move = self.history[i] if i < len(self.history) else ""
            black_move = self.history[i + 1] if i + 1 < len(self.history) else ""
            moves.append({
                "number": move_number,
                "white": white_move,
                "black": black_move
            })
        return moves
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "session_id": self.session_id,
            "fen": self.board.fen(),
            "history": self.history,
            "status": self.get_status()
        }