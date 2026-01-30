#!/usr/bin/env python3
"""
Standalone overlay window script.

This runs as a separate process to avoid threading conflicts.
Usage: python _overlay_window.py <duration_seconds> <message>
"""

import sys
import time

from AppKit import (
    NSApplication,
    NSWindow,
    NSView,
    NSColor,
    NSFont,
    NSScreen,
    NSApplicationActivationPolicyAccessory,
    NSAttributedString,
    NSFontAttributeName,
    NSForegroundColorAttributeName,
    NSBezierPath,
)
from Quartz import CGShieldingWindowLevel
import objc


class OverlayView(NSView):
    """Custom view that draws black background with centered text."""

    message = "Stop touching your nose!"

    def drawRect_(self, rect):
        # Fill with black
        NSColor.blackColor().setFill()
        NSBezierPath.fillRect_(rect)

        # Draw centered text
        font = NSFont.boldSystemFontOfSize_(48)
        attrs = {
            NSFontAttributeName: font,
            NSForegroundColorAttributeName: NSColor.whiteColor(),
        }
        attr_string = NSAttributedString.alloc().initWithString_attributes_(
            self.message, attrs
        )
        text_size = attr_string.size()

        x = (rect.size.width - text_size.width) / 2
        y = (rect.size.height - text_size.height) / 2

        attr_string.drawAtPoint_((x, y))


def show_overlay(duration: float, message: str):
    """Show fullscreen black overlay with message for duration seconds."""
    # Initialize app
    app = NSApplication.sharedApplication()
    app.setActivationPolicy_(NSApplicationActivationPolicyAccessory)

    # Get screen dimensions
    screen = NSScreen.mainScreen()
    frame = screen.frame()

    # Create window
    window = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
        frame,
        0,  # NSBorderlessWindowMask
        2,  # NSBackingStoreBuffered
        False,
    )

    # Configure window
    window.setLevel_(CGShieldingWindowLevel())
    window.setOpaque_(True)
    window.setBackgroundColor_(NSColor.blackColor())
    window.setIgnoresMouseEvents_(True)  # Let events pass through
    window.setCollectionBehavior_(1 << 0)  # Can join all spaces

    # Create content view
    content_view = OverlayView.alloc().initWithFrame_(frame)
    content_view.message = message
    window.setContentView_(content_view)

    # Show window
    window.makeKeyAndOrderFront_(None)
    app.activateIgnoringOtherApps_(True)

    # Wait for duration
    start_time = time.time()
    while time.time() - start_time < duration:
        # Process events briefly to keep window responsive
        event = app.nextEventMatchingMask_untilDate_inMode_dequeue_(
            0xFFFFFFFF,
            None,
            "kCFRunLoopDefaultMode",
            True,
        )
        if event:
            app.sendEvent_(event)
        time.sleep(0.05)

    # Close window
    window.orderOut_(None)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python _overlay_window.py <duration> <message>")
        sys.exit(1)

    duration = float(sys.argv[1])
    message = sys.argv[2]
    show_overlay(duration, message)
