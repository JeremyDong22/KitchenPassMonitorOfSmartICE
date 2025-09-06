#!/usr/bin/env python3
"""
Main entry point for Kitchen Pass Monitor
Starts the web server for camera monitoring interface
"""

import sys
import logging
from src.web_interface import run_server

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Main application entry point"""
    try:
        print("\n" + "="*60)
        print("🎥 Kitchen Pass Monitor - SmartICE")
        print("="*60)
        print("Starting camera monitoring system...")
        print("="*60 + "\n")
        
        # Run the web server
        run_server()
        
    except KeyboardInterrupt:
        print("\n\nShutting down gracefully...")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Application failed: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()