"""Modern Streamlit frontend application entry point"""

import sys
import os

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

# Import and run the modern frontend
from app.frontend.main import main

if __name__ == "__main__":
    main()