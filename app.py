"""
Hybrid Chess Analyzer - Main Application Entry Point (Gemini Version)
"""

import os
import gradio as gr
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import UI modules
from ui.fen_tab import create_fen_tab
from ui.chat_tab import create_chat_tab


def create_app():
    """
    Create Gradio application
    """
    with gr.Blocks(
        title="Hybrid Chess Analyzer",
        theme=gr.themes.Soft(),
        css="""
        .gradio-container {
            max-width: 1200px !important;
            margin: auto !important;
        }
        footer {
            display: none !important;
        }
        """
    ) as demo:
        
        # Title
        gr.Markdown("""
        # ♟️ Hybrid Chess Analyzer
        ### Chess AI Analysis System - Stockfish + Google Gemini
        
        Welcome to the Hybrid Chess Analysis System! This system provides two analysis modes:
        - **FEN Analysis Mode**: Input FEN format board position to get engine analysis
        - **AI Dialogue Mode**: Play and analyze through natural language conversation
        """)
        
        # Display configuration information
        with gr.Row():
            with gr.Column():
                api_status = "✅ Configured" if os.getenv("GEMINI_API_KEY") else "❌ Not configured"
                gr.Markdown(f"**Gemini API**: {api_status}")
            
            with gr.Column():
                engine_path = os.getenv("STOCKFISH_PATH", "./engines/stockfish/stockfish-windows-x86-64-avx2.exe")
                engine_exists = os.path.exists(engine_path)
                engine_status = "✅ Found" if engine_exists else "❌ Not found"
                gr.Markdown(f"**Stockfish Engine**: {engine_status}")
        
        # Create tabs
        with gr.Tabs():
            create_fen_tab()      # FEN analysis tab
            create_chat_tab()     # Dialogue mode tab
        
        # Footer
        gr.Markdown("---")
        gr.Markdown("""
        <div style="text-align: center; color: #64748b; padding: 20px;">
            Powered by Stockfish 16 + Google Gemini · 
            <a href=" " target="_blank">GitHub</a>
        </div>
        """)
    
    return demo


if __name__ == "__main__":
    print("=" * 50)
    print("♟️ Hybrid Chess Analyzer (Gemini Version) Starting...")
    print("=" * 50)
    
    print("\n📋 Configuration Check:")
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        masked_key = api_key[:8] + "..." + api_key[-4:] if len(api_key) > 12 else "***"
        print(f"   - Gemini API Key: ✅ Configured ({masked_key})")
    else:
        print(f"   - Gemini API Key: ❌ Not configured")
    
    engine_path = os.getenv("STOCKFISH_PATH", "./engines/stockfish/stockfish-windows-x86-64-avx2.exe")
    if os.path.exists(engine_path):
        print(f"   - Stockfish Path: ✅ {engine_path}")
    else:
        print(f"   - Stockfish Path: ❌ {engine_path}")
    
    print("\n🌐 Access Address: http://127.0.0.1:7860")
    print("=" * 50)
    
    demo = create_app()
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        debug=True
    )