"""
FEN Analysis Tab Module
Function: Input FEN format board position, display board and analyze best moves
"""

import gradio as gr
import os
from chess_core.engine import get_engine
from ui.components import render_board, create_analysis_card


def create_fen_tab():
    """
    Create FEN analysis tab
    """
    with gr.TabItem("📊 FEN Analysis Mode"):
        gr.Markdown("""
        ### Input FEN format board position for analysis
        
        **FEN Format Explanation:**
        ```
        Board position / Active color / Castling rights / En passant / Halfmove clock / Fullmove number
        ```
        
        **Examples:**
        - Initial board: `rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1`
        - Italian Game: `r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 2 3`
        """)
        
        with gr.Row():
            with gr.Column(scale=2):
                # FEN input box
                fen_input = gr.Textbox(
                    label="FEN Position",
                    lines=3,
                    placeholder="e.g.: rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1",
                    value="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
                )
                
                # Analysis buttons
                with gr.Row():
                    analyze_btn = gr.Button("🔍 Analyze Position", variant="primary", size="lg", scale=2)
                    clear_btn = gr.Button("🗑️ Clear", size="lg", scale=1)
                
                # Analysis results area
                with gr.Group():
                    gr.Markdown("### 📈 Analysis Results")
                    analysis_output = gr.HTML(label="Analysis Details")
            
            with gr.Column(scale=1):
                # Board display
                board_output = gr.HTML(
                    label="Board Display",
                    value=render_board("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
                )
        
        # Common examples
        gr.Markdown("### 📋 Common Examples")
        
        examples = [
            ["Initial Board", "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"],
            ["Italian Game", "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 2 3"],
            ["Ruy Lopez", "r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/5N2/PPPP1PPP/RNBQ1RK1 w kq - 0 5"],
            ["King Endgame", "4k3/8/8/8/8/8/8/4K3 w - - 0 1"],
            ["Castling Test", "r3k2r/pppp1ppp/8/8/8/8/PPPP1PPP/R3K2R w KQkq - 0 1"],
            ["Sicilian Defense", "rnbqkbnr/pp1ppppp/8/2p5/4P3/8/PPPP1PPP/RNBQKBNR w KQkq c6 0 2"],
        ]
        
        # Create example button grid
        with gr.Row():
            for i in range(0, len(examples), 2):
                with gr.Column():
                    for desc, fen in examples[i:i+2]:
                        gr.Button(f"📌 {desc}", size="sm").click(
                            lambda f=fen: (f, render_board(f)),
                            None,
                            [fen_input, board_output]
                        )
        
        # Advanced options
        with gr.Accordion("⚙️ Advanced Options", open=False):
            time_limit = gr.Slider(
                minimum=0.5,
                maximum=5.0,
                value=2.0,
                step=0.5,
                label="Analysis Time (seconds)"
            )
            multipv = gr.Slider(
                minimum=1,
                maximum=5,
                value=3,
                step=1,
                label="Number of Best Moves to Display"
            )
        
        # Analysis function
        def analyze_fen(fen, time_sec, multipv_count):
            """Analyze FEN position"""
            try:
                if not fen or fen.strip() == "":
                    return render_board("start"), "Please enter FEN"
                
                # Get engine
                engine = get_engine()
                
                # Analyze position
                result = engine.analyze_position(fen, time_limit=time_sec, multipv=multipv_count)
                
                if result["success"]:
                    # Create analysis card
                    analysis_html = create_analysis_card(
                        result["best_move"],
                        result["evaluation"],
                        result.get("variations", [])
                    )
                    
                    # Add multiple move list
                    if result.get("best_moves"):
                        analysis_html += "<br><h4>Other Options:</h4><ul>"
                        for move in result["best_moves"][1:]:
                            analysis_html += f"<li>{move['rank']}. {move['move']} ({move['evaluation']})</li>"
                        analysis_html += "</ul>"
                    
                    return render_board(fen), analysis_html
                else:
                    return render_board(fen), f"❌ Analysis failed: {result.get('error', 'Unknown error')}"
                    
            except Exception as e:
                return render_board(fen), f"❌ Error: {str(e)}"
        
        def clear_inputs():
            """Clear inputs"""
            default_fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
            return default_fen, render_board(default_fen), ""
        
        # Event bindings
        fen_input.change(
            lambda f: render_board(f),
            inputs=fen_input,
            outputs=board_output
        )
        
        analyze_btn.click(
            analyze_fen,
            inputs=[fen_input, time_limit, multipv],
            outputs=[board_output, analysis_output]
        )
        
        clear_btn.click(
            clear_inputs,
            None,
            [fen_input, board_output, analysis_output]
        )
        
        # Help information
        with gr.Accordion("❓ Help", open=False):
            gr.Markdown("""
            **Steps:**
            1. Paste FEN string in the input box
            2. Click "Analyze Position" button
            3. View analysis results
            
            **FEN Format Explanation:**
            - **Part 1**: Board position (8 rows, separated by /)
              - r/n/b/q/k/b/n/r: Black pieces
              - R/N/B/Q/K/B/N/R: White pieces
              - Numbers: consecutive empty squares
            - **Part 2**: Active color (w=White, b=Black)
            - **Part 3**: Castling rights (KQkq)
            - **Part 4**: En passant target square
            - **Part 5**: Halfmove clock (50-move rule)
            - **Part 6**: Fullmove number
            
            **Evaluation Meaning:**
            - Positive: White advantage
            - Negative: Black advantage
            - Unit: Pawns (1.0 = one pawn advantage)
            - Mate in X: Checkmate in X moves
            """)
    
    return {
        "fen_input": fen_input,
        "board_output": board_output,
        "analysis_output": analysis_output
    }