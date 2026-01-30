# Stop Touching - Configuration

# Overlay settings
OVERLAY_DURATION = 4  # seconds to show black screen
OVERLAY_MESSAGE = "Stop touching your nose!"

# Detection settings
COOLDOWN_PERIOD = 5  # seconds to wait before triggering again
DETECTION_THRESHOLD = 0.045  # normalized distance (0-1) - lower = less sensitive, must be closer to trigger
FRAME_SKIP = 2  # process every Nth frame for better performance

# Camera settings
CAMERA_INDEX = 0  # default webcam
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
