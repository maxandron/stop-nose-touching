# Stop Touching

> Vibe coded with [OpenCode](https://opencode.ai/)

A habit-breaking app that uses your webcam to detect when you touch your nose and interrupts your workflow with a black screen overlay.

Built with MediaPipe for real-time hand and face landmark detection.

## How It Works

1. Captures video from your webcam
2. Detects hand landmarks (21 points per hand) and face landmarks (468 points)
3. Calculates distance between fingertips and nose
4. When touching is detected, displays a fullscreen black overlay for a few seconds

## Requirements

- macOS (uses native Cocoa for the overlay)
- Python 3.9+
- Webcam

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/stop-touching.git
cd stop-touching

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the app (models download automatically on first run)
python main.py
```

On first run, macOS will prompt for camera permission - click Allow.

## Configuration

Edit `config.py` to customize behavior:

```python
# Overlay settings
OVERLAY_DURATION = 4      # seconds to show black screen
OVERLAY_MESSAGE = "Stop touching your nose!"

# Detection settings
COOLDOWN_PERIOD = 5       # seconds between triggers
DETECTION_THRESHOLD = 0.045  # lower = less sensitive (must be closer)

# Camera settings
CAMERA_INDEX = 0          # change if you have multiple cameras
```

### Sensitivity Tuning

| Threshold | Behavior |
|-----------|----------|
| 0.03 | Very strict - must almost touch nose |
| 0.045 | Default - balanced |
| 0.07 | Sensitive - may trigger on cheek |
| 0.10 | Very sensitive |

## Limitations

- **No true depth sensing**: Uses a single camera, so if your hand is in front of your nose (from the camera's perspective) but not touching, it may still trigger. The z-coordinate from MediaPipe is estimated, not true depth.
- **macOS only**: The overlay uses native Cocoa APIs. PRs welcome for Linux/Windows support.
- **Lighting**: Works best in good lighting conditions.

## Project Structure

```
stop-touching/
├── main.py              # Entry point, main loop
├── detector.py          # MediaPipe hand/face detection
├── overlay.py           # Overlay controller (spawns subprocess)
├── _overlay_window.py   # Standalone overlay window
├── config.py            # Configuration settings
├── requirements.txt     # Python dependencies
└── models/              # Downloaded automatically
    ├── hand_landmarker.task
    └── face_landmarker.task
```

## License

MIT License - see [LICENSE](LICENSE) for details.

## Acknowledgments

- [MediaPipe](https://github.com/google-ai-edge/mediapipe) for the ML models
- Built to break bad habits through negative reinforcement
