# iCloud Calendar Automation (Python)

Script simple en Python para crear eventos en Apple Calendar (iCloud) usando CalDAV.

## Setup

1. Clona el repo  
git clone https://github.com/Nyanalol/Events_iCalendar.git  
cd Events_iCalendar  

2. Crea entorno virtual  
python -m venv .venv  
.\.venv\Scripts\activate  

3. Instala dependencias  
pip install caldav requests  

## Configuración

Copia el archivo de ejemplo:  
icloud_config_example.py → icloud_config.py  

Edita icloud_config.py con tus datos:  
- ICLOUD_EMAIL  
- ICLOUD_APP_PASSWORD  
- DEFAULT_CALENDAR_NAME  

IMPORTANTE: usa una app password de Apple, no tu contraseña normal.  
Se crea en https://appleid.apple.com  

## Uso

Edita event_input.py y define el evento.  
Ejecuta:  
python icloud_event.py  

## Campos principales

- title, start, end (obligatorios)  
- location, notes, all_day  
- repeat_freq, repeat_interval, repeat_byday  
- alarms (recordatorios en minutos antes)  

## Ver calendarios

Pon LIST_ONLY = True en icloud_config.py y ejecuta el script para ver nombres disponibles.

## Notas

- No subir icloud_config.py al repo  
- No usar "Recordatorios ⚠️", usar calendarios reales  
- Algunas reglas complejas de repetición no están soportadas directamente  
