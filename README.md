# Kitchen Pass Monitor - SmartICE

ONVIF camera monitoring system with web interface for SmartICE kitchen surveillance.

## Features

- 🎥 **ONVIF Camera Integration**: Connect to any ONVIF-compliant IP camera
- 🌐 **Web Interface**: Real-time camera stream viewing in browser
- 📸 **Snapshot Capture**: Take and download snapshots on demand
- 🔄 **Auto-Reconnect**: Automatic stream reconnection on failure
- 📊 **Camera Information**: Display device info, resolution, and status

## Architecture

```
src/
├── camera_integration/    # ONVIF client and stream capture
├── config/               # Configuration management
└── web_interface/        # Flask web application
```

## Setup

### Prerequisites

- Python 3.8+
- ONVIF-compliant IP camera
- Network access to camera

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/KitchenPassMonitorOfSmartICE.git
cd KitchenPassMonitorOfSmartICE
```

2. Create virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment (optional):
```bash
cp .env.example .env
# Edit .env with your camera settings
```

## Usage

Start the monitoring server:
```bash
python main.py
```

Access the web interface:
```
http://localhost:8888
```

## Configuration

Default camera settings (can be overridden in `.env`):
- **IP**: 202.168.40.253
- **Port**: 8899
- **Username**: admin
- **Password**: admin

## Camera Information

- **Model**: IPC_GK7201V200_G3H_S38
- **Resolution**: 2304x1296
- **Stream Protocol**: RTSP
- **ONVIF Port**: 8899

## Technology Stack

- **Backend**: Python, Flask, ONVIF (zeep)
- **Computer Vision**: OpenCV
- **Frontend**: HTML5, JavaScript
- **Protocol**: ONVIF, RTSP

## License

MIT License

## Author

SmartICE Team