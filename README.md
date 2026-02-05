# 🛡️ NetSentinel - Local Network IDS

> **Un escáner de red ligero y Sistema de Detección de Intrusos (IDS) escrito en Python.**

NetSentinel es una herramienta de ciberseguridad diseñada para auditar redes locales, identificar dispositivos conectados, resolver fabricantes (MAC Vendors) y detectar posibles intrusos mediante un sistema de **Whitelist** persistente.



## 🚀 Características Principales

* **🕵️ Escaneo ARP Rápido:** Descubrimiento de hosts en la red local mediante el protocolo ARP (Scapy).
* **🚨 Detección de Intrusos:** Compara los dispositivos encontrados con una base de datos local (JSON) y alerta visualmente de dispositivos no autorizados.
* **🏭 Identificación de Fabricante:** Resolución automática de MAC Address a nombre del fabricante (Apple, Samsung, Espressif...) para facilitar la identificación.
* **💾 Persistencia de Datos:** Sistema CRUD (Crear, Leer, Actualizar, Borrar) para gestionar la lista blanca de dispositivos confiables.
* **Complementos:** Incluye un escáner de puertos TCP integrado para análisis de servicios.
* **🎨 Interfaz Visual:** Salida por terminal coloreada y formateada con tablas gracias a la librería `Rich`.

## 🛠️ Instalación

1.  **Clonar el repositorio:**
    ```bash
    git clone [https://github.com/ImSxrgio/NetSentinel.git](https://github.com/ImSxrgio/NetSentinel.git)
    cd NetSentinel
    ```

2.  **Instalar dependencias:**
    Es necesario instalar las librerías de Python requeridas (Scapy, Rich, etc.).
    ```bash
    pip install -r requirements.txt
    ```
    *(Nota: En Windows, asegúrate de tener instalado Npcap para el correcto funcionamiento de Scapy).*

## 📖 Uso

Ejecuta la herramienta desde la terminal con permisos de administrador (necesario para enviar paquetes de red):

### 1. Escanear la red (Modo IDS)
Escanea un rango de IP. Los dispositivos en la whitelist saldrán en VERDE, los desconocidos en ROJO.
```bash
python main.py -s 192.168.1.1/24


2. Gestionar la Whitelist

Añade tus dispositivos de confianza para que no salten las alertas.
Bash

# Añadir un dispositivo (Te pedirá un Alias)
python main.py -a AA:BB:CC:11:22:33

# Ver la lista actual
python main.py -w

# Borrar un dispositivo
python main.py -r AA:BB:CC:11:22:33

3. Escaneo de Puertos

Realiza un escaneo rápido de los puertos más comunes (Está seteado para escanear todos los puertos disponibles 65535, pero con 'ctrl+c' se detiene) en un objetivo específico.
Bash

python main.py -p 192.168.1.50

📂 Estructura del Proyecto
Plaintext

NetSentinel/
├── main.py              # Punto de entrada y gestión de argumentos
├── whitelist.json       # Base de datos local (Ignorado en git)
├── requirements.txt     # Dependencias del proyecto
└── modules/
    ├── network_scan.py  # Lógica de escaneo ARP y visualización
    ├── database.py      # Gestión del JSON (CRUD)
    └── port_scanner.py  # Lógica de Sockets para puertos


Esta herramienta ha sido creada con fines educativos y para el análisis de redes propias. El uso de escáneres de red en infraestructuras ajenas sin permiso puede ser ilegal. El autor no se hace responsable del mal uso de este software.

⌨ con ❤️ por Sergio                Linkedln --> https://www.linkedin.com/in/sergio-robles-a404b0339/