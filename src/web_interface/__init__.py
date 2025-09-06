"""
Web Interface Module
Flask-based web application for camera monitoring
"""

from .app import app, run_server

__all__ = ['app', 'run_server']