# Deprecated
from ppadb.client import Client as AdbClient
import threading
import queue
import subprocess
import time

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

client = AdbClient()
devices = client.devices()

if not devices:
    print("No se encontraron dispositivos adb, saliendo...")
    exit()

device = devices[0]

print(f"Usando dispositivo: {device.serial}")

device.shell("logcat -c")

log_queue = queue.Queue()

def log_worker():
    def handler(connection):
        buffer = ""

        while True:
            data = connection.read(1024)
            if not data:
                break

            buffer += data.decode(errors="ignore")

            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                log_queue.put(line)

    device.shell("logcat -s NotFisicaCollezione", handler=handler)

threading.Thread(target=log_worker, daemon=True).start()

aimp = r"C:\Program Files\AIMP\AIMP.exe"
album = r"D:\Music\g"
playlist = r"D:\f"

requested_album = log_queue.get()
current_req = requested_album

while True:
    requested_album = log_queue.get()
    if requested_album != current_req:
        current_req = requested_album

        parsed_req = requested_album.split(": ", 1)[1]
        type_ = parsed_req.split(":",1)[0]
        value = parsed_req.split(":",1)[1]

        if type_ == "album":
            if value in albums:
                album = albums[value]
                print(f"Abriendo album: {album}")
                subprocess.Popen([aimp, "/ADD_PLAY", album])

        elif type_ == "playlist":
            if value in playlists:
                playlist = playlists[value]
                print(f"Abriendo playlist: {playlist}")
                subprocess.Popen([aimp, "/ADD_PLAY", playlist])
    time.sleep(1)

# subprocess.Popen([aimp, "/ADD_PLAY", album])
