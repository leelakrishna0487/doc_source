"""
CrawlMaster Financial Intelligence - Main Entry Point

This is the main Streamlit application entry point for the CrawlMaster system.
It provides complete contextual crawling and financial data extraction capabilities.
"""

import streamlit as st
from components.demo_interface import DemoInterface

# Configure Streamlit page
st.set_page_config(
    page_title="CrawlMaster Financial Intelligence",
    page_icon="🕷️",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """Main application entry point"""
    # Initialize system interface
    system = DemoInterface()
    
    # Render the system interface
    system.render()

if __name__ == "__main__":
    main()