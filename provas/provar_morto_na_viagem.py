#!/usr/bin/env python3
"""provar_morto_na_viagem.py - o convidado que morre antes da viagem ao Icewind Dale vai e volta com a equipe? numa CÓPIA com o 1650 (P283; univo-core, 26/12/2026)

É a provar_ida_ao_vale.py do pc-linux (dois convidados, sem familiares) com a Dynaheir, 8ª da equipe, morta antes da conversa com o mago; o UVT4, um dos seis, morre junto, como controle.
Decisão do Rafael (26/12): o convidado NÃO ressuscita na ida; o corpo segue com a equipe e tem de dar para ressuscitar.
Uso: python3 provar_morto_na_viagem.py COPIA DESTINO [--segunda] [--so-comparar]     ~4 min
Saída 0 = na chegada e na volta ela está com a equipe, convidada e morta, uma vez só no save; 1 = não; 2 = sem prova
"""
import argparse
import os
import re
import struct
import sys
from pathlib import Path

import provar_ida_ao_vale as ida

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import convidados  # noqa: E402

MORTA, CONTROLE, VIVO = "DYNAHEIR", "UVT4", "MINSC"
extras_dele = ida.extras


def extras(*a, **k):
    fs = extras_dele(*a, **k)
    return [*fs[:-1], (7000, " ".join(ida.r.eval_(f'Kill("{q}")') for q in (MORTA, CONTROLE)) + " " + fs[-1][1])]


def ler(save):
    """{nome: [(dentro da equipe?, área, aliança, morto?, itens)]}"""
    g = ida.v.gam_de(save).read_bytes()
    r = {}
    for dentro, desloc in ((True, 0x20), (False, 0x30)):
        o, n = struct.unpack_from("<II", g, desloc)
        for q in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, q + 4)
            b = g[co:co + ct]
            nome = ida.c.txt(b[0x280:0x2A0]).upper()
            if nome in (MORTA, CONTROLE, VIVO):
                r.setdefault(nome, []).append((dentro, ida.c.txt(g[q + 0x18:q + 0x20]).upper(), b[0x270], bool(struct.unpack_from("<I", b, 0x20)[0] & 0x800), struct.unpack_from("<I", b, 0x2C0)[0]))
    return r


def comparar(lidas, areas):
    """areas = {parada: área em que a equipe está}"""
    def dela(parada):
        return [x for x in lidas[parada].get(MORTA, []) if x[2] == ida.FAMILIAR]
    if not any(x[3] and x[1] == areas["antes"] for x in dela("antes")):
        return [f"SEM PROVA: antes da viagem a {MORTA} não era uma convidada morta: {lidas['antes'].get(MORTA)}"]
    ruim = []
    for parada in ("chegada", "volta"):
        x = dela(parada)
        if len(x) != 1:
            ruim.append(f"{parada}: a {MORTA} convidada aparece {len(x)} vezes no save: {lidas[parada].get(MORTA)}")
        elif x[0][1] != areas[parada]:
            ruim.append(f"{parada}: a {MORTA} ficou em {x[0][1] or 'lugar nenhum'}, a equipe está em {areas[parada]}")
        elif not x[0][3]:
            ruim.append(f"{parada}: a {MORTA} ressuscitou sozinha")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--segunda", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.base, a.equipe = ida.BASE, ida.equipe()
    rota = ida.vi.ROTAS[a.segunda]
    if not a.so_comparar:
        if not convidados.serve(a.copia):
            print("SEM PROVA: a biblioteca dos convidados não conhece o executável da cópia")
            return 2
        os.environ["UVABRIU_SO"] = str(convidados.compilar())
        ida.extras = extras
        ida.p.jogar(a, ida.lua(rota, convidados=True, familiares=False), ida.passos(rota), 4)
    log = (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")
    lidas = {}
    for nome in ida.vi.PARADAS:
        s = ida.v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida não chegou a {nome}")
            return 2
        lidas[nome] = ler(s)
        print(nome, "(na equipe?, área, aliança, morto?, itens)", lidas[nome])
    ruim = comparar(lidas, dict(zip(ida.vi.PARADAS, (rota["de"], rota["chega"], rota["de"])))) + ["Lua: " + x for x in re.findall(r"UVREF ERRO (.*)", log)]
    print(*ruim or ["a convidada morta foi e voltou com a equipe, morta e uma vez só"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
