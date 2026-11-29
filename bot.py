import requests, time, os
API_URL = "https://focs-ranked.pages.dev/api/salas"
SITE_URL = "https://focs-ranked.pages.dev/partidas?lang=br"
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "")
vistos = {}
print("BOT ONLINE 24H - vigiando focs-ranked", flush=True)
while True:
    try:
        dados = requests.get(API_URL, timeout=10).json()
        todas = (dados.get("en_curso", []) or []) + (dados.get("salas", []) or [])
        for sala in todas:
            sid = str(sala.get("id"))
            jogadores = ", ".join([str(x) for x in (sala.get("jugadores") or [])]) or "Aguardando jogadores..."
            if sid not in vistos:
                vistos[sid] = jogadores
                msg = f"🟢 PARTIDA AO VIVO - Sala {sid}\nNome: {sala.get('nombre','sem nome')}\nJogadores: {jogadores}\n{SITE_URL}"
                requests.post(WEBHOOK_URL, json={"content": msg}, timeout=10)
                print(f"Nova: {sid}", flush=True)
            elif vistos[sid] != jogadores:
                vistos[sid] = jogadores
                msg = f"🔄 Sala {sid} atualizada\nJogadores agora: {jogadores}"
                requests.post(WEBHOOK_URL, json={"content": msg}, timeout=10)
                print(f"Atualizada: {sid}", flush=True)
    except Exception as e:
        print("Erro:", e, flush=True)
    time.sleep(10)
