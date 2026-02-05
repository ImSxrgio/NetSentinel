import scapy.all as scapy
from mac_vendor_lookup import MacLookup
from modules import database
from rich.console import Console
from rich.table import Table

# Inicia la consola de rich para imprimir con colores
console = Console()
mac_lookup = MacLookup()


def get_vendor(mac_adress):
    # Funcion para obtener el fabricante de la MAC con la libreria mac_vendor_lookup
    try:
        return mac_lookup.lookup(mac_adress)
    except:
        return "[!] Desconocido"


def scan_network(target_ip):
    """
    La función recibira una ip o un rango de ip a escanear y devuelve una lista de diccionarios
    para los dispositvos encontrados
    """
    # 1. se crea la petición arp para pedir quien tiene la ip X
    arp_request = scapy.ARP(pdst=target_ip)

    # 2. creamos el destinatario de esta "carta" digamos la cual va a ser enviada a todos los que esten conectados
    # Esta es la dirección universal
    broadcast = scapy.Ether(dst="ff:ff:ff:ff:ff:ff")

    # 3. unimos ambas capas, metemos la carta en el sobre.
    arp_request_broadcast = broadcast / arp_request

    # Printeamos por consola la acción a realizar
    console.print(
        f"[yellow][+] Escaneando la red: {target_ip}...[/yellow]\n\n")

    # srp = Send & Receive Packets (en capa 2)
    # timeout=1: Esperamos 1 segundo por respuesta
    # verbose=False: Para que Scapy no ensucie la pantalla con texto técnico
    answered_list = scapy.srp(arp_request_broadcast,
                              timeout=1, verbose=False)[0]

    # procesamos la información
    devices_list = []

    known_macs = database.get_known_macs()

    for elements in answered_list:
     # Sacamos la ip y la Mac en variables y condicionamos que si está en known macs conocido, si no intuso
        ip_actual = elements[1].psrc
        mac_actual = elements[1].hwsrc

        if mac_actual.upper() in known_macs:
            estado = "[green]✔ Conocido[/green]"
        else:
            estado = "[red]⚠ INTRUSO[/red]"

        vendor = get_vendor(mac_actual)

        devices_dic = {
            "IP": ip_actual,
            "MAC": mac_actual,
            "Vendor": vendor,
            "Status": estado

        }
        devices_list.append(devices_dic)

    return devices_list


def print_result(results_list):
    # Función visual para pintar la tabla
    table = Table(title="Dispositivos detectados en la red: \n")

    table.add_column("IP Adress", style="cyan", justify="center")
    table.add_column("MAC Adress", style="magenta", justify="center")
    table.add_column("Estado", justify="center")
    table.add_column("Fabricante", justify="center")

    for device in results_list:
        table.add_row(device["IP"], device["MAC"],
                      device["Status"], device["Vendor"])
    console.print(table)


if __name__ == "__main__":
    target = input("Introduce IP o rango a escanear: ")
    scan_result = scan_network(target)
    print_result(scan_result)
