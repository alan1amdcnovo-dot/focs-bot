import os
import time
import json
import hashlib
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
        print("Sem WEBHOOK_URL", flush=True)
        return
    try:
        r = requests.post(WEBHOOK_URL, json={"content": msg}, timeout=15)
        print("Discord:", r.status_code, flush=True)
    except Exception as e:
        print("Erro enviar:", e, flush=True)

print("BOT ONLINE 24H", flush=True)
enviar("✅ Bot FOCS ligado 24h no Render!")

vistos = {}

def pegar_id(sala):
    if isinstance(sala, str):
        return sala
    for k in ["id", "numero", "sala", "sala_id", "codigo", "room"]:
        if sala.get(k):
            return str(sala.get(k))
    return str(sala)

def pegar_nome(sala):
    if isinstance(sala, str):
        return sala
    for k in ["nome", "titulo", "host", "criador", "mapa", "name"]:
        if sala.get(k):
            return str(sala.get(k))
    return pegar_id(sala)

while True:
    try:
        r = requests.get(API_URL, timeout=15)
        dados = r.json()
        salas = []
        if isinstance(dados, dict):
            for k in ["en_curso", "salas", "abertas", "ativas"]:
                v = dados.get(k)
                if isinstance(v, list):
                    salas += v
                elif isinstance(v, dict):
                    salas += list(v.values())
        elif isinstance(dados, list):
            salas = dados
        print(f"Achei {len(salas)} salas", flush=True)
        for sala in salas:
            sid = pegar_id(sala)
            # hash do conteúdo pra saber se mudou jogador, status, etc
            h = hashlib.md5(json.dumps(sala, sort_keys=True, default=str).encode()).hexdigest()
            if sid not in vistos:
                vistos[sid] = h
                enviar(f"🎮 Nova partida: **{pegar_nome(sala)}** - Sala {sid}")
            elif vistos[sid] != h:
                vistos[sid] = h
                enviar(f"🔄 Atualizada: **{pegar_nome(sala)}** - Sala {sid}")
    except Exception as e:
        print("Erro loop:", e, flush=True)
    time.sleep(60)
