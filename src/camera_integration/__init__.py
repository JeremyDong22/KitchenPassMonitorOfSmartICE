"""
Camera Integration Module
Provides ONVIF client and stream capture functionality
"""

from .onvif_client import ONVIFClient
from .stream_capture import StreamCapture

__all__ = ['ONVIFClient', 'StreamCapture']