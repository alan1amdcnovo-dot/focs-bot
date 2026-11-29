import os, time, threading, json, requests
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime, timezone

API_URL = "https://focs-ranked.pages.dev/api/salas"
SITE_URL = "https://focs-ranked.pages.dev/partidas?lang=br"
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "").strip()
PORT = int(os.environ.get("PORT", "10000"))

vistos = {}

def get_texto(sala, chaves):
    for k in chaves:
        v = sala.get(k)
        if v is None or str(v) == "":
            continue
        if isinstance(v, list):
            return ", ".join(str(x) for x in v)
        return str(v)
    return ""

def get_jogadores(sala):
    lista = []
    raw = sala.get("jugadores") or sala.get("jogadores") or sala.get("players") or []
    if isinstance(raw, list):
        for j in raw:
            if isinstance(j, str):
                lista.append(j)
            elif isinstance(j, dict):
                lista.append(j.get("nombre") or j.get("nome") or j.get("nick") or j.get("name") or str(j))
    elif raw:
        lista.append(str(raw))
    return lista

def enviar_card(sala, tipo):
    if not WEBHOOK_URL:
        print("SEM WEBHOOK_URL no Render!", flush=True)
        return
    sid = str(sala.get("id", "?"))
    nome = sala.get("nombre") or sala.get("nome") or f"Sala {sid}"
    jogadores = get_jogadores(sala)
    obs = get_texto(sala, ["observadores","espectadores","observadores_nomes","watchers"])
    tempo = get_texto(sala, ["tiempo","tempo","duracao","duracion","tempo_jogo","elapsed"])
    previsao = get_texto(sala, ["previsao","prediccion","probabilidade","winrate"])
    mapa = get_texto(sala, ["mapa","map","versao","version"])
    status = get_texto(sala, ["status","estado","fase"])

    time1 = "-"
    time2 = "-"
    if len(jogadores) >= 2:
        meio = (len(jogadores) + 1) // 2
        time1 = "\n".join(jogadores[:meio])
        time2 = "\n".join(jogadores[meio:])
    elif len(jogadores) == 1:
        time1 = jogadores[0]

    if tipo == "nova":
        titulo = f"PARTIDA AO VIVO - Sala {sid}"
        cor = 16711680
    else:
        titulo = f"ATUALIZADA - Sala {sid}"
        cor = 16753920

    fields = [
        {"name": "TIME 1", "value": time1, "inline": True},
        {"name": "TIME 2", "value": time2, "inline": True},
    ]
    if tempo:
        fields.append({"name": "Tempo", "value": tempo, "inline": True})
    if status:
        fields.append({"name": "Status", "value": status, "inline": True})
    if previsao:
        fields.append({"name": "Previsao ao vivo", "value": previsao, "inline": True})
    if obs:
        fields.append({"name": "Observadores", "value": obs, "inline": False})
    if mapa:
        fields.append({"name": "Mapa / Versao", "value": mapa, "inline": True})

    embed = {
        "title": titulo,
        "description": nome,
        "color": cor,
        "fields": fields,
        "url": SITE_URL,
        "footer": {"text": "FOCS Ranked - Clique no titulo pra ver no site"},
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    r = requests.post(WEBHOOK_URL, json={"embeds": [embed]}, timeout=10)
    print(f"Discord card sala {sid} -> {r.status_code}", flush=True)

def loop():
    print("BOT ONLINE 24H - Render", flush=True)
    if not WEBHOOK_URL:
        print("ERRO: coloca WEBHOOK_URL em Environment no Render", flush=True)
    else:
        try:
            requests.post(WEBHOOK_URL, json={"content": "Bot FOCS ligado 24h no Render!"}, timeout=10)
            print("Aviso inicial enviado", flush=True)
        except Exception as e:
            print(f"Erro aviso inicial: {e}", flush=True)
    while True:
        try:
            dados = requests.get(API_URL, timeout=10).json()
            todas = []
            if dados.get("en_curso"):
                todas += dados["en_curso"]
            if dados.get("salas"):
                todas += dados["salas"]
            print(f"Achei {len(todas)} salas", flush=True)
            for sala in todas:
                sid = str(sala.get("id"))
                jogadores = get_jogadores(sala)
                chave = ",".join(jogadores) + "|" + get_texto(sala, ["tiempo","tempo","status","estado"])
                if sid not in vistos:
                    vistos[sid] = chave
                    enviar_card(sala, "nova")
                elif vistos[sid] != chave:
                    vistos[sid] = chave
                    enviar_card(sala, "atualizada")
        except Exception as e:
            print(f"Erro: {e}", flush=True)
        time.sleep(10)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"<h1>Bot FOCS online 24h</h1><p>Deixa o PC desligado, o Render vigia as salas.</p>")
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    threading.Thread(target=loop, daemon=True).start()
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
