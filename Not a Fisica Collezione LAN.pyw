import subprocess
import os
import signal
import time
import pyaimp
import pystray
import sys
from bin import lan_protocol
from PIL import Image
from pathlib import Path
from datetime import datetime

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

# ================================= DEFAULTS =================================
data = "type:value"
album = r"D:\Music\g"
playlist = r"D:\f"
# ============================================================================

# ======================== LOG ========================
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
# =====================================================

# ============== ARGUMENTOS =================
if len(sys.argv) < 2:
    log("WARN", "El script se debe correr con argumentos (ej. --lan)")
    sys.exit(0)
else:
    args = sys.argv[1]

# ===========================================

# =================== DATA PROCESS ====================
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
# =====================================================

# ================================= SETUP TRAY ===============================
try:
    img = Image.open(ruta_imagen)
except Exception as e:
    log("ERROR", f"Error al abrir el recurso de Imagen! Excepcion: {e}")
    sys.exit(f"Error al abrir el recurso de Imagen! Excepcion: {e}")

# == LAN ==
if args == "-lan":
    lan_protocol.setup(log, data_process)
# =========

# ========================= EXIT ==============================================
def exit(icon, item):
    icon.stop()

    # == LAN ==
    if args == "-lan":
        lan_protocol.close_zc(log)
    # =========

    os.kill(os.getpid(), signal.SIGINT)
    sys.exit(0)

# =============================================================================

# == LAN ==
if args == "-lan":
    ip_lbl = pystray.MenuItem(lan_protocol.get_ip_state, None, enabled=False) # LAN
# =========

exit_btn = pystray.MenuItem("Salir", exit)

# == CREAR UNO DIFERENTE POR CADA ARGUMENTO ==
if args == "-lan":
    tray_menu = (
        ip_lbl,
        exit_btn
    )
# ============================================

tray = pystray.Icon(
    "Not A Fisica Collezione",
    img,
    title = "Not A Fisica Collezione",
    menu = tray_menu
)

# ============================================================================

tray.run()

# subprocess.Popen([aimp, "/ADD_PLAY", album])
