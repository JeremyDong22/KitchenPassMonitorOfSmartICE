"""
Flask Web Application
Main web server for camera monitoring interface
"""

import os
import logging
from flask import Flask, render_template, Response, jsonify, send_file
from flask_cors import CORS
from datetime import datetime
import requests

from src.camera_integration import ONVIFClient, StreamCapture
from src.config import (
    CAMERA_IP, CAMERA_PORT, CAMERA_USERNAME, CAMERA_PASSWORD,
    RTSP_URL, WEB_SERVER_HOST, WEB_SERVER_PORT, WEB_SERVER_DEBUG,
    SNAPSHOT_DIRECTORY, SNAPSHOT_TIMEOUT
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, 
            template_folder='../../templates',
            static_folder='../../static')
CORS(app)

# Global instances
onvif_client: ONVIFClient = None
stream_capture: StreamCapture = None
camera_info = {'connected': False}


def initialize_camera():
    """Initialize camera connections"""
    global onvif_client, stream_capture, camera_info
    
    try:
        # Initialize ONVIF client
        onvif_client = ONVIFClient(CAMERA_IP, CAMERA_PORT, 
                                  CAMERA_USERNAME, CAMERA_PASSWORD)
        
        if onvif_client.connect():
            # Get camera information
            device_info = onvif_client.get_device_info()
            profiles = onvif_client.get_profiles()
            
            camera_info = {
                'connected': True,
                'ip': CAMERA_IP,
                'port': CAMERA_PORT,
                'model': device_info.get('model', 'Unknown'),
                'manufacturer': device_info.get('manufacturer', 'Unknown'),
                'firmware': device_info.get('firmware', 'Unknown'),
                'profiles': profiles
            }
            
            # Set video info from first profile
            if profiles:
                video_info = profiles[0].get('video', {})
                if video_info:
                    resolution = video_info.get('resolution', {})
                    camera_info['resolution'] = f"{resolution.get('width', 0)}x{resolution.get('height', 0)}"
                    camera_info['framerate'] = video_info.get('framerate', 0)
                    camera_info['encoding'] = video_info.get('encoding', 'Unknown')
            
            # Initialize stream capture
            stream_capture = StreamCapture(RTSP_URL)
            stream_capture.start()
            
            logger.info("Camera initialization successful")
            return True
            
    except Exception as e:
        logger.error(f"Failed to initialize camera: {e}")
        camera_info = {'connected': False, 'error': str(e)}
    
    return False


@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')


@app.route('/camera_info')
def get_camera_info():
    """Get camera information"""
    return jsonify(camera_info)


@app.route('/stream')
def stream():
    """Get current frame as image"""
    if stream_capture and stream_capture.is_running():
        frame = stream_capture.get_frame()
        if frame:
            return Response(frame, mimetype='image/jpeg')
    
    # Return empty response if no frame
    return Response(b'', mimetype='image/jpeg')


@app.route('/video_feed')
def video_feed():
    """Video streaming route using multipart/x-mixed-replace"""
    def generate():
        while True:
            if stream_capture and stream_capture.is_running():
                frame = stream_capture.get_frame()
                if frame:
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
            else:
                # Small delay if no frame available
                import time
                time.sleep(0.1)
    
    return Response(generate(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/snapshot')
def snapshot():
    """Take a snapshot from camera"""
    try:
        if not onvif_client:
            return jsonify({'success': False, 'error': 'Camera not connected'})
        
        # Get snapshot URI
        snapshot_uri = onvif_client.get_snapshot_uri()
        if not snapshot_uri:
            return jsonify({'success': False, 'error': 'Could not get snapshot URI'})
        
        # Download snapshot
        response = requests.get(snapshot_uri, 
                               auth=(CAMERA_USERNAME, CAMERA_PASSWORD),
                               timeout=SNAPSHOT_TIMEOUT)
        
        if response.status_code == 200:
            # Create snapshot directory if needed
            os.makedirs(SNAPSHOT_DIRECTORY, exist_ok=True)
            
            # Save snapshot with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'snapshot_{timestamp}.jpg'
            filepath = os.path.join(SNAPSHOT_DIRECTORY, filename)
            
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            logger.info(f"Snapshot saved: {filepath}")
            return jsonify({
                'success': True,
                'filename': filename,
                'path': filepath
            })
        else:
            return jsonify({
                'success': False,
                'error': f'HTTP {response.status_code}'
            })
            
    except Exception as e:
        logger.error(f"Snapshot failed: {e}")
        return jsonify({'success': False, 'error': str(e)})


@app.route('/download_snapshot/<filename>')
def download_snapshot(filename):
    """Download a snapshot file"""
    filepath = os.path.join(SNAPSHOT_DIRECTORY, filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    return "File not found", 404


def run_server():
    """Run the Flask server"""
    # Initialize camera on startup
    if initialize_camera():
        logger.info("Camera connected successfully")
    else:
        logger.warning("Camera connection failed - server will run in limited mode")
    
    # Start Flask server
    logger.info(f"Starting web server on {WEB_SERVER_HOST}:{WEB_SERVER_PORT}")
    app.run(host=WEB_SERVER_HOST, port=WEB_SERVER_PORT, debug=WEB_SERVER_DEBUG)


if __name__ == '__main__':
    run_server()