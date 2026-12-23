"""
Gestión de la whitelist (lista de dispositivos de confianza).

Los dispositivos se guardan en un archivo JSON con este formato:
[
    {"mac": "AA:BB:CC:11:22:33", "alias": "Mi móvil"}
]
"""
import json
import os

# Carpeta del proyecto, calculada a partir de la ubicación de este archivo:
# __file__ es la ruta de database.py (NetSentinel/modules/database.py),
# así que subimos dos niveles con dirname() para llegar a NetSentinel/.
PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# La whitelist siempre se guarda en la carpeta del proyecto,
# se ejecute el programa desde donde se ejecute.
WHITELIST_FILE = os.path.join(PROJECT_FOLDER, "whitelist.json")


def load_whitelist():
    """Devuelve la lista de dispositivos guardados (lista vacía si no hay archivo)."""
    if not os.path.exists(WHITELIST_FILE):
        return []

    try:
        with open(WHITELIST_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        # Archivo vacío, dañado o sin permisos de lectura
        print(f"[!] No se pudo leer '{WHITELIST_FILE}' (archivo dañado o sin permisos). Se usará una lista vacía.")
        return []


def save_whitelist(devices):
    """Guarda la lista en el JSON. Devuelve True si se ha guardado bien."""
    try:
        with open(WHITELIST_FILE, "w", encoding="utf-8") as file:
            json.dump(devices, file, indent=4)
        return True
    except OSError as error:
        print(f"[!] Error guardando la base de datos: {error}")
        return False


def find_device(devices, mac):
    """Busca un dispositivo por su MAC sin distinguir mayúsculas. Devuelve el dispositivo o None."""
    for device in devices:
        if device.get("mac", "").upper() == mac.upper():
            return device
    return None


def add_device(mac, alias):
    """Añade un dispositivo a la whitelist si su MAC no estaba ya."""
    devices = load_whitelist()

    if find_device(devices, mac) is not None:
        print(f"[!] La MAC {mac} ya existe en la Whitelist.")
        return

    devices.append({"mac": mac.upper(), "alias": alias})

    if save_whitelist(devices):
        print(f"[+] Dispositivo '{alias}' añadido correctamente.")


def get_known_macs():
    """Devuelve las MAC de la whitelist en mayúsculas, para comparar en el escáner."""
    known_macs = []
    for device in load_whitelist():
        known_macs.append(device.get("mac", "").upper())
    return known_macs


def remove_device(mac):
    """Borra de la whitelist el dispositivo con esa MAC, si existe."""
    devices = load_whitelist()
    device = find_device(devices, mac)

    if device is None:
        print(f"[!] La MAC {mac} no pertenece a la lista.")
        return

    devices.remove(device)

    if save_whitelist(devices):
        print("[+] Dispositivo borrado correctamente.")
