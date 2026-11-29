import os
import time
import requests
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer

WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "")
API_URL = "https://focs-ranked.pages.dev/api/salas"

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot FOCS online!")
    def log_message(self, *args):
        pass

def rodar_site():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

Thread(target=rodar_site, daemon=True).start()

def enviar(msg):
    if not WEBHOOK_URL:
        print("Sem WEBHOOK_URL")
        return
    try:
        requests.post(WEBHOOK_URL, json={"content": msg}, timeout=15)
    except Exception as e:
        print("Erro enviar:", e)

print("BOT ONLINE 24H", flush=True)
enviar("✅ Bot FOCS ligado 24h no Render!")

vistos = set()

while True:
    try:
        r = requests.get(API_URL, timeout=15)
        dados = r.json()
        salas = dados.get("salas", []) or dados.get("en_curso", []) or []
        for sala in salas:
            sid = str(sala.get("id") or sala.get("sala") or sala)
            if sid not in vistos:
                vistos.add(sid)
                nome = sala.get("nome") or sala.get("titulo") or sid
                enviar(f"🎮 Nova partida: **{nome}** - Sala {sid}")
    except Exception as e:
        print("Erro loop:", e, flush=True)
    time.sleep(60)
