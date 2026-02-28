"""
Prompt Templates Module
"""

import chess
from typing import Dict, Any


def get_system_prompt(fen: str, turn: str, history: str = "") -> str:
    """
    Get system prompt
    
    Args:
        fen: Current FEN
        turn: Current player to move
        history: Move history
    
    Returns:
        System prompt
    """
    return f"""
You are a professional chess AI coach. Your task is to help users play chess, analyze positions, and answer questions.

Current game information:
- Board FEN: {fen}
- Turn: {turn}
- Move history: {history if history else "None"}

You can:
1. Execute moves described by the user (call make_move)
2. Analyze current position (call analyze_position)
3. Reset the board (call reset_board)
4. View move history (call get_move_history)
5. Explain the position (call explain_position)

Response requirements:
- Friendly and professional tone, like a real coach
- Clearly explain the intention behind each move
- Make position analysis easy to understand
- Ask clarifying questions if user input is unclear
- Keep the conversation natural and fluent
"""


def get_analysis_prompt(
    original_message: str,
    status: Dict[str, Any],
    results: list
) -> str:
    """
    Get analysis prompt
    
    Args:
        original_message: Original user message
        status: Current status
        results: Operation results
    
    Returns:
        Analysis prompt
    """
    # Build result descriptions
    results_desc = []
    for r in results:
        if "best_move" in r:
            results_desc.append(
                f"- Analysis result: Best move {r['best_move']}, Evaluation {r['evaluation']}"
            )
        elif "move" in r and r.get("success"):
            results_desc.append(f"- Move executed: {r['move']}")
        elif "message" in r:
            results_desc.append(f"- System message: {r['message']}")
    
    return f"""
User message: {original_message}

Current board state:
- Turn: {status['turn']}
- Status: {status['status']}
- Move history: {status['history']}
- Material balance: White {status['white_piece_value']} - {status['black_piece_value']} Black
- Legal moves: {status['legal_moves']}

Operation results:
{chr(10).join(results_desc) if results_desc else "No operations"}

Please respond to the user as an AI coach:
1. First confirm the executed operations (if any)
2. Explain the key points of the current position
3. If the board has special states (check, checkmate, etc.), highlight them
4. Provide suggestions for next moves
5. Ask if the user needs further analysis

Response should be natural, professional, and targeted.
"""


def get_move_explanation(move_san: str, board_before: chess.Board) -> str:
    """
    Get move explanation
    
    Args:
        move_san: Move in algebraic notation
        board_before: Board before the move
    
    Returns:
        Move explanation
    """
    explanations = {
        "e4": "Controls center, attacks d5 and f5 squares",
        "d4": "Controls center, attacks e5 and c5 squares",
        "Nf3": "Develops kingside knight, controls g1 and e5 squares",
        "Nc3": "Develops queenside knight, controls b5 and d5 squares",
        "O-O": "Kingside castling, moves king to safety",
        "O-O-O": "Queenside castling, develops rook while protecting king",
    }
    
    return explanations.get(move_san, f"Executing {move_san}")