"""
Camera configuration settings
Centralizes all camera-related configuration parameters
"""

import os

# Camera connection settings
CAMERA_IP = os.getenv('CAMERA_IP', '202.168.40.253')
CAMERA_PORT = int(os.getenv('CAMERA_PORT', 8899))
CAMERA_USERNAME = os.getenv('CAMERA_USERNAME', 'admin')
CAMERA_PASSWORD = os.getenv('CAMERA_PASSWORD', 'admin')

# RTSP stream settings
RTSP_PORT = 554
RTSP_URL_TEMPLATE = "rtsp://{ip}:{port}/user={username}_password={password}_channel=0_stream=0&onvif=0.sdp?real_stream"
RTSP_URL = RTSP_URL_TEMPLATE.format(
    ip=CAMERA_IP,
    port=RTSP_PORT,
    username=CAMERA_USERNAME,
    password='tlJwpbo6'  # Encoded password from camera
)

# Stream settings
STREAM_BUFFER_SIZE = 1
STREAM_JPEG_QUALITY = 85
STREAM_RECONNECT_DELAY = 1  # seconds

# Snapshot settings
SNAPSHOT_TIMEOUT = 5  # seconds
SNAPSHOT_DIRECTORY = 'static/snapshots'

# Web server settings
WEB_SERVER_HOST = '0.0.0.0'
WEB_SERVER_PORT = int(os.getenv('WEB_SERVER_PORT', 8888))
WEB_SERVER_DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'