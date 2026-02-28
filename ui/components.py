"""
UI Reusable Components
Contains common UI components such as board rendering and status displays
"""

import gradio as gr
import chess


# =====================================
# Board Rendering Function
# =====================================

def render_board(fen):
    """
    Generate interactive chess board HTML
    
    Args:
        fen: FEN format chess position string
        
    Returns:
        HTML code
    """
    # Handle special cases
    if not fen or fen == "start" or fen.strip() == "":
        fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    
    return f"""
    <div style="display: flex; justify-content: center; margin: 10px 0;">
        <div id="board" style="width: 400px; height: 400px;"></div>
    </div>

    <link rel="stylesheet" 
          href="https://cdnjs.cloudflare.com/ajax/libs/chessboard.js/1.0.0/chessboard-1.0.0.min.css">
    
    <script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/chess.js/0.10.3/chess.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/chessboard.js/1.0.0/chessboard-1.0.0.min.js"></script>

    <script>
        // Wait for DOM and dependencies to fully load
        function initBoard() {{
            if (typeof $ !== 'undefined' && typeof Chessboard !== 'undefined') {{
                // Ensure container exists
                if ($('#board').length) {{
                    try {{
                        var board = Chessboard('board', {{
                            position: '{fen}',
                            draggable: false,
                            pieceTheme: 'https://cdnjs.cloudflare.com/ajax/libs/chessboard.js/1.0.0/img/chesspieces/wikipedia/{{piece}}.png',
                            showErrors: true,
                            sparePieces: false
                        }});
                        
                        // Recalculate on window resize
                        $(window).on('resize', function() {{
                            if (board && typeof board.resize === 'function') {{
                                board.resize();
                            }}
                        }});
                        
                        console.log('Board initialized successfully');
                    }} catch (e) {{
                        console.error('Board initialization failed:', e);
                        $('#board').html('<p style="color: red;">Board initialization failed</p>');
                    }}
                }}
            }} else {{
                console.log('Waiting for dependencies to load...');
                setTimeout(initBoard, 100);
            }}
        }}
        
        // Start initialization
        if (document.readyState === 'loading') {{
            document.addEventListener('DOMContentLoaded', initBoard);
        }} else {{
            initBoard();
        }}
    </script>
    
    <style>
        .board-container {{
            display: flex;
            justify-content: center;
            align-items: center;
            margin: 20px 0;
        }}
        #board {{
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            border-radius: 4px;
            overflow: hidden;
        }}
    </style>
    """


# =====================================
# Status Card Component
# =====================================

def create_status_card(title, value, color="blue"):
    """
    Create a status display card
    
    Args:
        title: Card title
        value: Value to display
        color: Theme color (blue, green, red, purple)
    
    Returns:
        HTML code
    """
    color_map = {
        "blue": "#3b82f6",
        "green": "#10b981",
        "red": "#ef4444",
        "purple": "#8b5cf6",
        "yellow": "#f59e0b"
    }
    
    bg_color = color_map.get(color, color_map["blue"])
    
    return f"""
    <div style="
        background: white;
        border-radius: 8px;
        padding: 16px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        border-left: 4px solid {bg_color};
        margin: 8px 0;
    ">
        <div style="color: #64748b; font-size: 14px; margin-bottom: 8px;">
            {title}
        </div>
        <div style="color: #1e293b; font-size: 24px; font-weight: bold;">
            {value}
        </div>
    </div>
    """


# =====================================
# Analysis Result Display Component
# =====================================

def create_analysis_card(best_move, evaluation, variations=None):
    """
    Create an analysis result display card
    
    Args:
        best_move: Best move
        evaluation: Evaluation value
        variations: List of follow-up variations
    
    Returns:
        HTML code
    """
    # Parse evaluation value
    try:
        eval_float = float(evaluation)
        if eval_float > 0:
            advantage = "White advantage"
            color = "blue"
        elif eval_float < 0:
            advantage = "Black advantage"
            color = "red"
        else:
            advantage = "Equal"
            color = "purple"
    except:
        advantage = "Unknown"
        color = "gray"
        eval_float = 0
    
    # Build HTML
    html = f"""
    <div style="
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        padding: 20px;
        color: white;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        margin: 16px 0;
    ">
        <div style="font-size: 18px; opacity: 0.9; margin-bottom: 12px;">
            🔍 Analysis Result
        </div>
        
        <div style="display: flex; gap: 20px; flex-wrap: wrap;">
            <div style="flex: 1; min-width: 150px;">
                <div style="font-size: 14px; opacity: 0.8;">Best Move</div>
                <div style="font-size: 32px; font-weight: bold;">{best_move}</div>
            </div>
            
            <div style="flex: 1; min-width: 150px;">
                <div style="font-size: 14px; opacity: 0.8;">Evaluation</div>
                <div style="font-size: 32px; font-weight: bold;">{evaluation}</div>
                <div style="font-size: 14px; opacity: 0.9;">{advantage}</div>
            </div>
        </div>
    """
    
    # Add variations
    if variations:
        html += f"""
        <div style="
            margin-top: 16px;
            padding-top: 16px;
            border-top: 1px solid rgba(255,255,255,0.2);
        ">
            <div style="font-size: 14px; opacity: 0.8; margin-bottom: 8px;">
                Follow-up Variations:
            </div>
            <div style="
                background: rgba(255,255,255,0.1);
                border-radius: 6px;
                padding: 10px;
                font-family: monospace;
            ">
                {variations[0] if variations else 'None'}
            </div>
        </div>
        """
    
    html += "</div>"
    return html


# =====================================
# Move History Display Component
# =====================================

def create_move_history(moves_list):
    """
    Create move history display
    
    Args:
        moves_list: List of moves
    
    Returns:
        HTML code
    """
    if not moves_list:
        return "<p style='color: #64748b;'>No move history</p>"
    
    html = '<div style="font-family: monospace;">'
    
    # Two moves per row (White + Black)
    for i in range(0, len(moves_list), 2):
        move_number = i // 2 + 1
        white_move = moves_list[i] if i < len(moves_list) else ""
        black_move = moves_list[i + 1] if i + 1 < len(moves_list) else ""
        
        html += f"""
        <div style="
            display: flex;
            padding: 6px 12px;
            {'background: #f8fafc;' if move_number % 2 == 0 else ''}
            border-radius: 4px;
        ">
            <span style="width: 40px; color: #64748b;">{move_number}.</span>
            <span style="width: 60px; font-weight: bold;">{white_move}</span>
            <span style="width: 60px;">{black_move}</span>
        </div>
        """
    
    html += '</div>'
    return html


# =====================================
# Board Thumbnail Component
# =====================================

def create_board_thumbnail(fen, size=60):
    """
    Create a board thumbnail (for list display)
    
    Args:
        fen: FEN string
        size: Thumbnail size
    
    Returns:
        HTML code
    """
    # For simplicity, return text description
    board = chess.Board(fen)
    turn = "White" if board.turn == chess.WHITE else "Black"
    
    return f"""
    <div style="
        display: inline-block;
        width: {size}px;
        height: {size}px;
        background: #f1f5f9;
        border-radius: 4px;
        padding: 4px;
        text-align: center;
        font-size: 12px;
        border: 1px solid #cbd5e1;
    ">
        <div>{turn} to move</div>
        <div style="font-size: 10px; color: #64748b;">Move {board.fullmove_number}</div>
    </div>
    """


# =====================================
# Message Bubble Component
# =====================================

def create_message_bubble(message, is_user=True):
    """
    Create a chat message bubble
    
    Args:
        message: Message content
        is_user: Whether it's a user message
    
    Returns:
        HTML code
    """
    if is_user:
        return f"""
        <div style="
            display: flex;
            justify-content: flex-end;
            margin: 12px 0;
        ">
            <div style="
                background: #3b82f6;
                color: white;
                padding: 12px 16px;
                border-radius: 18px 18px 4px 18px;
                max-width: 70%;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            ">
                {message}
            </div>
        </div>
        """
    else:
        return f"""
        <div style="
            display: flex;
            justify-content: flex-start;
            margin: 12px 0;
        ">
            <div style="
                background: #f1f5f9;
                color: #1e293b;
                padding: 12px 16px;
                border-radius: 18px 18px 18px 4px;
                max-width: 70%;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            ">
                {message}
            </div>
        </div>
        """


# =====================================
# Loading Spinner Component
# =====================================

def create_loading_spinner():
    """Create a loading animation"""
    return """
    <div style="display: flex; justify-content: center; padding: 20px;">
        <div style="
            width: 40px;
            height: 40px;
            border: 4px solid #f3f3f3;
            border-top: 4px solid #3b82f6;
            border-radius: 50%;
            animation: spin 1s linear infinite;
        "></div>
    </div>
    
    <style>
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
    """


# =====================================
# Evaluation Progress Bar Component
# =====================================

def create_evaluation_bar(evaluation, max_value=5.0):
    """
    Create an evaluation progress bar
    
    Args:
        evaluation: Evaluation value (float)
        max_value: Maximum display value
    
    Returns:
        HTML code
    """
    try:
        eval_float = float(evaluation)
    except:
        eval_float = 0
    
    # Clamp value range
    eval_float = max(-max_value, min(max_value, eval_float))
    
    # Calculate percentage
    percentage = (eval_float + max_value) / (2 * max_value) * 100
    
    # Determine color
    if eval_float > 0.5:
        color = "#3b82f6"  # Blue
    elif eval_float < -0.5:
        color = "#ef4444"  # Red
    else:
        color = "#8b5cf6"  # Purple
    
    return f"""
    <div style="margin: 16px 0;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
            <span style="color: #ef4444;">Black Advantage</span>
            <span style="color: #3b82f6;">White Advantage</span>
        </div>
        <div style="
            width: 100%;
            height: 20px;
            background: linear-gradient(90deg, #ef4444 0%, #f1f5f9 50%, #3b82f6 100%);
            border-radius: 10px;
            position: relative;
            overflow: hidden;
        ">
            <div style="
                position: absolute;
                width: 4px;
                height: 100%;
                background: #1e293b;
                left: {percentage}%;
                transform: translateX(-50%);
                box-shadow: 0 0 4px rgba(0,0,0,0.3);
            "></div>
        </div>
        <div style="text-align: center; margin-top: 4px; font-weight: bold;">
            Current Evaluation: {evaluation}
        </div>
    </div>
    """


# =====================================
# Tooltip Component
# =====================================

def create_tooltip(text, tooltip):
    """
    Create text with tooltip
    
    Args:
        text: Display text
        tooltip: Tooltip content
    
    Returns:
        HTML code
    """
    return f"""
    <span style="
        position: relative;
        border-bottom: 1px dashed #64748b;
        cursor: help;
    " onmouseover="this.querySelector('.tooltip').style.display='block'" 
       onmouseout="this.querySelector('.tooltip').style.display='none'">
        {text}
        <span class="tooltip" style="
            display: none;
            position: absolute;
            bottom: 100%;
            left: 50%;
            transform: translateX(-50%);
            background: #1e293b;
            color: white;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            white-space: nowrap;
            z-index: 1000;
        ">{tooltip}</span>
    </span>
    """


# =====================================
# Quick Button Group Component
# =====================================

def create_button_group(buttons):
    """
    Create a button group
    
    Args:
        buttons: List of buttons, each element as (label, value, color)
    
    Returns:
        HTML code
    """
    html = '<div style="display: flex; gap: 8px; flex-wrap: wrap;">'
    
    for label, value, color in buttons:
        color_map = {
            "blue": "#3b82f6",
            "green": "#10b981",
            "red": "#ef4444",
            "gray": "#64748b"
        }
        bg_color = color_map.get(color, color_map["blue"])
        
        html += f"""
        <button onclick="console.log('{value}')" style="
            background: {bg_color};
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 14px;
            transition: opacity 0.2s;
        " onmouseover="this.style.opacity='0.9'" 
           onmouseout="this.style.opacity='1'">
            {label}
        </button>
        """
    
    html += '</div>'
    return html


# =====================================
# Main Function Test
# =====================================

if __name__ == "__main__":
    # Test components
    import gradio as gr
    
    with gr.Blocks() as test_demo:
        gr.Markdown("# UI Component Testing")
        
        with gr.Tab("Board Rendering"):
            fen_input = gr.Textbox(
                label="FEN",
                value="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
            )
            board_output = gr.HTML(value=render_board(fen_input.value))
            fen_input.change(
                lambda f: render_board(f),
                fen_input,
                board_output
            )
        
        with gr.Tab("Status Cards"):
            gr.HTML(create_status_card("Turn", "White", "blue"))
            gr.HTML(create_status_card("Evaluation", "+0.5", "green"))
            gr.HTML(create_status_card("Status", "In Check", "red"))
        
        with gr.Tab("Analysis Card"):
            gr.HTML(create_analysis_card("e4", "+0.35", ["e4 → e5 → Nf3"]))
        
        with gr.Tab("Move History"):
            moves = ["e4", "e5", "Nf3", "Nc6", "Bb5", "a6"]
            gr.HTML(create_move_history(moves))
        
        with gr.Tab("Evaluation Bar"):
            eval_slider = gr.Slider(-5, 5, 0.5, label="Evaluation")
            eval_bar = gr.HTML(create_evaluation_bar(0.5))
            eval_slider.change(
                lambda v: create_evaluation_bar(v),
                eval_slider,
                eval_bar
            )
        
        with gr.Tab("Message Bubbles"):
            gr.HTML(create_message_bubble("I play e4", is_user=True))
            gr.HTML(create_message_bubble("Okay, White e4. Black's turn.", is_user=False))
        
        with gr.Tab("Loading Animation"):
            gr.HTML(create_loading_spinner())
    
    test_demo.launch()