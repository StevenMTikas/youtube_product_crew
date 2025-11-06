"""
Crew runner module for executing YouTube Product Crew with specific products.
"""
import sys
import os
import io
import locale
import platform
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


def setup_unicode_handling():
    """Setup Unicode handling for Windows and other platforms."""
    # Windows-specific Unicode handling
    if platform.system() == 'Windows':
        try:
            import subprocess
            # Set console code page to UTF-8
            subprocess.run(['chcp', '65001'], shell=True, capture_output=True)
        except:
            pass

    # Set UTF-8 encoding for stdout and stderr
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

    # Set locale to UTF-8
    try:
        locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')
    except:
        try:
            locale.setlocale(locale.LC_ALL, 'C.UTF-8')
        except:
            pass


def run_crew_for_product(product_name: str) -> dict:
    """
    Run the YouTube Product Crew for a specific product.
    
    Args:
        product_name: Name of the product to generate content for
        
    Returns:
        Dictionary with success status and message
    """
    setup_unicode_handling()
    
    from .crew import YoutubeProductCrew
    
    inputs = {
        'product_name': product_name
    }
    
    try:
        print("Starting Product Crew execution...")
        print("Generating research reports...")
        print("Writing YouTube script...")
        print("Creating SEO content...")
        print("Saving output files...")

        result = YoutubeProductCrew(product_name=product_name).crew().kickoff(inputs=inputs)
        
        print("Product Crew execution completed!")
        print("All output files have been generated in the 'output/' folder")
        
        return {
            'success': True,
            'message': 'Crew execution completed successfully'
        }
        
    except Exception as e:
        error_msg = str(e)
        # Clean up error message
        import re
        error_msg = re.sub(r'[^\x20-\x7E]', '', error_msg)
        print(f"Error during crew execution: {error_msg}")
        
        return {
            'success': False,
            'message': f"An error occurred while running the crew: {error_msg}"
        }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python crew_runner.py <product_name>")
        sys.exit(1)
    
    product_name = sys.argv[1]
    result = run_crew_for_product(product_name)
    
    if not result['success']:
        sys.exit(1)

