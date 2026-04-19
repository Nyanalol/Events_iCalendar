"""
Ejemplo de configuración para conectar con iCloud Calendar.

1. Copia este archivo y renómbralo a:
   icloud_config.py

2. Rellena tus credenciales reales.

⚠️ IMPORTANTE:
No subas nunca icloud_config.py al repositorio.
"""


# =========================
# CUENTA ICLOUD
# =========================
ICLOUD_EMAIL = "tu_email@icloud.com"

# Contraseña específica de app (NO tu contraseña normal de Apple)
# Se genera en:
# https://appleid.apple.com/account/manage
ICLOUD_APP_PASSWORD = "tu_app_password"


# =========================
# CONFIGURACIÓN CALDAV
# =========================
CALDAV_URL = "https://caldav.icloud.com/"


# =========================
# CALENDARIO POR DEFECTO
# =========================
# Nombre exacto del calendario donde se crearán los eventos
# Ejemplo: "Trabajo", "Personal", "Casa"
DEFAULT_CALENDAR_NAME = "Tu calendario"


# =========================
# MODO DEBUG
# =========================
# True → lista calendarios y no crea eventos
# False → crea eventos normalmente
LIST_ONLY = False