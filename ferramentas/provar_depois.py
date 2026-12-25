#!/usr/bin/env python3
"""provar_depois.py - P151, numa COPIA com o componente 1010: quem e recusado depois da missao espera na estalagem e volta de la. Um de cada tipo:

  Xan (sumia ao ser recusado na mina), Branwen (ficava sozinha na feira), Ajantis (ja mora la e sumia), Xzar e Montaron (o roteiro da estrada os apagava no capitulo 3)
Parte do save de um JOGO NOVO, o da prova da estalagem (prova_criacao_iwd2.sh COPIA p25 estalagem). As falas e respostas sao as do jogo; o console so viaja, chama a conversa e poe o capitulo 3.
Uso: python3 ferramentas/provar_depois.py COPIA DESTINO [--save PASTA_DO_SAVE] [--so-comparar]     (~2 min)
Saida 0 = os cinco na estalagem, vivos, e os cinco na equipe depois de chamados; 1 = faltou alguem; 2 = a partida nao acabou.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_convite as cv  # noqa: E402
import provar_estalagem as es  # noqa: E402
import provar_reforma as r  # noqa: E402

E = r.eval_
QUEM = ("XAN", "BRANWEN", "AJANTIS", "XZAR", "MONTARON")
NAO = ("esperanças positivas", "Não preciso dos seus serviços", "Quando foi a última vez", "Que pena. Adeus")
SIM = ("Não chega a ser tão horrível", "É uma boa ideia", "Você está correto", "Por mais que o teu estado mental", "Aye, isso sim")
LUA = "function uvResponde(...) uvAcha = {...} end\n"


def fases():
    vai = lambda a: (6500, f"game:SelectAll() uvC:MoveToArea('{a}')")  # noqa: E731
    olha = "game:SelectAll() game:CenterOnGroupLeader() "
    fala = lambda q, ms=11000: [(1500, E(f'ActionOverride("{q}",JumpToObject(Player1))')), (ms, E(f'ActionOverride("{q}",StartDialogNoSet(Player1))'))]  # noqa: E731
    lista = lambda x: "uvResponde(" + ", ".join(f"[[{y}]]" for y in x) + ")"  # noqa: E731
    return [(1500, "if not uvC then uvC = C or CLUAConsole:new() end " + lista(NAO)), vai("BG5405"), *fala("XAN", 14000),
            vai("BG4900"), (4000, E('ReallyForceSpellRES("%PEDRA%","BRANWEN")')), *fala("BRANWEN", 14000),
            vai("BG2301"), *fala("AJANTIS"), (800, olha + "uvLog('recusado.')"), (900, E('SetGlobal("Chapter","GLOBAL",3)')), vai("BG2700"), (4000, "uvLog('estrada.')"),
            vai("BG2301"), (800, olha), (900, "uvLog('voltou.')"), (4000, E("SaveGame(1)")), (900, "uvLog('salvo1.') " + lista(SIM)),
            *(x for q in QUEM for x in fala(q, 8000)), (900, olha + "uvLog('equipe.')"), (4000, E("SaveGame(1)")), (500, "uvLog('fim')")]


PASSOS = ("log:UVREF.recusado[.] log:UVREF.recusado[.] foto:recusado log:UVREF.estrada[.] foto:estrada log:UVREF.voltou[.] foto:voltou log:UVREF.salvo1[.] saves:s1,0 "
          "log:UVREF.equipe[.] log:UVREF.equipe[.] foto:equipe log:UVREF.fim saves:s2,0")


def equipe(g):
    o, n = struct.unpack_from("<II", g, 0x20)
    return {g[c + 0x280:c + 0x2A0].split(b"\0")[0].decode("latin-1").upper() for b in range(o, o + 0x160 * n, 0x160) for c in struct.unpack_from("<I", g, b + 4)}


def conferir(g1, g2):
    """[(ok, texto)]"""
    fora, eq, out = es.fora_do_grupo(g1), equipe(g2), []
    for q in QUEM:
        la = [z for z in fora if z[0] == q.lower()]
        ok = len(la) == 1 and la[0][1] == "bg2301" and la[0][4]
        out += [(bool(ok), f"{q}: {la or 'sumiu'}"), (q in eq, f"{q}: " + ("na equipe" if q in eq else "NAO entrou na equipe"))]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--save", type=Path)
    ap.add_argument("--pedra", default="SPWI625", help="magia que desfaz a pedra")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        base = a.save or max((x.parent for x in (Path.home() / "Jogos/_fotos-provas/p25/save").glob("*/BALDUR.gam")), key=lambda x: x.stat().st_mtime)
        fs = [(ms, x.replace("%PEDRA%", a.pedra)) for ms, x in fases()]
        for x in p.rodar(a.copia.resolve(), a.destino, {"depois": fs}, {"depois": PASSOS}, base=base, ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"},
                         extra=re.sub(r"\buvD\b", "uvDito", cv.FALA) + LUA)["depois"]:
            if x.startswith(("responde", "ERRO", "nao")):
                print(x[:160])
    gs = [max(x, key=lambda y: y.stat().st_mtime).read_bytes() for k in ("s1", "s2") if (x := list((a.destino / "depois" / k).rglob("BALDUR.gam")))]
    if len(gs) != 2:
        print(f"SEM PROVA: {len(gs)} saves de 2")
        return 2
    res = conferir(*gs)
    print(*(("ok   " if ok else "ERRO ") + t for ok, t in res), sep="\n")
    return int(not all(ok for ok, _ in res))


if __name__ == "__main__":
    sys.exit(main())
