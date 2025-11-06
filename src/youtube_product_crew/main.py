#!/usr/bin/env python
import sys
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
    """
    print("🚀 Starting YouTube Product Crew URL Manager...")
    print("📱 Opening Gradio interface...")
    print("🔍 Finding available port...")
    print("⏹️  Press Ctrl+C to stop the server")
    
    try:
        launch_gui(share=False, server_name="127.0.0.1")
    except KeyboardInterrupt:
        print("\n👋 Shutting down URL Manager...")
    except Exception as e:
        print(f"❌ Error starting GUI: {e}")
        sys.exit(1)
