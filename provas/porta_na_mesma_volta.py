#!/usr/bin/env python3
"""porta_na_mesma_volta.py - roteiros do jogo que mudam uma porta e, na MESMA volta, pedem a porta ja mudada junto de um evento passageiro (clique, sinal). So le. (P82, 02/01/2027)

O motor do Infinity Engine le todos os blocos antes de mexer na porta: depois de CloseDoor() e Continue(), a porta ainda consta aberta. Na volta seguinte ela esta fechada, mas o clique ou o sinal ja se foi.
Um bloco assim nunca roda. Foi o que parou a bebida de Histachii (61PWRLEV, Icewind Dale 2); o conserto e o alavanca_histachii.tph da EET.
Cada linha: roteiro, bloco que muda a porta > bloco que pede (contados do 0), a porta. E suspeita, a conferir lendo o roteiro: o 41PARES1 aparece e esta certo (o jogador clica outra vez, e outro bloco atende).
Uso: python3 porta_na_mesma_volta.py COPIA_DO_JOGO [PASTA-DA-EET]     (20 s para 11 mil roteiros)
Saida 0 = nenhum; 1 = ha suspeitos; 2 = nada lido.
"""
import re
import sys
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)"
EVENTOS = ("trigger", "clicked", "opened", "closed", "unlocked", "entered", "traptriggered", "disarmed")


def numeros(ids):
    """{nome: {numeros}} de um trigger.ids ou action.ids"""
    d = {}
    for m in re.finditer(r"(?m)^\s*(0x[0-9a-fA-F]+|\d+)\s+(\w+)\(", ids):
        d.setdefault(m[2].lower(), set()).add(int(m[1], 0))
    return d


def nome_do_objeto(texto):
    """o nome entre aspas que fecha um objeto (OB); os parametros de texto do gatilho nao contam"""
    m = re.findall(r'"([^"\n]+)"OB', texto)
    return m[-1].lower() if m else ""


def suspeitos(bcs, gatilhos, acoes):
    """[(bloco que muda, bloco que pede, porta)] de um .bcs compilado"""
    evento = {i for n in EVENTOS for i in gatilhos.get(n, ())}
    estado, abre, fecha, segue = gatilhos.get("openstate", set()), acoes["opendoor"], acoes["closedoor"], acoes["continue"]
    antes, out = [], []
    for k, bloco in enumerate(bcs.split("CR\nCO\n")[1:]):
        se, _, entao = bloco.partition("\nCO\n")
        eventos, pede = set(), set()
        for t in re.findall(r"TR\n(.*?)TR\n", se + "\n", re.S):
            n, parametro = t.split('"')[0].split()[:2]
            if int(n) in evento:
                eventos.add((int(n), parametro))
            elif int(n) in estado:
                pede.add((nome_do_objeto(t), parametro != "0"))
        out += [(j, k, porta) for e, mudou, j in antes if e & eventos for porta, _ in sorted(mudou & pede)]
        feitas = [(int(n), nome_do_objeto(corpo)) for n, corpo in re.findall(r"AC\n(\d+)OB\n(.*?)AC\n", entao, re.S)]
        mudou = {(porta, n in abre) for n, porta in feitas if n in abre | fecha}
        if mudou and eventos and any(n in segue for n, _ in feitas):
            antes.append((eventos, mudou, k))
    return out


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    sys.path.insert(0, str(Path(argv[1] if len(argv) > 1 else EET) / "ferramentas"))
    from lojas_itens import Leitor
    jogo = Leitor(Path(argv[0]).resolve())
    gatilhos, acoes = (numeros(jogo.ler(n, "ids").decode("latin-1")) for n in ("trigger", "action"))
    lidos, ruins = 0, 0
    for nome in jogo.nomes("bcs"):
        b = jogo.ler(nome, "bcs")
        if not b:
            continue
        lidos += 1
        for j, k, porta in suspeitos(b.decode("latin-1"), gatilhos, acoes):
            ruins += 1
            print(f"{nome}: bloco {j} muda {porta}, bloco {k} a pede mudada")
    print(f"{lidos} roteiros lidos, {ruins} suspeitos")
    return 2 if not lidos else int(ruins > 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
