"""
ONVIF Camera Client
Handles all ONVIF protocol communications with the camera
"""

import os
import logging
from typing import Optional, Dict, List, Any
from onvif import ONVIFCamera

# Disable proxy for camera connections
os.environ.update({
    'http_proxy': '',
    'https_proxy': '',
    'no_proxy': '*'
})

logger = logging.getLogger(__name__)


class ONVIFClient:
    """ONVIF camera client for device management and media operations"""
    
    def __init__(self, ip: str, port: int, username: str, password: str):
        """
        Initialize ONVIF client
        
        Args:
            ip: Camera IP address
            port: ONVIF port
            username: Camera username
            password: Camera password
        """
        self.ip = ip
        self.port = port
        self.username = username
        self.password = password
        self.camera: Optional[ONVIFCamera] = None
        self.media_service = None
        self.device_info: Dict[str, Any] = {}
        
    def connect(self) -> bool:
        """
        Establish connection to ONVIF camera
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            logger.info(f"Connecting to ONVIF camera at {self.ip}:{self.port}")
            self.camera = ONVIFCamera(self.ip, self.port, self.username, self.password)
            self.media_service = self.camera.create_media_service()
            
            # Get and store device information
            info = self.camera.devicemgmt.GetDeviceInformation()
            self.device_info = {
                'manufacturer': info.Manufacturer,
                'model': info.Model,
                'firmware': info.FirmwareVersion,
                'serial': info.SerialNumber,
                'hardware_id': info.HardwareId
            }
            
            logger.info(f"Successfully connected to {self.device_info['model']}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to camera: {e}")
            return False
    
    def get_device_info(self) -> Dict[str, Any]:
        """Get device information"""
        return self.device_info
    
    def get_profiles(self) -> List[Dict[str, Any]]:
        """
        Get media profiles from camera
        
        Returns:
            List of profile information dictionaries
        """
        if not self.media_service:
            logger.error("Media service not initialized")
            return []
        
        try:
            profiles = self.media_service.GetProfiles()
            profile_list = []
            
            for profile in profiles:
                profile_info = {
                    'name': profile.Name,
                    'token': profile.token
                }
                
                if hasattr(profile, 'VideoEncoderConfiguration'):
                    vec = profile.VideoEncoderConfiguration
                    profile_info['video'] = {
                        'encoding': vec.Encoding,
                        'resolution': None,
                        'framerate': None,
                        'bitrate': None
                    }
                    
                    if hasattr(vec, 'Resolution'):
                        profile_info['video']['resolution'] = {
                            'width': vec.Resolution.Width,
                            'height': vec.Resolution.Height
                        }
                    
                    if hasattr(vec, 'RateControl'):
                        profile_info['video']['framerate'] = vec.RateControl.FrameRateLimit
                        profile_info['video']['bitrate'] = vec.RateControl.BitrateLimit
                
                profile_list.append(profile_info)
            
            return profile_list
            
        except Exception as e:
            logger.error(f"Failed to get profiles: {e}")
            return []
    
    def get_stream_uri(self, profile_token: Optional[str] = None) -> Optional[str]:
        """
        Get RTSP stream URI for a profile
        
        Args:
            profile_token: Profile token (uses first profile if None)
            
        Returns:
            RTSP stream URI or None if failed
        """
        if not self.media_service:
            logger.error("Media service not initialized")
            return None
        
        try:
            profiles = self.media_service.GetProfiles()
            if not profiles:
                logger.error("No media profiles found")
                return None
            
            # Use first profile if token not specified
            if not profile_token:
                profile_token = profiles[0].token
            
            # Create stream URI request
            obj = self.media_service.create_type('GetStreamUri')
            obj.ProfileToken = profile_token
            obj.StreamSetup = {
                'Stream': 'RTP-Unicast',
                'Transport': {'Protocol': 'RTSP'}
            }
            
            stream_uri = self.media_service.GetStreamUri(obj)
            return stream_uri.Uri
            
        except Exception as e:
            logger.error(f"Failed to get stream URI: {e}")
            return None
    
    def get_snapshot_uri(self, profile_token: Optional[str] = None) -> Optional[str]:
        """
        Get snapshot URI for a profile
        
        Args:
            profile_token: Profile token (uses first profile if None)
            
        Returns:
            Snapshot URI or None if failed
        """
        if not self.media_service:
            logger.error("Media service not initialized")
            return None
        
        try:
            profiles = self.media_service.GetProfiles()
            if not profiles:
                logger.error("No media profiles found")
                return None
            
            # Use first profile if token not specified
            if not profile_token:
                profile_token = profiles[0].token
            
            # Create snapshot URI request
            obj = self.media_service.create_type('GetSnapshotUri')
            obj.ProfileToken = profile_token
            
            snapshot_uri = self.media_service.GetSnapshotUri(obj)
            return snapshot_uri.Uri
            
        except Exception as e:
            logger.error(f"Failed to get snapshot URI: {e}")
            return None
    
    def disconnect(self):
        """Disconnect from camera"""
        self.camera = None
        self.media_service = None
        logger.info("Disconnected from camera")