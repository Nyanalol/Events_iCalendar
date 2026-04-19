from datetime import datetime, timezone
import uuid
import caldav

from icloud_config import (
    ICLOUD_EMAIL,
    ICLOUD_APP_PASSWORD,
    CALDAV_URL,
    DEFAULT_CALENDAR_NAME,
    LIST_ONLY,
)

from event_input import EVENT


def clean_text(value):
    if value is None:
        return ""
    text = str(value)
    text = text.replace("\\", "\\\\")
    text = text.replace("\n", "\\n")
    text = text.replace(",", "\\,")
    text = text.replace(";", "\\;")
    return text


def format_dt_utc(dt_value):
    return dt_value.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def format_date_only(dt_value):
    return dt_value.strftime("%Y%m%d")


def build_trigger_from_minutes(minutes_before):
    if minutes_before is None:
        raise ValueError("trigger_minutes_before no puede ser None")

    minutes_before = int(minutes_before)

    hours = minutes_before // 60
    minutes = minutes_before % 60

    if hours and minutes:
        return f"-PT{hours}H{minutes}M"
    if hours:
        return f"-PT{hours}H"
    return f"-PT{minutes}M"


def build_valarms(event_data):
    alarms = event_data.get("alarms") or []
    lines = []

    for alarm in alarms:
        action = clean_text(alarm.get("action", "DISPLAY"))
        description = clean_text(alarm.get("description", "Recordatorio"))
        trigger_minutes_before = alarm.get("trigger_minutes_before")

        if action != "DISPLAY":
            raise ValueError("Solo se soporta action = DISPLAY")

        trigger = build_trigger_from_minutes(trigger_minutes_before)

        lines.extend([
            "BEGIN:VALARM",
            f"ACTION:{action}",
            f"DESCRIPTION:{description}",
            f"TRIGGER:{trigger}",
            "END:VALARM",
        ])

    return lines


def build_rrule(event_data):
    freq = event_data.get("repeat_freq")
    if not freq:
        return ""

    parts = [f"FREQ={freq}"]

    interval = event_data.get("repeat_interval", 1)
    if interval and interval != 1:
        parts.append(f"INTERVAL={interval}")

    repeat_count = event_data.get("repeat_count")
    if repeat_count:
        parts.append(f"COUNT={repeat_count}")

    repeat_until = event_data.get("repeat_until")
    if repeat_until:
        if isinstance(repeat_until, datetime):
            parts.append(f"UNTIL={format_dt_utc(repeat_until)}")
        else:
            raise ValueError("repeat_until debe ser datetime o None")

    repeat_byday = event_data.get("repeat_byday")
    if repeat_byday:
        parts.append(f"BYDAY={','.join(repeat_byday)}")

    return "RRULE:" + ";".join(parts)


def build_ics(event_data):
    uid_value = str(uuid.uuid4())
    now_utc = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    title = clean_text(event_data["title"])
    location = clean_text(event_data.get("location", ""))
    notes = clean_text(event_data.get("notes", ""))
    url_value = clean_text(event_data.get("url", ""))
    status = clean_text(event_data.get("status", "CONFIRMED"))
    transparency = clean_text(event_data.get("transparency", "OPAQUE"))
    categories = event_data.get("categories") or []
    all_day = bool(event_data.get("all_day", False))

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:Python iCloud Calendar",
        "BEGIN:VEVENT",
        f"UID:{uid_value}",
        f"DTSTAMP:{now_utc}",
        f"SUMMARY:{title}",
        f"STATUS:{status}",
        f"TRANSP:{transparency}",
    ]

    if all_day:
        lines.append(f"DTSTART;VALUE=DATE:{format_date_only(event_data['start'])}")
        lines.append(f"DTEND;VALUE=DATE:{format_date_only(event_data['end'])}")
    else:
        lines.append(f"DTSTART:{format_dt_utc(event_data['start'])}")
        lines.append(f"DTEND:{format_dt_utc(event_data['end'])}")

    if location:
        lines.append(f"LOCATION:{location}")

    if notes:
        lines.append(f"DESCRIPTION:{notes}")

    if categories:
        cat_text = ",".join(clean_text(x) for x in categories)
        lines.append(f"CATEGORIES:{cat_text}")

    if url_value:
        lines.append(f"URL:{url_value}")

    rrule_line = build_rrule(event_data)
    if rrule_line:
        lines.append(rrule_line)

    lines.extend(build_valarms(event_data))

    lines.extend([
        "END:VEVENT",
        "END:VCALENDAR",
        "",
    ])

    return "\r\n".join(lines)


def get_calendar_display_name(calendar_obj):
    try:
        return calendar_obj.get_display_name()
    except Exception:
        return "Sin nombre"


def connect_client():
    clean_password = ICLOUD_APP_PASSWORD.replace(" ", "").replace("-", "")

    return caldav.DAVClient(
        url=CALDAV_URL,
        username=ICLOUD_EMAIL,
        password=clean_password,
    )


def list_calendars(principal):
    calendars = principal.calendars()

    if not calendars:
        raise Exception("No se encontraron calendarios en iCloud")

    print("Calendarios encontrados:")
    for index, cal in enumerate(calendars, start=1):
        print(f"{index}. {get_calendar_display_name(cal)}")

    return calendars


def find_calendar_by_name(calendars, target_name):
    normalized_target = target_name.strip().lower()

    for cal in calendars:
        current_name = get_calendar_display_name(cal).strip().lower()
        if current_name == normalized_target:
            return cal

    return None


def validate_event(event_data):
    required_fields = ["title", "start", "end"]

    for field_name in required_fields:
        if field_name not in event_data or event_data[field_name] in (None, ""):
            raise ValueError(f"Falta el campo obligatorio: {field_name}")

    if not isinstance(event_data["start"], datetime):
        raise ValueError("start debe ser datetime")

    if not isinstance(event_data["end"], datetime):
        raise ValueError("end debe ser datetime")

    if event_data["end"] <= event_data["start"]:
        raise ValueError("end debe ser posterior a start")

    repeat_freq = event_data.get("repeat_freq")
    valid_freqs = {None, "DAILY", "WEEKLY", "MONTHLY", "YEARLY"}
    if repeat_freq not in valid_freqs:
        raise ValueError("repeat_freq debe ser None, DAILY, WEEKLY, MONTHLY o YEARLY")

    status = event_data.get("status", "CONFIRMED")
    valid_status = {"CONFIRMED", "TENTATIVE", "CANCELLED"}
    if status not in valid_status:
        raise ValueError("status debe ser CONFIRMED, TENTATIVE o CANCELLED")

    transparency = event_data.get("transparency", "OPAQUE")
    valid_transparency = {"OPAQUE", "TRANSPARENT"}
    if transparency not in valid_transparency:
        raise ValueError("transparency debe ser OPAQUE o TRANSPARENT")

    alarms = event_data.get("alarms") or []
    for alarm in alarms:
        if "trigger_minutes_before" not in alarm:
            raise ValueError("Cada alarma debe incluir trigger_minutes_before")


def create_event():
    validate_event(EVENT)

    client = connect_client()
    principal = client.principal()
    calendars = list_calendars(principal)

    if LIST_ONLY:
        print("")
        print("LIST_ONLY está en True, no se crea ningún evento")
        return

    calendar_name = EVENT.get("calendar_name") or DEFAULT_CALENDAR_NAME
    calendar = find_calendar_by_name(calendars, calendar_name)

    if calendar is None:
        raise Exception(
            f"No se encontró el calendario '{calendar_name}'. "
            "Revisa el nombre exacto."
        )

    ics_data = build_ics(EVENT)
    saved_event = calendar.save_event(ics_data)

    print("")
    print("Evento creado correctamente")
    print(f"Título: {EVENT['title']}")
    print(f"Calendario: {get_calendar_display_name(calendar)}")
    print(f"URL: {saved_event.url}")


if __name__ == "__main__":
    create_event()