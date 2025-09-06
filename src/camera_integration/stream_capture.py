"""
Stream Capture Module
Handles RTSP stream capture and frame processing
"""

import cv2
import time
import threading
import logging
from typing import Optional, Callable
from queue import Queue

logger = logging.getLogger(__name__)


class StreamCapture:
    """Captures and processes video stream from RTSP source"""
    
    def __init__(self, rtsp_url: str, buffer_size: int = 1):
        """
        Initialize stream capture
        
        Args:
            rtsp_url: RTSP stream URL
            buffer_size: OpenCV capture buffer size
        """
        self.rtsp_url = rtsp_url
        self.buffer_size = buffer_size
        self.capture_thread: Optional[threading.Thread] = None
        self.capture_running = False
        self.current_frame = None
        self.frame_lock = threading.Lock()
        self.frame_queue = Queue(maxsize=10)
        self.reconnect_delay = 1
        self.frame_callback: Optional[Callable] = None
        
    def start(self, frame_callback: Optional[Callable] = None) -> bool:
        """
        Start capturing frames from stream
        
        Args:
            frame_callback: Optional callback function for each frame
            
        Returns:
            True if capture started successfully
        """
        if self.capture_running:
            logger.warning("Capture already running")
            return False
        
        self.frame_callback = frame_callback
        self.capture_running = True
        self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.capture_thread.start()
        
        logger.info(f"Started capture from {self.rtsp_url}")
        return True
    
    def stop(self):
        """Stop capturing frames"""
        if self.capture_running:
            self.capture_running = False
            if self.capture_thread:
                self.capture_thread.join(timeout=5)
            logger.info("Stopped capture")
    
    def get_frame(self) -> Optional[bytes]:
        """
        Get the current frame as JPEG bytes
        
        Returns:
            JPEG encoded frame or None if no frame available
        """
        with self.frame_lock:
            return self.current_frame
    
    def _capture_loop(self):
        """Main capture loop running in separate thread"""
        cap = None
        consecutive_failures = 0
        max_failures = 10
        
        while self.capture_running:
            try:
                # Initialize capture if needed
                if cap is None:
                    logger.info(f"Connecting to stream: {self.rtsp_url}")
                    cap = cv2.VideoCapture(self.rtsp_url)
                    cap.set(cv2.CAP_PROP_BUFFERSIZE, self.buffer_size)
                    consecutive_failures = 0
                
                # Read frame
                ret, frame = cap.read()
                
                if ret:
                    # Successfully read frame
                    consecutive_failures = 0
                    
                    # Convert to JPEG
                    _, buffer = cv2.imencode('.jpg', frame, 
                                            [cv2.IMWRITE_JPEG_QUALITY, 85])
                    frame_bytes = buffer.tobytes()
                    
                    # Update current frame
                    with self.frame_lock:
                        self.current_frame = frame_bytes
                    
                    # Call callback if provided
                    if self.frame_callback:
                        self.frame_callback(frame)
                    
                    # Add to queue if anyone is listening
                    if not self.frame_queue.full():
                        self.frame_queue.put(frame_bytes)
                        
                else:
                    # Failed to read frame
                    consecutive_failures += 1
                    logger.warning(f"Failed to read frame (attempt {consecutive_failures}/{max_failures})")
                    
                    if consecutive_failures >= max_failures:
                        logger.error("Too many consecutive failures, reconnecting...")
                        if cap:
                            cap.release()
                        cap = None
                        time.sleep(self.reconnect_delay)
                        
            except Exception as e:
                logger.error(f"Error in capture loop: {e}")
                if cap:
                    cap.release()
                cap = None
                time.sleep(self.reconnect_delay)
        
        # Cleanup
        if cap:
            cap.release()
        logger.info("Capture loop ended")
    
    def is_running(self) -> bool:
        """Check if capture is running"""
        return self.capture_running