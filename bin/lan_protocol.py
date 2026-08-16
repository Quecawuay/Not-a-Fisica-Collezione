from flask import Flask, request
import logging
import socket
from zeroconf import ServiceInfo, Zeroconf
import threading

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

def setup(log, data_process):
    global ip
    global zc
    global port
    global mDNSinfo
    port = 5000
    logging.getLogger('werkzeug').disabled = True

    NotFisicaCollezioneWeb = Flask(__name__) # Crear Objeto del servidor local
    @NotFisicaCollezioneWeb.route('/nfc', methods=['POST']) # Definir nombre del endpoint y metodo POST para solo recibir"

    # El @ captura la siguiente funcion:
    def data_receive():
        received_data = request.get_data(as_text=True)
        data_process(received_data)
        return f"OK {received_data}", 200

    ip = buscar_ip()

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

    if ip != '127.0.0.1':
        zc.register_service(mDNSinfo) # Registrar servicio en la red
        log("INFO", "Servicio Registrado:")
        log("INFO", f"ip: {ip} | name: {service_name}")

    def iniciar_server():
        log("INFO", f"Escuchando en el puerto: {port}")
        NotFisicaCollezioneWeb.run(host = ip, port = port, debug=False, use_reloader=False, threaded=False)

    server_thread = threading.Thread(target=iniciar_server, daemon=True)

    if ip != '127.0.0.1':
        try:
            server_thread.start()
        except Exception as e:
            log("ERROR", e)

def get_ip_state(item):
    global ip
    global port

    if ip == "127.0.0.1":
        return "❌ Desconectado"
    else:
        return f"✔ {ip}:{port}"

def close_zc(log):
    if ip != "127.0.0.1":
        log("INFO", "Cerrando Puertos y Servicios")
        zc.unregister_service(mDNSinfo)
        zc.close()
