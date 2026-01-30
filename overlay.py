"""
Black screen overlay for macOS.

Uses a subprocess to avoid threading conflicts between OpenCV and Cocoa.
"""

import subprocess
import sys
import os

from config import OVERLAY_DURATION, OVERLAY_MESSAGE

# Path to the overlay script
OVERLAY_SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_overlay_window.py")


def show_overlay(duration: float = None):
    """
    Show the black overlay for the specified duration.
    
    Spawns a subprocess to display the overlay, avoiding threading issues.
    
    Args:
        duration: Seconds to show overlay (uses config default if None)
    """
    if duration is None:
        duration = OVERLAY_DURATION
    
    # Run overlay in subprocess and wait for it to complete
    subprocess.run(
        [sys.executable, OVERLAY_SCRIPT, str(duration), OVERLAY_MESSAGE],
        check=False,
    )
