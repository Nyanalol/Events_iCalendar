from datetime import datetime
from zoneinfo import ZoneInfo


MADRID = ZoneInfo("Europe/Madrid")

EVENT = {
    "title": "Cortarme el pelo",
    "start": datetime(2026, 4, 21, 10, 0, tzinfo=MADRID),
    "end": datetime(2026, 4, 21, 11, 0, tzinfo=MADRID),

    "location": "",
    "notes": "Pedir degradado",
    "all_day": False,

    "repeat_freq": "WEEKLY",
    "repeat_interval": 10,
    "repeat_count": None,
    "repeat_until": None,
    "repeat_byday": ["TU"],

    "categories": [],
    "url": "",
    "status": "CONFIRMED",
    "transparency": "OPAQUE",

    "alarms": [
        {
            "action": "DISPLAY",
            "trigger_minutes_before": 10,
            "description": "Cortarme el pelo en 10 minutos",
        },
        {
            "action": "DISPLAY",
            "trigger_minutes_before": 20,
            "description": "Cortarme el pelo en 20 minutos",
        },
    ],
}