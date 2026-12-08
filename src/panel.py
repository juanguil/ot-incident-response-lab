"""Consola de alertas: lee eve.json de Suricata y el estado del PLC."""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pymodbus.client import ModbusTcpClient

EVE = os.getenv("EVE", "/logs/eve.json")
ACTIVOS = {"172.28.0.10": "PLC-01", "172.28.0.20": "HMI-01", "172.28.0.66": "No inventariado"}
SIGUIENTE = {"Nueva": "En investigación", "En investigación": "Cerrada", "Cerrada": "Nueva"}
estados = {}  # en memoria: se reinicia con el panel

def alertas():
    salida = []
    if os.path.exists(EVE):
        with open(EVE) as f:
            for linea in f:
                try:
                    e = json.loads(linea)
                except ValueError:
                    continue
                if e.get("event_type") != "alert":
                    continue
                clave = f"{e['timestamp']}|{e['alert']['signature_id']}"
                salida.append({"id": clave, "hora": e["timestamp"][11:19],
                    "severidad": {1: "Alta", 2: "Media"}.get(e["alert"]["severity"], "Baja"),
                    "activo": ACTIVOS.get(e["dest_ip"], e["dest_ip"]),
                    "origen": e["src_ip"], "destino": e["dest_ip"],
                    "regla": e["alert"]["signature"], "estado": estados.get(clave, "Nueva")})
    return salida[-20:][::-1]

def proceso():
    c = ModbusTcpClient("172.28.0.10", timeout=1)
    try:
        r = c.read_holding_registers(0, 3, slave=1)
        return None if r.isError() else r.registers
    except Exception:
        return None
    finally:
        c.close()

class Panel(BaseHTTPRequestHandler):
    def enviar(self, cuerpo, tipo):
        self.send_response(200)
        self.send_header("Content-Type", tipo + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        if self.path == "/datos":
            self.enviar(json.dumps({"proceso": proceso(), "alertas": alertas()}).encode(), "application/json")
        else:
            with open(os.path.join(os.path.dirname(__file__), "panel.html"), "rb") as f:
                self.enviar(f.read(), "text/html")

    def do_POST(self):
        clave = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
        estados[clave] = SIGUIENTE[estados.get(clave, "Nueva")]
        self.enviar(b"ok", "text/plain")

    def log_message(self, *args):
        pass

ThreadingHTTPServer(("0.0.0.0", 8080), Panel).serve_forever()
