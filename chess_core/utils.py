"""
Chess Core Utility Functions
"""

import chess
from typing import Optional, Tuple


def validate_fen(fen: str) -> Tuple[bool, Optional[str]]:
    """
    Validate if FEN string is legal
    
    Args:
        fen: FEN string
    
    Returns:
        (is_valid, error_message)
    """
    try:
        chess.Board(fen)
        return True, None
    except ValueError as e:
        return False, str(e)


def fen_to_board(fen: str) -> Optional[chess.Board]:
    """
    Convert FEN to board object
    
    Args:
        fen: FEN string
    
    Returns:
        Board object, None if failed
    """
    try:
        return chess.Board(fen)
    except ValueError:
        return None


def get_game_phase(board: chess.Board) -> str:
    """
    Determine game phase
    
    Args:
        board: Board object
    
    Returns:
        Opening/Middlegame/Endgame
    """
    piece_count = len(board.piece_map())
    
    if piece_count > 28:
        return "Opening"
    elif piece_count > 12:
        return "Middlegame"
    else:
        return "Endgame"


def get_piece_value(board: chess.Board) -> Tuple[int, int]:
    """
    Calculate material value for both sides
    
    Args:
        board: Board object
    
    Returns:
        (white_material_value, black_material_value)
    """
    piece_values = {
        chess.PAWN: 1,
        chess.KNIGHT: 3,
        chess.BISHOP: 3,
        chess.ROOK: 5,
        chess.QUEEN: 9,
        chess.KING: 0
    }
    
    white_value = 0
    black_value = 0
    
    for square, piece in board.piece_map().items():
        value = piece_values.get(piece.piece_type, 0)
        if piece.color == chess.WHITE:
            white_value += value
        else:
            black_value += value
    
    return white_value, black_value


def simplify_fen(fen: str) -> str:
    """
    Simplify FEN (keep only board position and whose turn)
    
    Args:
        fen: Full FEN
    
    Returns:
        Simplified FEN
    """
    parts = fen.split()
    if len(parts) >= 2:
        return f"{parts[0]} {parts[1]}"
    return fen