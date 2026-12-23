"""
Escaneo de la red local mediante ARP.

Envía una petición ARP ("¿quién tiene esta IP?") a todos los equipos de la
red, recoge las respuestas y marca cada dispositivo como conocido o intruso
según la whitelist.
"""
import scapy.all as scapy
from mac_vendor_lookup import MacLookup
from rich.console import Console
from rich.table import Table

from modules import database

# Consola de rich para imprimir con colores
console = Console()
mac_lookup = MacLookup()

# Segundos que esperamos las respuestas ARP
ARP_TIMEOUT = 1


def get_vendor(mac_address):
    """Devuelve el fabricante de la MAC, o 'Desconocido' si no se encuentra."""
    try:
        return mac_lookup.lookup(mac_address)
    except Exception:
        # Falla si la MAC no está en la base de datos de fabricantes
        # o si no se pudo descargar esa base de datos
        return "Desconocido"


def send_arp_request(target_ip):
    """Envía la petición ARP a toda la red y devuelve la lista de respuestas."""
    # 1. La "carta": pregunta quién tiene la IP o el rango indicado
    arp_request = scapy.ARP(pdst=target_ip)

    # 2. El "sobre": dirección de broadcast, llega a todos los equipos de la red
    broadcast = scapy.Ether(dst="ff:ff:ff:ff:ff:ff")

    # 3. Metemos la carta en el sobre
    arp_request_broadcast = broadcast / arp_request

    # srp = Send & Receive Packets (en capa 2). [0] son las peticiones con respuesta.
    # verbose=False: para que Scapy no ensucie la pantalla con texto técnico
    return scapy.srp(arp_request_broadcast, timeout=ARP_TIMEOUT, verbose=False)[0]


def build_device(answer, known_macs):
    """Convierte una respuesta ARP en un diccionario con los datos del dispositivo."""
    # answer[1] es el paquete de respuesta: psrc es su IP y hwsrc su MAC
    ip_address = answer[1].psrc
    mac_address = answer[1].hwsrc

    if mac_address.upper() in known_macs:
        status = "[green]✔ Conocido[/green]"
    else:
        status = "[red]⚠ INTRUSO[/red]"

    return {
        "IP": ip_address,
        "MAC": mac_address,
        "Vendor": get_vendor(mac_address),
        "Status": status
    }


def scan_network(target_ip):
    """
    Recibe una IP o un rango de IP y devuelve una lista de diccionarios
    con los dispositivos encontrados.
    """
    console.print(f"[yellow][+] Escaneando la red: {target_ip}...[/yellow]\n")

    try:
        answered_list = send_arp_request(target_ip)
    except OSError as error:
        # Lo más habitual: no tener permisos de administrador
        console.print(f"[red][!] No se pudo enviar el escaneo: {error}[/red]")
        console.print("[red]    Ejecuta el programa como administrador (sudo en Linux, Npcap en Windows).[/red]")
        return []

    known_macs = database.get_known_macs()
    devices = []
    for answer in answered_list:
        devices.append(build_device(answer, known_macs))

    return devices


def print_result(devices):
    """Muestra los dispositivos en una tabla."""
    if len(devices) == 0:
        console.print("[yellow][!] No se ha encontrado ningún dispositivo.[/yellow]")
        return

    table = Table(title="Dispositivos detectados en la red: \n")

    table.add_column("IP Address", style="cyan", justify="center")
    table.add_column("MAC Address", style="magenta", justify="center")
    table.add_column("Estado", justify="center")
    table.add_column("Fabricante", justify="center")

    for device in devices:
        table.add_row(device["IP"], device["MAC"], device["Status"], device["Vendor"])

    console.print(table)


# Prueba rápida del módulo por separado (desde la carpeta del proyecto):
#   python -m modules.network_scan
if __name__ == "__main__":
    target = input("Introduce IP o rango a escanear: ")
    print_result(scan_network(target))
