import subprocess
from flask import Flask, request
import socket
import logging
import threading
import atexit
import os
import signal
import time
import pyaimp
import pystray
import sys
from PIL import Image
# from time import sleep
from pathlib import Path
from zeroconf import Zeroconf, ServiceInfo
from datetime import datetime

logging.getLogger('werkzeug').disabled = True

atexit.register(lambda: os._exit(0))

albums = {
    "riot":r"D:\Albums\Riot!.aimppl4", # Paramore - Riot!
    "americanidiot":r"D:\Albums\American Idiot.aimppl4", # Green Day - American Idiot
    "dookie":r"D:\Albums\Dookie.aimppl4", # Green Day - Dookie
    "fallen":r"D:\Albums\Fallen (Deluxe Edition - Remastered 2023).aimppl4", # Evanescense - Fallen (Deluxe Edition Remastered 2023)
    "theopendoor":r"D:\Albums\The Open Door.aimppl4", # Evanescense - The Open Door
    "cheesecake":r"D:\Albums\CHEESECAKE+.aimppl4", # LemKuuja - CHEESECAKE+
    "theblackparade":r"D:\Albums\The Black Parade.aimppl4", # My Chemical Romance - The Black Parade
    "nevermind":r"D:\Albums\Nevermind (Remastered).aimppl4", # Nirvana - Nevermind (Remastered)
    "stayhungry":r"D:\Albums\Stay Hungry.aimppl4", # Twisted Sister - Stay Hungry
    "canwehangoutsometime":r"D:\Music\Good Kid\Can We Hang Out Sometime" # Good Kid - Can We Hang Out Sometime?
}

playlists = {
    "fav":r"D:\favoritos.m3u",
    "altindierock":r"D:\Rock Alternativo e Indie.m3u"
}

ruta_script = Path(__file__).resolve().parent
aimp = r"C:\Program Files\AIMP\AIMP.exe"
ruta_imagen = ruta_script / "res" / "img" / "icon.png"
ruta_log = ruta_script / "NFC.log"

port = 5000


# ================================= DEFAULTS =================================
data = "type:value"
album = r"D:\Music\g"
playlist = r"D:\f"
network_state = "desconectado"
# ============================================================================

def log(log_type, message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_entry = f"[{timestamp}] [{log_type}] {message}\n"

    try:
        with open(ruta_log, "r", encoding="utf-8") as file:
            lines = file.readlines() # Guarda cada renglón como un elemento en una lista
    except FileNotFoundError:
        lines = []

    lines.append(new_entry)

    if len(lines) > 50:
        lines = lines[-50:]

    with open(ruta_log, "w", encoding="utf-8") as log_file:
        log_file.writelines(lines)


def data_process(data):
    global albums
    global playlists
    try:
        type_ = data.split(":",1)[0]
        value = data.split(":",1)[1]

        if type_ == "album":
            if value in albums:
                album = albums[value]
                log("INFO", f"Abriendo album {value} | Ruta: {album}")
                subprocess.Popen([aimp, "/ADD_PLAY", album])

                try:
                    client = pyaimp.Client()

                    shuffle = client.is_shuffled()

                    if shuffle:
                        client.set_shuffled(False)

                except RuntimeError: # AIMP instance not found
                    for intento in range(5):
                        time.sleep(5)

                        try:
                            client = pyaimp.Client()

                            shuffle = client.is_shuffled()

                            if shuffle:
                                client.set_shuffled(False)
                            break

                        except RuntimeError as re: # AIMP instance not found
                            if intento == 4:
                                log("ERROR", re)

                except Exception as e:
                    log("ERROR", e)

        elif type_ == "playlist":
            if value in playlists:
                playlist = playlists[value]
                log("INFO", f"Abriendo playlist: {value} | Ruta: {playlist}")
                subprocess.Popen([aimp, "/ADD_PLAY", playlist])
    except KeyboardInterrupt:
        pass
    except Exception as e:
        log("ERROR", e)

NotFisicaCollezioneWeb = Flask(__name__) # Crear Objeto del servidor local
@NotFisicaCollezioneWeb.route('/nfc', methods=['POST']) # Definir nombre del endpoint y metodo POST para solo recibir

def data_receive():
    received_data = request.get_data(as_text=True)
    data_process(received_data)
    return f"OK {received_data}", 200

def buscar_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) # Se define el modo de la busqueda de ip, simulando un ping, AF_INET es para usar IPv4 SOCK_DGRAM es para enviar por paquetes, eso permite simular sin usar una conexion real
    try:
        s.connect(('8.8.8.8', 80))
        ip_local = s.getsockname()[0]
    except Exception:
        ip_local = '127.0.0.1'
    finally:
        s.close()
    return ip_local

ip = buscar_ip()

def get_ip_state(item):
    global ip, network_state

    if ip == "127.0.0.1":
        return "❌ Desconectado"
    else:
        return f"✔ {ip}"


# ================================= SETUP TRAY ===============================
try:
    img = Image.open(ruta_imagen)
except Exception:
    log("ERROR", f"Error al abrir el recurso de Imagen! Excepcion: {Exception}")
    sys.exit(f"Error al abrir el recurso de Imagen! Excepcion: {Exception}")


# =============================== ZEROCONF ===================================
service_type = "_http._tcp.local."
service_name = "NotaFisicaCollezione." + service_type
ip_list = [socket.inet_aton(ip)] # Array de Bytes

# === Info del Servicio ===
if ip != "127.0.0.1":
    mDNSinfo = ServiceInfo(
        type_=service_type,
        name=service_name,
        addresses=ip_list,
        port=port,
        properties={},
    )

    zc = Zeroconf() # Iniciar zeroconf
# =========================
# =============================================================================


# ========================= EXIT ==============================================
def exit(icon, item):
    icon.stop()
    log("INFO", "Cerrando Puertos y Servicios")
    zc.unregister_service(mDNSinfo)
    zc.close()
    os.kill(os.getpid(), signal.SIGINT)
    sys.exit(0)

# =============================================================================


ip_lbl = pystray.MenuItem(get_ip_state, None, enabled=False)
exit_btn = pystray.MenuItem("Salir", exit)

tray_menu = (
    ip_lbl,
    exit_btn
)

tray = pystray.Icon(
    "Not A Fisica Collezione",
    img,
    title = "Not A Fisica Collezione",
    menu = tray_menu
)

# ============================================================================

if ip != '127.0.0.1':
    zc.register_service(mDNSinfo) # Registrar servicio en la red
    log("INFO", "Servicio Registrado:")
    log("INFO", f"ip: {ip} | name: {service_name}")

def iniciar_server():
    NotFisicaCollezioneWeb.run(host = ip, port = port, debug=False, use_reloader=False, threaded=False)
    log("INFO", f"Escuchando en el puerto: {port}")

server_thread = threading.Thread(target=iniciar_server, daemon=True)

if ip != '127.0.0.1':
    try:
        server_thread.start()
    except Exception:
        log("ERROR", Exception)

tray.run()

# subprocess.Popen([aimp, "/ADD_PLAY", album])
