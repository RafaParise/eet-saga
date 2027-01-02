#!/usr/bin/env python3
"""provar_furia_longe.py - P82, em partida, numa COPIA: a Furia de um inimigo que acaba com a equipe em OUTRA area derruba o jogo?

Dois relatos publicos (Beamdog 62958 e 859454, 2017; entrada-duet/FONTES-AREAS-E-CENAS-QUE-TRAVAM.md, 1.1): com o SCS, que da o kit de berserker ao Zhalimar e ao Gardush, carregar o save do
capitulo 6 em Candlekeep fechava o jogo segundos depois, e a suspeita era a Furia dele acabando longe. A nossa versao tem os dois com o kit e a SPCL321 (01/01/2027).
  fora:     a Furia acesa nos dois, a equipe muda de andar, e o jogo corre ate depois do fim dela (60 s, com 15 de dano no fim)
  carrega:  a mesma coisa, indo a BG2608, a area do relato, gravando e CARREGANDO la antes de ela acabar
  controle: sem Furia, o caminho do `carrega`
A Furia e lida no save de depois da viagem: sem ela na ficha dos dois, a partida nao prova nada.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_furia_longe.py COPIA DESTINO --base SAVE [--casos fora,carrega,controle] [--so-comparar]     (~3 min cada caso)
Saida 0 = o jogo seguiu nos tres; 1 = o jogo caiu; 2 = sem prova.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_magias_novas as pn  # noqa: E402

E, SALVO = pn.E, "000000001-(Abdel)-Gravação-Rápida"
VAI = "if not uvC then uvC = C or CLUAConsole:new() end game:SelectAll() uvC:MoveToArea('%s')"
ANDAR, QUEM = "BG0615", ("zhalim", "gardus")  # o 5o andar do Trono de Ferro, onde os dois ja estao
CASOS = {"fora": (True, "BG0616", False), "carrega": (True, "BG2608", True), "controle": (False, "BG2608", True)}  # furia, para onde, carrega


def fases(furia, destino, carrega):
    acende = " ".join(E(f'ActionOverride("{n}",ReallyForceSpellRES("SPCL321",Myself))') for n in ("ZHALIMAR", "GARDUSH"))
    out = [(1500, "uvLog('comeca')"), (6000, VAI % ANDAR), (2500, acende if furia else "uvLog('sem furia')"), (6000, VAI % destino), (4000, E("SaveGame(1)")), (500, "uvLog('salvo')")]
    if carrega:
        out += [(9000, f"loadScreen:LoadGame('{SALVO}')"), (500, "uvLog('carregou')")]
    return out + [(25000, f"uvLog('espera {i}')") for i in range(3)] + [(4000, E("SaveGame(1)")), (500, "uvLog('fim')")]


PASSOS = "log:UVREF.salvo saves:s0 " + "log:UVREF.fim " * 5 + "saves:s1,0"  # cada espera vale 40 s, e daqui ao fim sao ~90 (01/01/2027: com uma so, a prova desistia e dizia "o jogo caiu" com ele de pe)


def acesas(save):
    """{quem: True se a Furia esta na ficha dele, no andar que a equipe deixou}"""
    sav, out = next(x for x in Path(save).iterdir() if x.name.lower() == "baldur.sav").read_bytes(), {}
    a = next((a for n, a in pn.pi.area(sav).items() if n.upper() == ANDAR + ".ARE"), b"")
    if a:
        o, n = struct.unpack_from("<IH", a, 0x54)
        for z in range(o, o + 272 * n, 272):
            quem, (c, t) = pn.v.c.txt(a[z + 0x80:z + 0x88]).lower(), struct.unpack_from("<II", a, z + 0x88)
            quem = next((q for q in QUEM if quem[1:] == q[1:]), None)  # no save a 1a letra vira *
            if quem:
                out[quem] = b"SPCL321\0" in a[c + 0x2D4:c + t].upper() and bool(furia_na(a[c:c + t]))
    return out


def furia_na(f):
    """quantos efeitos com prazo a SPCL321 deixou na ficha (a magia conhecida, que tambem tem o nome, nao conta)"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    passo, campo = (264, 0x8C) if f[0x33] else (48, 20)
    return sum(f[o + passo * i + campo:o + passo * i + campo + 7].upper() == b"SPCL321" for i in range(n))


def julgar(linhas, furia, ficha, morreu):
    """(saida, texto) de um caso; morreu = o foto_jogo.py viu o processo do jogo acabar"""
    if "comeca" not in linhas or "salvo" not in linhas:
        return 2, "SEM PROVA: a partida nao chegou ao save"
    if furia and not (ficha and len(ficha) == len(QUEM) and all(ficha.values())):
        return 2, f"SEM PROVA: a Furia nao estava na ficha dos dois depois da viagem: {ficha}"
    if "fim" not in linhas:
        return (1, f"O JOGO CAIU; ultima linha: {linhas[-1]}") if morreu else (2, f"SEM PROVA: o jogo seguia de pe quando a prova desistiu de esperar; ultima linha: {linhas[-1]}")
    return 0, "o jogo seguiu"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    casos = {n: CASOS[n] for n in a.casos.split(",")}
    if not a.so_comparar:
        base = a.destino / "base" / a.base.name
        shutil.rmtree(base.parent, ignore_errors=True)
        shutil.copytree(a.base, base)
        gam = pn.v.gam_de(base)
        gam.write_bytes(pn.forte(gam.read_bytes()))  # oito acolitos no andar: com a vida do prologo a equipe morre antes de sair
        p.rodar(a.copia, a.destino, {n: fases(*c) for n, c in casos.items()}, dict.fromkeys(casos, PASSOS), base=base, juntos=1, prazo=420)
    pior = 0
    for n, (furia, destino, _c) in casos.items():
        log = a.destino / n / "jogo.log"
        texto_log = log.read_text(errors="replace") if log.is_file() else ""
        linhas = [x.split("UVREF ", 1)[1].strip() for x in texto_log.splitlines() if "UVREF " in x]
        linhas = [x for x in linhas if not x.startswith("fase ")]
        ss = list((a.destino / n / "s0").glob("000000001-*")) if (a.destino / n / "s0").is_dir() else []
        s, texto = julgar(linhas, furia, acesas(ss[0]) if ss else {}, "(o jogo morreu)" in texto_log)
        print(f"{n:9} {texto}")
        pior = 1 if 1 in (s, pior) else max(s, pior)
    return pior


if __name__ == "__main__":
    sys.exit(main())
