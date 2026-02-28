"""
Chat Tab Module
"""

import gradio as gr
import json
import os
import chess
from typing import List, Dict, Any, Optional

# Ensure these import paths are correct
from sessions.manager import session_manager
from llm.gemini_client import gemini_client
from llm.tools import tools
from llm.prompts import get_analysis_prompt
from ui.components import render_board
from chess_core.engine import get_engine


def process_chat_message(message, session_id="default"):
    """
    Process user's natural language input (using Gemini)
    """
    if not message or message.strip() == "":
        return "Please enter a message..."
    
    # Get session
    session = session_manager.get_session(session_id)
    current_fen = session.board.fen()
    current_turn = "White" if session.board.turn == chess.WHITE else "Black"
    
    try:
        # Construct prompt
        system_prompt = f"""
        You are a chess assistant. Current board FEN: {current_fen}
        Turn: {current_turn}
        Move history: {session.get_status()['history']}
        
        Available tools:
        {json.dumps(tools, ensure_ascii=False, indent=2)}
        
        Please analyze the user input. If a tool needs to be called, return it in JSON format:
        {{"tool": "tool_name", "parameters": {{...}}}}
        
        Otherwise, reply directly to the user.
        """
        
        # Call Gemini
        response = gemini_client.chat_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            tools=tools,
            temperature=0.3
        )
        
        response_message = response.choices[0].message
        
        # Handle function calls
        tool_call = gemini_client.parse_function_call(response)
        
        if tool_call:
            results = []
            function_name = tool_call["name"]
            function_args = tool_call["arguments"]
            
            # Execute corresponding function
            if function_name == "make_move":
                result = session.make_move(function_args["move"])
                results.append(result)
                
            elif function_name == "analyze_position":
                # Call engine for analysis
                engine = get_engine()
                engine_result = engine.analyze_position(session.board.fen())
                session.last_analysis = engine_result
                results.append(engine_result)
                
            elif function_name == "reset_board":
                result = session.reset()
                results.append({"message": result["message"]})
                
            elif function_name == "get_move_history":
                history = session.get_move_history()
                results.append({"history": history})
            
            # Generate natural language response
            return generate_chat_response(message, session, results, response_message.content)
        else:
            # No function call, return direct reply
            return response_message.content
            
    except Exception as e:
        return f"Error processing message: {str(e)}. Please try again."


def generate_chat_response(original_message, session, results, ai_suggestion=""):
    """Generate natural language response"""
    status = session.get_status()
    
    # If AI suggestion exists, use it directly
    if ai_suggestion:
        return ai_suggestion
    
    # Otherwise generate simple response
    if results and "best_move" in results[0]:
        r = results[0]
        return f"Analysis complete! Recommended move: {r['best_move']}, Evaluation: {r['evaluation']}. Current status: {status['status']}, Turn: {status['turn']}."
    elif results and "move" in results[0] and results[0].get("success"):
        return f"Recorded {results[0]['move']}. Current status: {status['status']}, Turn: {status['turn']}."
    else:
        return f"Current turn: {status['turn']}, Status: {status['status']}. What's your move?"


def handle_general_chat(message, session):
    """Handle general chat (no function calls)"""
    status = session.get_status()
    
    prompt = f"""
    User says: {message}
    
    Current board state:
    - Turn: {status['turn']}
    - Status: {status['status']}
    - Move history: {status['history']}
    
    Please respond in a friendly manner as a chess assistant.
    """
    
    try:
        response = gemini_client.chat_completion(
            messages=[
                {"role": "system", "content": "You are a chess assistant."},
                {"role": "user", "content": prompt}
            ],
            model="gemini-1.5-flash",
            temperature=0.7,
            max_tokens=200
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        return f"Current turn: {status['turn']}, please tell me your move."


def create_chat_tab():
    """
    Create chat mode tab
    """
    with gr.TabItem("💬 AI Chat Mode"):
        gr.Markdown("""
        ### 🎯 Play chess like chatting!
        
        **No need to input FEN**, simply describe your moves:
        - **Moves**: "I play e4", "Opponent e5", "I play Nf3, opponent Nc6"
        - **Analysis**: "Who has the advantage now?", "Analyze current position"
        - **Reset**: "I want to start a new game"
        """)
        
        # Session state
        session_id = gr.State("default")
        
        with gr.Row():
            # Left column: board and info
            with gr.Column(scale=1):
                # Board display
                chat_board = gr.HTML(
                    label="Current board",
                    value=render_board("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
                )
                
                # Board status info
                with gr.Group():
                    gr.Markdown("### 📊 Current Status")
                    
                    with gr.Row():
                        chat_turn = gr.Textbox(
                            label="Turn",
                            interactive=False,
                            value="White",
                            scale=1
                        )
                        chat_status = gr.Textbox(
                            label="Status",
                            interactive=False,
                            value="Normal play",
                            scale=2
                        )
                    
                    chat_fen = gr.Textbox(
                        label="FEN",
                        interactive=False,
                        lines=2,
                        value="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
                    )
                    
                    chat_history_moves = gr.Textbox(
                        label="Move history",
                        interactive=False,
                        lines=2,
                        value="None"
                    )
                    
                    with gr.Row():
                        material_balance = gr.Textbox(
                            label="Material balance",
                            interactive=False,
                            value="White 39 - 39 Black"
                        )
                        legal_moves = gr.Textbox(
                            label="Legal moves",
                            interactive=False,
                            value="20"
                        )
            
            # Right column: chat area
            with gr.Column(scale=1):
                chatbot = gr.Chatbot(
                    label="Conversation history",
                    height=450,
                    bubble_full_width=False
                )
                
                with gr.Row():
                    msg = gr.Textbox(
                        label="Your message",
                        placeholder="e.g., I play e4 / Who's winning? / New game",
                        lines=2,
                        scale=8
                    )
                    send_btn = gr.Button(
                        "Send",
                        variant="primary",
                        scale=1,
                        min_width=80
                    )
                
                with gr.Row():
                    clear_btn = gr.Button("🗑️ Clear chat", size="sm")
                    reset_btn = gr.Button("🔄 Reset board", size="sm", variant="secondary")
                    analyze_btn = gr.Button("📊 Analyze current", size="sm", variant="secondary")
        
        # Quick input examples
        gr.Markdown("### 📝 Quick Input")
        
        examples = [
            ["Opening e4", "I play e4"],
            ["Opponent responds", "Opponent e5"],
            ["Develop knight", "I play Nf3"],
            ["Opponent develops", "Opponent Nc6"],
            ["Who's winning", "Who has the advantage now?"],
            ["Analyze", "Analyze current position"],
            ["Reset", "I want to start a new game"],
            ["Move history", "What moves have been played?"]
        ]
        
        # Create quick buttons
        with gr.Row():
            for i in range(0, len(examples), 4):
                with gr.Column():
                    for desc, example in examples[i:i+4]:
                        gr.Button(f"📌 {desc}", size="sm").click(
                            lambda e=example: e,
                            None,
                            msg
                        )
        
        # Function definitions
        def update_chat_display(session_id):
            """Update board display and info"""
            session = session_manager.get_session(session_id)
            status = session.get_status()
            return (
                render_board(status["fen"]),
                status["turn"],
                status["status"],
                status["fen"],
                status["history"],
                f"White {status['white_piece_value']} - {status['black_piece_value']} Black",
                str(status["legal_moves"])
            )
        
        def chat_respond(message, history, session_id):
            """Process user message and update interface"""
            if not message or message.strip() == "":
                return "", history, session_id
            
            # Get bot response
            bot_message = process_chat_message(message, session_id)
            
            # Update conversation history
            history.append((message, bot_message))
            
            # Update display
            board_html, turn, status, fen, moves, material, legal = update_chat_display(session_id)
            
            return "", history, session_id, board_html, turn, status, fen, moves, material, legal
        
        def reset_chat(session_id):
            """Reset board"""
            session = session_manager.get_session(session_id)
            session.reset()
            return update_chat_display(session_id)
        
        def analyze_current(session_id):
            """Analyze current position"""
            session = session_manager.get_session(session_id)
            bot_message = process_chat_message("Analyze current position", session_id)
            
            # Get current conversation history
            current_history = chatbot.value or []
            current_history.append(("Analyze current position", bot_message))
            
            # Update display
            board_html, turn, status, fen, moves, material, legal = update_chat_display(session_id)
            
            return current_history, board_html, turn, status, fen, moves, material, legal
        
        # Event bindings
        msg.submit(
            chat_respond,
            [msg, chatbot, session_id],
            [msg, chatbot, session_id, chat_board, chat_turn, chat_status, 
             chat_fen, chat_history_moves, material_balance, legal_moves]
        )
        
        send_btn.click(
            chat_respond,
            [msg, chatbot, session_id],
            [msg, chatbot, session_id, chat_board, chat_turn, chat_status, 
             chat_fen, chat_history_moves, material_balance, legal_moves]
        )
        
        reset_btn.click(
            reset_chat,
            [session_id],
            [chat_board, chat_turn, chat_status, chat_fen, 
             chat_history_moves, material_balance, legal_moves]
        ).then(
            lambda: ("System: Board has been reset", None),
            None,
            [msg, chatbot],
            queue=False
        )
        
        analyze_btn.click(
            analyze_current,
            [session_id],
            [chatbot, chat_board, chat_turn, chat_status, chat_fen, 
             chat_history_moves, material_balance, legal_moves]
        )
        
        clear_btn.click(
            lambda: None,
            None,
            chatbot,
            queue=False
        )
        
        # Help information
        with gr.Accordion("❓ User Guide", open=False):
            gr.Markdown("""
            ### How to Use AI Chat Mode
            
            **Basic Operations:**
            1. Describe your move in the input box, e.g., "I play e4"
            2. AI will automatically update the board and respond
            3. Continue describing opponent's moves: "Opponent e5"
            4. Ask questions anytime: "Who's winning?" or "Analyze the position"
            
            **Supported Commands:**
            - **Moves**: "I play [move]", "Opponent [move]"
            - **Analysis**: "Who's winning?", "Analyze position", "What's the best move?"
            - **Reset**: "New game", "Start over"
            
            **Move Notation:**
            - Pawns: e4, d5, exd5 (capture)
            - Knights: Nf3, Nc6
            - Bishops: Bb5, Bg4
            - Rooks: Re1
            - Queen: Qe2
            - King: O-O (castling kingside), O-O-O (castling queenside)
            
            **Tips:**
            - You can describe multiple moves at once, e.g., "I play e4, opponent e5, I play Nf3"
            - If unsure about move notation, just describe it naturally
            """)
    
    return {
        "session_id": session_id,
        "chatbot": chatbot,
        "msg": msg,
        "chat_board": chat_board,
        "chat_turn": chat_turn,
        "chat_status": chat_status,
        "chat_fen": chat_fen,
        "chat_history_moves": chat_history_moves
    }