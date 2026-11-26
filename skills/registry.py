
from skills.system_ops import (
    get_system_status,
    get_current_time,
    open_application,
    search_web,
)
from skills.weather_ops import get_weather
from skills.device_ops import (
    set_volume,
    set_brightness,
    take_screenshot,
    read_clipboard,
)

AVAILABLE_TOOLS = [
    get_system_status,
    get_current_time,
    open_application,
    search_web,
    get_weather,
    set_volume,
    set_brightness,
    take_screenshot,
    read_clipboard,
]