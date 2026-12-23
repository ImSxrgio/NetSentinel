# 🛡️ NetSentinel - Local Network IDS

> **Un escáner de red ligero y Sistema de Detección de Intrusos (IDS) escrito en Python.**

NetSentinel es una herramienta de ciberseguridad diseñada para auditar redes locales, identificar dispositivos conectados, resolver fabricantes (MAC Vendors) y detectar posibles intrusos mediante un sistema de **Whitelist** persistente.

## 🚀 Características Principales

* **🕵️ Escaneo ARP Rápido:** Descubrimiento de hosts en la red local mediante el protocolo ARP (Scapy).
* **🚨 Detección de Intrusos:** Compara los dispositivos encontrados con una base de datos local (JSON) y alerta visualmente de dispositivos no autorizados.
* **🏭 Identificación de Fabricante:** Resolución automática de MAC Address a nombre del fabricante (Apple, Samsung, Espressif...) para facilitar la identificación.
* **💾 Persistencia de Datos:** Sistema CRUD (Crear, Leer, Actualizar, Borrar) para gestionar la lista blanca de dispositivos confiables.
* **🔌 Escáner de puertos:** Incluye un escáner de puertos TCP integrado para análisis de servicios.
* **✅ Validación de datos:** Si una IP, rango, MAC o respuesta no es válida, el programa explica el error y la vuelve a pedir sin cerrarse.
* **🎨 Interfaz Visual:** Salida por terminal coloreada y formateada con tablas gracias a la librería `Rich`.

## 🛠️ Instalación

1. **Clonar el repositorio:**
    ```bash
    git clone https://github.com/ImSxrgio/NetSentinel.git
    cd NetSentinel
    ```

2. **Instalar dependencias** (Scapy, Rich, Colorama y mac-vendor-lookup):
    ```bash
    pip install -r Requirements.txt
    ```
    *(Nota: En Windows, asegúrate de tener instalado Npcap para el correcto funcionamiento de Scapy).*

## 📖 Uso

Ejecuta la herramienta con permisos de administrador (necesario para enviar paquetes de red). En Linux, antepón `sudo` a los comandos.

### 1. Escanear la red (Modo IDS)
Escanea una IP o un rango. Los dispositivos de la whitelist salen en VERDE y los desconocidos en ROJO.
```bash
python main.py -s 192.168.1.0/24
```

### 2. Gestionar la Whitelist
Añade tus dispositivos de confianza para que no salten las alertas. Las MAC se guardan en mayúsculas y se comparan sin distinguir mayúsculas de minúsculas.

```bash
# Añadir un dispositivo (te pedirá un alias)
python main.py -a AA:BB:CC:11:22:33
```

```bash
# Ver la lista actual
python main.py -w
```

```bash
# Borrar un dispositivo (te pedirá confirmación)
python main.py -r AA:BB:CC:11:22:33
```

### 3. Escaneo de Puertos
Escanea todos los puertos TCP (del 1 al 65535) de un objetivo. Usa hilos para comprobar 500 puertos a la vez, así que tarda segundos en lugar de minutos. Se puede detener en cualquier momento con `Ctrl+C` y se muestra el resumen de lo encontrado hasta entonces.
```bash
python main.py -p 192.168.1.50
```

## 📂 Estructura del Proyecto

```text
NetSentinel/
├── main.py              # Punto de entrada: argumentos y validación de datos
├── whitelist.json       # Base de datos local (se crea siempre aquí, ignorada en git)
├── Requirements.txt     # Dependencias del proyecto
└── modules/
    ├── __init__.py      # Marca la carpeta como paquete de Python
    ├── network_scan.py  # Lógica de escaneo ARP y visualización
    ├── database.py      # Gestión del JSON (CRUD)
    └── port_scanner.py  # Lógica de sockets e hilos para puertos
```

## ⚠️ Aviso legal

Esta herramienta ha sido creada con fines educativos y para el análisis de redes propias. El uso de escáneres de red en infraestructuras ajenas sin permiso puede ser ilegal. El autor no se hace responsable del mal uso de este software.

⌨ con ❤️ por Sergio — LinkedIn: https://www.linkedin.com/in/sergio-robles-a404b0339/
