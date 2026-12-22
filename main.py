"""
NetSentinel - Punto de entrada del programa.

Lee las opciones escritas en la terminal, comprueba que los datos sean
válidos (y si no lo son, los vuelve a pedir) y llama al módulo que
corresponde a cada opción.
"""
import argparse
import sys

from colorama import init, Fore, Style

from modules import database
from modules import network_scan
from modules import port_scanner

# Inicializar colores para que funcione bien en Windows/Linux
init()

# Caracteres permitidos en cada bloque de una dirección MAC (hexadecimal)
HEX_DIGITS = "0123456789abcdefABCDEF"


def show_banner():
    # La 'r' delante de las comillas significa "RAW string":
    # Python ignora las barras invertidas \ del dibujo.
    banner = r"""
    _   __     __  _____            __  _            __
   / | / /__  / /_/ ___/___  ____  / /_(_)___  ___  / /
  /  |/ / _ \/ __/\__ \/ _ \/ __ \/ __/ / __ \/ _ \/ /
 / /|  /  __/ /_ ___/ /  __/ / / / /_/ / / / /  __/ /
/_/ |_/\___/\__//____/\___/_/ /_/\__/_/_/ /_/\___/_/

    [ LOCAL NETWORK SHIELD - v1.0 ]
    """

    # Imprimimos en VERDE y luego reseteamos el color
    print(Fore.GREEN + banner + Style.RESET_ALL)
    print(Fore.CYAN + "      Creado por: @ImSxrgio" + Style.RESET_ALL)
    print("\n")


def print_error(message):
    """Muestra un mensaje de error en rojo."""
    print(Fore.RED + "[!] " + message + Style.RESET_ALL)


# ---------------------------------------------------------------------------
# Validación de datos
# ---------------------------------------------------------------------------

def is_valid_ip(ip_text):
    """Comprueba que el texto sea una IPv4: 4 números del 0 al 255 separados por puntos."""
    parts = ip_text.split(".")
    if len(parts) != 4:
        return False

    for part in parts:
        # isdecimal() asegura que solo hay dígitos (así int() no puede fallar)
        if not part.isdecimal():
            return False
        if int(part) > 255:
            return False

    return True


def is_valid_target(target_text):
    """Comprueba que el texto sea una IP (192.168.1.10) o un rango (192.168.1.0/24)."""
    if "/" not in target_text:
        return is_valid_ip(target_text)

    # Separamos la IP de la máscara: "192.168.1.0/24" -> "192.168.1.0" y "24"
    ip_part, mask_part = target_text.split("/", 1)
    if not mask_part.isdecimal():
        return False

    return is_valid_ip(ip_part) and int(mask_part) <= 32


def is_valid_mac(mac_text):
    """Comprueba que el texto sea una MAC: 6 bloques de 2 caracteres hexadecimales separados por ':'."""
    parts = mac_text.split(":")
    if len(parts) != 6:
        return False

    for part in parts:
        if len(part) != 2:
            return False
        for character in part:
            if character not in HEX_DIGITS:
                return False

    return True


# ---------------------------------------------------------------------------
# Pedir datos al usuario hasta que sean válidos
# ---------------------------------------------------------------------------

def ask_valid_target(target_text):
    """Devuelve una IP o rango válido. Si el recibido no lo es, lo vuelve a pedir."""
    target_text = target_text.strip()
    while not is_valid_target(target_text):
        print_error(f"Objetivo no válido: '{target_text}'. Ejemplos válidos: 192.168.1.10 o 192.168.1.0/24")
        target_text = input("Introduce la IP o el rango de nuevo: ").strip()
    return target_text


def ask_valid_ip(ip_text):
    """Devuelve una IP válida. Si la recibida no lo es, la vuelve a pedir."""
    ip_text = ip_text.strip()
    while not is_valid_ip(ip_text):
        print_error(f"IP no válida: '{ip_text}'. Ejemplo válido: 192.168.1.50")
        ip_text = input("Introduce la IP de nuevo: ").strip()
    return ip_text


def ask_valid_mac(mac_text):
    """Devuelve una MAC válida en mayúsculas. Si la recibida no lo es, la vuelve a pedir."""
    mac_text = mac_text.strip()
    while not is_valid_mac(mac_text):
        print_error(f"MAC no válida: '{mac_text}'. Ejemplo válido: AA:BB:CC:11:22:33")
        mac_text = input("Introduce la MAC de nuevo: ").strip()
    # Guardamos siempre en mayúsculas para poder comparar sin problemas
    return mac_text.upper()


def ask_alias():
    """Pide un nombre (alias) para el dispositivo hasta que no esté vacío."""
    alias = input(Fore.CYAN + "Asigna un nombre (Alias) a este dispositivo: " + Style.RESET_ALL).strip()
    while alias == "":
        print_error("El alias no puede estar vacío.")
        alias = input(Fore.CYAN + "Asigna un nombre (Alias) a este dispositivo: " + Style.RESET_ALL).strip()
    return alias


def ask_confirmation():
    """Pregunta s/n hasta recibir una respuesta válida. Devuelve True si la respuesta es 's'."""
    answer = input("¿Estás seguro? (s/n): ").strip().lower()
    while answer != "s" and answer != "n":
        print_error("Respuesta no válida. Escribe 's' para sí o 'n' para no.")
        answer = input("¿Estás seguro? (s/n): ").strip().lower()
    return answer == "s"


# ---------------------------------------------------------------------------
# Acciones de cada opción
# ---------------------------------------------------------------------------

def handle_scan(target_text):
    """Opción -s: escanea la red y muestra los dispositivos encontrados."""
    target = ask_valid_target(target_text)
    print(Fore.YELLOW + f"[+] Iniciando escaneo al objetivo: {target}\n" + Style.RESET_ALL)
    devices = network_scan.scan_network(target)
    network_scan.print_result(devices)


def handle_show_whitelist():
    """Opción -w: muestra los dispositivos de confianza."""
    print(Fore.YELLOW + "[+] Accediendo a la base de datos de la Whitelist...\n" + Style.RESET_ALL)
    devices = database.load_whitelist()

    if len(devices) == 0:
        print("[!] La whitelist está vacía. Añade dispositivos con: python main.py -a MAC")
        return

    for device in devices:
        print(f"- {device.get('alias', 'Sin alias')} ({device.get('mac', '?')})")


def handle_add(mac_text):
    """Opción -a: añade un dispositivo a la whitelist."""
    mac = ask_valid_mac(mac_text)
    print(Fore.CYAN + f"[?] Has pedido guardar la MAC: {mac}" + Style.RESET_ALL)

    # Avisamos antes de pedir el alias si la MAC ya estaba guardada
    if mac in database.get_known_macs():
        print(f"[!] La MAC {mac} ya existe en la Whitelist.")
        return

    # Pedimos el nombre por teclado para no complicar los argumentos
    alias = ask_alias()
    database.add_device(mac, alias)


def handle_remove(mac_text):
    """Opción -r: borra un dispositivo de la whitelist tras pedir confirmación."""
    mac = ask_valid_mac(mac_text)
    print(Fore.RED + f"[!] Solicitud de borrado: {mac}" + Style.RESET_ALL)

    if ask_confirmation():
        database.remove_device(mac)
    else:
        print("[!] Operación cancelada")


def handle_port_scan(ip_text):
    """Opción -p: escanea los puertos TCP de una IP."""
    ip = ask_valid_ip(ip_text)
    print(Fore.YELLOW + f"[+] Lanzando escáner de puertos contra: {ip}" + Style.RESET_ALL)
    port_scanner.scan_ports(ip)


def build_parser():
    """Crea el lector de argumentos con todas las opciones del programa."""
    parser = argparse.ArgumentParser(
        description="NetSentinel: escáner de red local con detección de intrusos.")

    parser.add_argument("-s", "--scan", metavar="TARGET",
                        help="Escanear una IP o rango (Ej: 192.168.1.0/24)")
    parser.add_argument("-w", "--whitelist", action="store_true",
                        help="Mostrar dispositivos seguros")
    parser.add_argument("-a", "--add", metavar="MAC",
                        help="Añadir un dispositivo a la whitelist (Ej: 00:11:22:33:44:55)")
    parser.add_argument("-r", "--remove", metavar="MAC",
                        help="Borrar un dispositivo de la whitelist (Ej: -r 00:11:22:33:44:55)")
    parser.add_argument("-p", "--portscan", metavar="IP",
                        help="Escanear puertos de una IP (Ej: -p 192.168.1.50)")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    show_banner()

    # Si el usuario no ha puesto NINGÚN argumento, mostramos la ayuda
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(1)

    # Se ejecuta solo la primera opción encontrada.
    # Usamos "is not None" para que un valor vacío (-s "") también se valide.
    if args.scan is not None:
        handle_scan(args.scan)
    elif args.whitelist:
        handle_show_whitelist()
    elif args.add is not None:
        handle_add(args.add)
    elif args.portscan is not None:
        handle_port_scan(args.portscan)
    elif args.remove is not None:
        handle_remove(args.remove)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        # Ctrl+C mientras se pide un dato: salimos sin mostrar el error de Python
        print("\n[!] Programa cancelado por el usuario.")
