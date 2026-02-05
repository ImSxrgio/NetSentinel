import argparse
from modules import network_scan
from modules import port_scanner
from modules import database
import sys
from colorama import init, Fore, Style

# Inicializar colores para que funcione bien en Windows/Linux
init()


def show_banner():
    # La 'r' delante de las comillas significa "RAW string".
    # Hace que Python ignore las barras invertidas \ del dibujo de text to ascii art generator.
    banner = r"""
    _   __     __  _____            __  _            __
   / | / /__  / /_/ ___/___  ____  / /_(_)___  ___  / /
  /  |/ / _ \/ __/\__ \/ _ \/ __ \/ __/ / __ \/ _ \/ / 
 / /|  /  __/ /_ ___/ /  __/ / / / /_/ / / / /  __/ /  
/_/ |_/\___/\__//____/\___/_/ /_/\__/_/_/ /_/\___/_/   
                                                       
    [ LOCAL NETWORK SHIELD - v1.0 ]
    """

    # Imprimimos en VERDE  y luego reseteamos el color
    print(Fore.GREEN + banner + Style.RESET_ALL)
    print(Fore.CYAN + "      Creado por: @ImSxrgio" + Style.RESET_ALL)
    print("\n")


def main():
    # 1. Crear el parser para pasar argumentos
    parser = argparse.ArgumentParser(
        description="NetSentinel:")

    # Argumento con valor (IP)
    parser.add_argument("-s", "--scan", metavar="TARGET",
                        help="Escanear una IP o rango (Ej: 192.168.1.1/24)")

    # Argumento (Whitelist)
    parser.add_argument("-w", "--whitelist", action="store_true",
                        help="Mostrar dispositivos seguros")

    # Argumento para añadir una nueva MAC (add)
    parser.add_argument("-a", "--add", metavar="MAC",
                        help="Añadir un dispositivo a la whitelist (Ej: 00:11:22:33:44:55)")

    # Argumento para escaner de puertos
    parser.add_argument("-p", "--portscan", dest="target_port", metavar="IP",
                        help="Escanear puertos de una IP(EJ: -p 156.145.1.123)")

    # Argumento para BORRAR (Remove)
    parser.add_argument("-r", "--remove", metavar="MAC",
                        help="Borrar un dispositivo de la Whitelist (Ej: -r 00:11:22...)")

    # 2. LEER ARGUMENTOS ()
    args = parser.parse_args()

    # 3. LÓGICA DEL PROGRAMA
    # Si el usuario no ha puesto NINGÚN argumento, mostramos ayuda
    if len(sys.argv) == 1:
        show_banner()  # Mostramos el banner solo al principio
        parser.print_help()
        sys.exit(1)

    # Si ha puesto argumentos, mostramos el banner y ejecutamos la acción
    show_banner()

    if args.scan:
        print(Fore.YELLOW,
              f"[+] Iniciando escaneo al objetivo: {args.scan}\n\n")
        lista_resultados = network_scan.scan_network(args.scan)
        network_scan.print_result(lista_resultados)

    elif args.whitelist:
        print(Fore.YELLOW,
              "[+] Accediendo a la base de datos de la Whitelist...\n\n")
        # Cargamos lista
        lista = database.load_whitelist()

        # Mostramos la lista
        for item in lista:
            print(f"-{item['alias']} ({item['mac']})")

    elif args.add:
        mac_a_guardar = args.add  # Cogemos la MAC que ha escrito el usuario

        print(
            Fore.CYAN + f"[?] Has pedido guardar la MAC: {mac_a_guardar}" + Style.RESET_ALL)

        # Le pedimos el nombre por teclado para no complicar los argumentos
        nombre = input(
            Fore.CYAN + "Asigna un nombre (Alias) a este dispositivo: " + Style.RESET_ALL)

        # Llamamos a tu función de base de datos
        database.add_device(mac_a_guardar, nombre)

    elif args.target_port:
        # args.target_port contiene la IP que el usuario escribio en el parámetro -p
        print(Fore.YELLOW +
              f"[+] Lanzando escaner de puertos contra: {args.target_port}" + Style.RESET_ALL)

        # Llamamos a la función de portscanner
        port_scanner.scan_ports(args.target_port)

    elif args.remove:
        mac_a_borrar = args.remove
        print(
            Fore.RED + f"[!] Solicitud de borrado: {mac_a_borrar}" + Style.RESET_ALL)

        # Confirmacion de seguridad
        confirmacion = input("¿Estás seguro? (s/n): ")
        if confirmacion.lower() == "s":
            database.remove_device(mac_a_borrar)
        else:
            print("[!] Operación cancelada")


if __name__ == "__main__":
    main()
