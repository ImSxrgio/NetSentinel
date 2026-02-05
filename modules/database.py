import json
import os

# Archivo .json
WHITELIST_FILE = "whitelist.json"

# Función para leer el archivo
def load_whitelist():
    #chequeamos si existe el archivo
    if not os.path.exists(WHITELIST_FILE):
        return [] # Si no hay archivo devolvemos lista vacia

    try:
        with open(WHITELIST_FILE, "r") as file:
            return json.load(file)
    
    except (json.JSONDecodeError, IOError):
        # Aqui intentamos abrir el archivo en modo lectura y si esta corrupto o vacío devolvemos lista vacía
        return[]
    

def save_whitelist(data_list):
    try:
        with open(WHITELIST_FILE, "w") as file:
            json.dump(data_list, file, indent=4)
    except Exception as e:
        print(f"[!] Error guardando la base de datos: {e}")

def add_device(mac, alias):
    # 1. Cargamos lo que hay
    current_list = load_whitelist()
    
    # 2. Evitar duplicados (Bucle for)
    for device in current_list:
        if device.get("mac") == mac:
            print(f"[!] La MAC {mac} ya existe en la Whitelist.")
            return # Cortamos la función, no seguimos

    # 3. Crear el nuevo objeto
    new_device = {
        "mac": mac,
        "alias": alias
    }
    
    # 4. Añadir y Guardar
    current_list.append(new_device)
    save_whitelist(current_list)
    print(f"[+] Dispositivo '{alias}' añadido correctamente.")

def get_known_macs():
# Función para obtener la MAC y poder comparar en el escaner
# Haremos un bucle for con dos vairbales

    full_list = load_whitelist()
    known_macs = []

    for device in full_list:
        known_macs.append(device["mac"].upper())

    return known_macs

def remove_device(mac_to_remove):
    # Cargamos primero la lista actual
    curren_list = load_whitelist()

    device_found = None

    # Buscamos el dispositivo en la lista
    for device in curren_list:
        # Comparamos las macs
        if device["mac"] == mac_to_remove:
            device_found = device
            break # Una vez encontrado dejamos de buscar
    
    # Lo borramos
    if device_found:
        curren_list.remove(device_found)
        save_whitelist(curren_list)

        print(f"[+] Dispositivo borrado correctamente")
    else:
        print(f"La MAC {mac_to_remove} no pertenece a la lista")
