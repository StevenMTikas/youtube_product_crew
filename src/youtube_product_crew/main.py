#!/usr/bin/env python
import sys
import os
import warnings
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

from .crew import YoutubeProductCrew
from .gui import launch_gui

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")


def run():
    """
    Run the crew with default product.
    """
    product_name = 'Amazon Fire TV 65" Omni Mini-LED Series'
    inputs = {
        'product_name': product_name
    }

    try:
        result = YoutubeProductCrew(product_name=product_name).crew().kickoff(inputs=inputs)
        print("Crew execution completed successfully!")
        print("Check the 'output/' folder for generated files.")

    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")

def gui():
    """
    Launch the URL management GUI.
    Initializes databases and launches Gradio interface.
    """
    print("🚀 Starting YouTube Product Crew URL Manager...")
    
    # Initialize databases before launching GUI
    try:
        # Add parent directory to path to import setup
        setup_path = Path(__file__).parent.parent.parent
        sys.path.insert(0, str(setup_path))
        from setup import setup_databases
        
        print("🔧 Initializing databases...")
        setup_databases()
    except Exception as e:
        print(f"⚠️  Warning: Could not initialize databases: {e}")
        print("   Databases will be created on first use.")
    
    print("📱 Opening Gradio interface...")
    print("⏹️  Press Ctrl+C to stop the server")
    
    # Determine server settings based on environment
    # If PORT env var is set (e.g., on Render), bind to 0.0.0.0 for external access
    # Otherwise, bind to 127.0.0.1 for local development
    port = os.environ.get('PORT')
    if port:
        server_name = "0.0.0.0"
        server_port = int(port)
        print(f"🌐 External access mode (PORT={port})")
    else:
        server_name = "127.0.0.1"
        server_port = None  # Will use default 7860
        print("🏠 Local development mode")
    
    try:
        launch_gui(share=False, server_name=server_name, server_port=server_port)
    except KeyboardInterrupt:
        print("\n👋 Shutting down URL Manager...")
    except Exception as e:
        print(f"❌ Error starting GUI: {e}")
        sys.exit(1)
