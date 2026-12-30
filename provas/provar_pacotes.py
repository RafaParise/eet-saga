#!/usr/bin/env python3
"""provar_pacotes.py - P104, numa COPIA: os 16 corpos do Sentrizeal e do Moinesse em jogo, com armadura do nivel deles: parados, em luta, mortos e no inventario (pc-linux, 26/12/2026)

A partida e a do provar_corpos.py da EET. Os arquivos dos pacotes entram no override da copia so durante a partida e saem no fim; nenhum nome deles existe no jogo (conferido antes).
Uso: ~/.cache/eet-vaga.sh python3 provar_pacotes.py COPIA DESTINO --base SAVE --equipe SAVE [--casos sz1,...] [--so-folha] [--instalado]      5 partidas de ~1,5 min. OLHAR folha.png e inventario.png.
Saida 0 = todas as fotos, sem erro; se o desenho presta, so olhando.
"""
import argparse
import sys
from pathlib import Path

import pacotes_modelos as pm
import provar_corpos as pc

PELE = pc.ROSA
COURO, MALHA, MANTO, ESPADA = "UVVCOU", "UVVMAL", "UVVMAN", "SW1H01"
FUNDA = "SLNG01", "BULL01"


def gente(i, *itens):
    novo, nome, _, sexo, *_ = pm.CORPOS[i]
    return (f"{novo} {nome}", pm.NUMERO + i, sexo + 1, itens, PELE)


CASOS = {
    "sz1": [gente(0, COURO, *pc.ARCO), gente(1, COURO, *pc.ARCO), gente(2, COURO, ESPADA), gente(3, COURO, ESPADA), ("elfa de couro do jogo, para comparar", 0x6111, 2, (COURO, *pc.ARCO), PELE)],
    "sz2": [gente(4, MALHA, ESPADA), gente(5, MALHA, *pc.FERRO), gente(6, MANTO, "STAF01"), gente(7, MANTO, "STAF01"), ("mago elfo do jogo, para comparar", 0x6201, 1, (MANTO, "STAF01"), PELE)],
    "mo1": [gente(8, "STAF01"), gente(9, "STAF01"), gente(10, *pc.FERRO), gente(11, "STAF01"), gente(12, "SW1H07")],
    "mo2": [gente(13, "SW2H01"), gente(14, "SW1H07"), gente(15, ESPADA), gente(13, *pc.ARCO), ("humano do jogo, para comparar", 0x6100, 1, ("SW2H01",), PELE)],
    # a funda usa um desenho so dela (SS): o do vampiro veio com os numeros das cores trocados (27/12)
    "funda": [gente(15, *FUNDA), gente(15, ESPADA), gente(14, *FUNDA), gente(10, *FUNDA), ("humano do jogo, para comparar", 0x6100, 1, FUNDA, PELE)],
    "balas": [(f"funda, {n}", 0x6100, 1, ("SLNG01", n), PELE) for n in ("BULL09", "FORCE", "Z0BULL86", "BULL08", "XBULL03")],  # bala_na_cor.tph instalado
    "flechas": [(f"arco, {n}", 0x6100, 1, ("BOW01", n), PELE) for n in ("AROW01", "AROW04", "AROW08", "AROW15", "AROW10")],  # flecha_na_cor.py instalado
    "flechas2": [(f"arco, {n}", 0x6100, 1, ("BOW01", n), PELE) for n in ("AROW08", "AROW15", "AROW01", "AROW03", "AROW09")],
    # P295 e P296: a cor que a municao traz (efeito 7, lugar 16 a 22) pinta a arma na mao? A mesma arma com municao de cor e sem
    "municao": [("funda, bala comum", 0x6100, 1, ("SLNG01", "BULL01"), PELE), ("funda, bala 05", 0x6100, 1, ("SLNG01", "BULL05"), PELE),
                ("besta, virote comum", 0x6100, 1, ("XBOW01", "BOLT01"), PELE), ("besta, virote 03", 0x6100, 1, ("XBOW01", "BOLT03"), PELE), ("funda, bala 05", 0x6101, 1, ("SLNG01", "BULL05"), PELE)],
}


def arquivos(jogo):
    """{nome no override: bytes} dos 16 corpos"""
    f = pm.g.Fonte(jogo)
    lista, inis, bams = [], {}, {}
    if not pm.acrescentar(f, lista, inis, bams):
        raise SystemExit(2)
    return {f"{n}.BAM": pm.g.le(f, o) for n, o in bams.items()} | {f"{n:04X}.INI": t.replace("\n", "\r\n").encode("latin1") for n, t in inis.items()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--so-folha", action="store_true")
    ap.add_argument("--instalado", action="store_true", help="os 16 corpos ja estao no jogo (modelos_por_cima.py)")
    o = ap.parse_args(argv)
    copia = o.copia.resolve()
    if not copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    pc.CASOS, pc.JUNTOS = CASOS, 1
    pc.LUGAR = {**pc.LUGAR, "UVVC": "SLOT_ARMOR", "UVVM": "SLOT_ARMOR", "BULL": "SLOT_AMMO", "BOLT": "SLOT_AMMO", "FORC": "SLOT_AMMO", "Z0BU": "SLOT_AMMO", "XBUL": "SLOT_AMMO"}
    pc.LIVRES = {**pc.LIVRES, COURO: "LEAT01", MALHA: "CHAN01", MANTO: "CLCK15"}
    pede = [str(copia), str(o.destino), "--casos", o.casos]
    if o.so_folha:
        return pc.main([*pede, "--so-folha"])
    novos = {} if o.instalado else arquivos(copia)
    ja = {x.name.upper() for x in (copia / "override").iterdir()} & set(novos)
    if ja:
        ap.error(f"ja existe no override: {sorted(ja)[:5]}")
    try:
        for n, b in novos.items():
            (copia / "override" / n).write_bytes(b)
        return pc.main([*pede, "--base", str(o.base), "--equipe", str(o.equipe)])
    finally:
        for n in novos:
            (copia / "override" / n).unlink(missing_ok=True)


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
