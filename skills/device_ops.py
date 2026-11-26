import os
import datetime
import subprocess
import comtypes
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import screen_brightness_control as sbc
from PIL import ImageGrab


def set_volume(level: int) -> str:
    """Sets the Windows master speaker volume to a percentage between 0 and 100."""
    level = max(0, min(100, int(level)))
    try:
        comtypes.CoInitialize()
        devices = AudioUtilities.GetSpeakers()
        if hasattr(devices, "EndpointVolume"):
            volume = devices.EndpointVolume
        else:
            raw_device = getattr(devices, "_dev", devices)
            interface = raw_device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
        volume.SetMasterVolumeLevelScalar(level / 100.0, None)
        return f"System volume set to {level} percent."
    except Exception as e:
        return f"Could not change volume: {e}"


def set_brightness(level: int) -> str:
    """Sets the laptop screen brightness to a percentage between 0 and 100."""
    level = max(0, min(100, int(level)))
    try:
        sbc.set_brightness(level)
        return f"Screen brightness set to {level} percent."
    except Exception as e:
        return f"Could not adjust brightness: {e}"


def take_screenshot() -> str:
    """Captures a screenshot of the current screen and saves it inside data/screenshots."""
    folder = os.path.join("data", "screenshots")
    os.makedirs(folder, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(folder, f"screenshot_{timestamp}.png")

    img = ImageGrab.grab()
    img.save(filepath)
    return f"Screenshot saved to {filepath}."


def read_clipboard() -> str:
    """Reads and returns the text currently copied to the Windows clipboard."""
    try:
        text = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command", "Get-Clipboard"],
            text=True,
        ).strip()
        if not text:
            return "Your clipboard is currently empty."
        # Trim very long copied blocks so FRIDAY doesn't read an entire essay aloud
        if len(text) > 500:
            return f"Clipboard starts with: {text[:500]}... (truncated)."
        return f"Clipboard contains: {text}"
    except Exception as e:
        return f"Could not read clipboard: {e}"


if __name__ == "__main__":
    print(get_weather_check := "Testing device skills...")
    print(read_clipboard())