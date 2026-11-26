import datetime
import subprocess
import urllib.parse
import webbrowser
import psutil


def get_system_status() -> dict:
    """Returns the laptop's current CPU usage, RAM usage, and battery percentage."""
    battery = psutil.sensors_battery()
    if battery:
        battery_info = f"{battery.percent}% ({'charging' if battery.power_plugged else 'on battery'})"
    else:
        battery_info = "No battery detected"

    return {
        "cpu_percent": psutil.cpu_percent(interval=0.5),
        "ram_percent": psutil.virtual_memory().percent,
        "battery": battery_info,
    }


def get_current_time() -> str:
    """Returns the current local date, day of the week, and time."""
    return datetime.datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")


def open_application(app_name: str) -> str:
    """
    Opens a desktop application or popular website on Windows.
    Supported apps: notepad, calculator, vscode, paint, explorer, terminal.
    Supported websites: youtube, github, google, gmail.
    """
    urls = {
        "youtube": "https://www.youtube.com",
        "github": "https://github.com",
        "google": "https://www.google.com",
        "gmail": "https://mail.google.com",
    }
    apps = {
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "vscode": "code",
        "paint": "mspaint.exe",
        "explorer": "explorer.exe",
        "terminal": "wt.exe",
    }

    key = app_name.lower().strip()
    if key in urls:
        webbrowser.open(urls[key])
        return f"Opened {key} in the browser."
    if key in apps:
        subprocess.Popen(apps[key], shell=True)
        return f"Launched {key}."

    return f"Could not find '{app_name}' in the configured apps or websites list."


def search_web(query: str) -> str:
    """Opens the default browser and runs a Google search for the given query."""
    encoded_query = urllib.parse.quote_plus(query)
    url = f"https://www.google.com/search?q={encoded_query}"
    webbrowser.open(url)
    return f"Opened Google search for '{query}'."


# Standalone test block
if __name__ == "__main__":
    print("Time:", get_current_time())
    print("System Status:", get_system_status())