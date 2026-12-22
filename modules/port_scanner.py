"""
Escáner de puertos TCP sencillo.

Intenta conectarse a cada puerto, uno detrás de otro: si la conexión se
completa, el puerto está abierto. Se puede detener en cualquier momento
con Ctrl+C y se muestran los puertos encontrados hasta ese momento.
"""
import socket

from rich.console import Console

console = Console()

# Rango de puertos a escanear (todos los puertos TCP posibles)
FIRST_PORT = 1
LAST_PORT = 65535

# Segundos que esperamos a cada puerto antes de darlo por cerrado
CONNECTION_TIMEOUT = 0.05


def is_port_open(target_ip, port):
    """Devuelve True si el puerto acepta conexiones TCP."""
    # "with" cierra el socket automáticamente al terminar
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(CONNECTION_TIMEOUT)
        # connect_ex devuelve 0 si conecta y un código de error si no
        result = sock.connect_ex((target_ip, port))
    return result == 0


def scan_ports(target_ip):
    """Escanea todos los puertos de la IP y muestra los que están abiertos."""
    console.print(f"\n[yellow][+] Iniciando escaneo de puertos en: {target_ip}...[/yellow]")
    console.print("[yellow]    (Pulsa Ctrl+C para detenerlo)[/yellow]")

    open_ports = []

    try:
        # LAST_PORT + 1 porque range() no incluye el último número
        for port in range(FIRST_PORT, LAST_PORT + 1):
            if is_port_open(target_ip, port):
                console.print(f"[green][+] Puerto {port} ABIERTO[/green]")
                open_ports.append(port)
    except KeyboardInterrupt:
        console.print("\n[red][!] Escaneo interrumpido por el usuario.[/red]")

    console.print(
        f"\n[bold cyan]Escaneo finalizado. Puertos abiertos encontrados: {len(open_ports)}[/bold cyan]")
