import socket
from rich.console import Console

console = Console()


def scan_ports(target_ip):

    console.print(
        f"\n[yellow][+] Iniciando escaneo de puertos en: {target_ip}..[/yellow]")

    open_ports = []

    try:
        for puerto in range(1, 65535):
            # Creamos socket y le seteamos tiemout
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.05)

            # Intentamos conectar
            result = sock.connect_ex((target_ip, puerto))

            if result == 0:
                console.print(f"[green][+] Puerto {puerto} ABIERTO[/green]")
                open_ports.append(puerto)

            sock.close()

    except KeyboardInterrupt:
        console.print(f"\n[red][!] Escaneo interrumpido por usuario.[/red]")
        return

    console.print(
        f"\n[bold cyan] Escaneo finalizado. Puertos abiertos encontrados: {len(open_ports)}[/bold cyan]")
