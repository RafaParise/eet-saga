"""folga_das_esperas.py - quanto o prazo das esperas `log:` de uma prova sobra sobre o tempo que as fases dela pedem. Para os testes: espera curta vira "o jogo caiu" ou "prendeu" com ele de pe (02/01/2027)
Nao importa prova nenhuma: elas poem outras pastas na frente do caminho, e num ramo o teste leria os arquivos da main."""
import re


def folgas(fases, passos):
    """{marca: prazo dado / tempo que as fases pedem desde a marca anterior}. 40 s por espera (iguais seguidas somam), mais as esperas fixas do caminho"""
    quando, t, out, antes, prazo = {}, 0, {}, None, 0
    for ms, x in fases:
        for k in re.findall(r"uvLog\('([^']+)'", x):
            quando.setdefault(k, t)
        t += ms / 1000
    passos = passos.split()
    for i, p in enumerate(passos):
        tipo, _, v = p.partition(":")
        prazo += float(v) if tipo == "espera" else 40 if tipo == "log" else 0
        if tipo == "log" and passos[i + 1:i + 2] != [p]:
            k = v.removeprefix("UVREF.").replace(".", " ")
            if antes:
                out[k] = prazo / (quando[k] - quando[antes])
            antes, prazo = k, 0
    return out
