"""
Escáner de puertos TCP con hilos (threading).

Intenta conectarse a cada puerto: si la conexión se completa, el puerto
está abierto. Para ir más rápido se comprueban muchos puertos a la vez,
cada uno en su propio hilo, por bloques. Se puede detener en cualquier
momento con Ctrl+C y se muestran los puertos encontrados hasta entonces.
"""
import socket
import threading

from rich.console import Console

console = Console()

# Rango de puertos a escanear (todos los puertos TCP posibles)
FIRST_PORT = 1
LAST_PORT = 65535

# Segundos que esperamos a cada puerto antes de darlo por cerrado
CONNECTION_TIMEOUT = 0.05

# Cuántos puertos se comprueban a la vez (un hilo por puerto en cada bloque)
PORTS_PER_BLOCK = 500

# Candado para que dos hilos no modifiquen la lista ni impriman a la vez
results_lock = threading.Lock()


def is_port_open(target_ip, port):
    """Devuelve True si el puerto acepta conexiones TCP."""
    # "with" cierra el socket automáticamente al terminar
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(CONNECTION_TIMEOUT)
        # connect_ex devuelve 0 si conecta y un código de error si no
        result = sock.connect_ex((target_ip, port))
    return result == 0


def check_port(target_ip, port, open_ports):
    """Tarea de cada hilo: comprueba un puerto y, si está abierto, lo apunta."""
    if is_port_open(target_ip, port):
        with results_lock:
            console.print(f"[green][+] Puerto {port} ABIERTO[/green]")
            open_ports.append(port)


def scan_block(target_ip, first_port, last_port, open_ports):
    """Lanza un hilo por cada puerto del bloque y espera a que terminen todos."""
    threads = []

    for port in range(first_port, last_port + 1):
        # daemon=True: si el usuario pulsa Ctrl+C, estos hilos no impiden salir
        thread = threading.Thread(target=check_port, args=(target_ip, port, open_ports), daemon=True)
        thread.start()
        threads.append(thread)

    # join() espera a que cada hilo termine antes de pasar al siguiente bloque
    for thread in threads:
        thread.join()


def scan_ports(target_ip):
    """Escanea todos los puertos de la IP y muestra los que están abiertos."""
    console.print(f"\n[yellow][+] Iniciando escaneo de puertos en: {target_ip}...[/yellow]")
    console.print("[yellow]    (Pulsa Ctrl+C para detenerlo)[/yellow]")

    open_ports = []

    try:
        # Recorremos los puertos de bloque en bloque: 1-500, 501-1000, ...
        for block_start in range(FIRST_PORT, LAST_PORT + 1, PORTS_PER_BLOCK):
            block_end = min(block_start + PORTS_PER_BLOCK - 1, LAST_PORT)
            scan_block(target_ip, block_start, block_end, open_ports)
    except KeyboardInterrupt:
        console.print("\n[red][!] Escaneo interrumpido por el usuario.[/red]")

    console.print(
        f"\n[bold cyan]Escaneo finalizado. Puertos abiertos encontrados: {len(open_ports)}[/bold cyan]")
