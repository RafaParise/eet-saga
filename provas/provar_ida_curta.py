#!/usr/bin/env python3
"""provar_ida_curta.py - numa COPIA: so a cena que leva a equipe ao Icewind Dale 1 (IDSHCUT1, lugar de passagem ID0000, filme, taverna ID1006), com o jogador apertando Escape (P34, P50; pc-linux, 27/12/2026)

A ida inteira parou na tela preta em 2 de ~100 (p82/tranca1c e luth/v3), as duas com Escape apertado para passar o filme. Aqui o Escape e martelado, para a parada aparecer sempre ou nunca.
Uso: ~/.cache/eet-vaga.sh python3 provar_ida_curta.py COPIA DESTINO [--cada SEG] [--tph ARQUIVO]      ~1 min e meio
  --cada: um Escape a cada tantos segundos, da cena ate a taverna (0 = so dois, um para o filme e um para o texto)
Saida 0 = chegou; 1 = parou; 2 = sem prova. A memoria da partida, de 3 em 3 s, fica em DESTINO.mem
"""
import argparse
import subprocess
import sys
import threading
import time
from pathlib import Path

import provar_ida_ao_vale as t

E = t.r.eval_
AQUI = Path(__file__).parent


def fases():
    x = [f for f in t.extras(False, False) if f[1]]
    marca = " ".join(E(f'SetGlobal("{n}","GLOBAL",{v})') for n, v in {"UVTEMPO": 1, "FC_GLOBAL_IWD_VARIABLE": 4}.items())
    return [*x, (4000, marca + " uvLog('parte.') " + E("ClearAllActions()") + " " + E("StartCutSceneMode()") + " " + E('StartCutScene("IDSHCUT1")')), (5000, "uvLog('anda')"), (60000, "uvLog('fim')")]


def lua():
    return t.r.MOTOR + t.vi.conv.FALA + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def passos(cada=0.0, dura=60):
    meio = f"tecla:Escape espera:{cada} " * int(dura / (cada + 0.05)) if cada else "espera:14 tecla:Escape espera:14 tecla:Escape espera:14 "  # o filme de abertura tem 4 min 56 s
    return (t.v.ABRE + "log:UVREF.parte[.] espera:4 " + meio + "espera:3 foto:depois").split()


ROTEIROS = ["id0000", "iw0000", "idshcut1", "iwshcut1", "idto1006", "iwto1000", "idtoeet", "iwtoeet", "iw1000"]


def julgar(log, memoria=""):
    if "UVREF parte." not in log:
        return "SEM PROVA: a cena nao comecou"
    d = log[log.index("UVREF parte."):]
    fim = memoria.split("=== ")[-3:]
    if len(fim) == 3 and all("| em pausa 01" in x and "modo -0x1 " not in x for x in fim):  # em jogo livre (modo -0x1) a pausa e do proprio Escape e sai com a barra de espaco. Quem aperta Escape nao tira esta pausa: dentro de cena o teclado nao vale
        return f"PAROU: em pausa dentro da cena, {'na taverna' if 'UVLUGAR,m_nValue=130' in d else 'no lugar de passagem'}"
    if "PARTY_IN_ICEWIND_DALE,m_nValue=1" in d:
        return "chegou"
    return f"PAROU: {'no lugar de passagem' if 'UVLUGAR,m_nValue=129' in d else 'antes do lugar de passagem'}, capitulo {'gravado' if 'IWD_CHAPTER,m_nValue=-1' in d else 'nao gravado'}"


def vigia(copia, destino, acabou):
    with open(destino.with_name(destino.name + ".mem"), "w", encoding="utf-8") as f:
        while not acabou.wait(3):
            log = destino / "partida/jogo.log"
            if log.exists() and "UVREF parte." in log.read_text(encoding="utf-8", errors="replace"):
                r = subprocess.run([sys.executable, str(AQUI / "olhar_memoria.py"), copia.name], capture_output=True, text=True)
                f.write(f"=== {time.strftime('%T')}\n{r.stdout}{r.stderr[-300:]}")
                f.flush()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--cada", type=float, default=0.0)
    ap.add_argument("--tph", type=Path, help="conserto a por na copia so durante a partida")
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--equipe", type=Path, default=t.equipe())
    a = ap.parse_args(argv)
    a.destino.parent.mkdir(parents=True, exist_ok=True)
    ov, antes = a.copia / "override", {}
    if a.tph:
        for n, (b, _t) in t.rc.consertar(a.copia, a.tph, ROTEIROS).items():
            f = next((x for x in ov.iterdir() if x.name.lower() == f"{n}.bcs"), None)
            if f is None or not b:
                continue
            antes[f] = f.read_bytes()
            f.write_bytes(b)
    acabou = threading.Event()
    v = threading.Thread(target=vigia, args=(a.copia, a.destino, acabou))
    v.start()
    try:
        t.p.jogar(a, lua(), passos(a.cada), 0)
    finally:
        acabou.set()
        v.join()
        for f, b in antes.items():
            f.write_bytes(b)
    r = julgar((a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace"), a.destino.with_name(a.destino.name + ".mem").read_text(encoding="utf-8"))
    print(f"Escape {f'a cada {a.cada} s' if a.cada else 'so para o filme e o texto'}, {a.tph.name if a.tph else 'sem conserto'}: {r}")
    return 0 if r == "chegou" else 2 if r.startswith("SEM") else 1


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
