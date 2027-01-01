#!/usr/bin/env python3
"""provar_levanta_onde.py - "Levantar os Mortos" levanta os quatro da equipe neste save? Numa CÓPIA (P283; univo-core, 01/01/2027)

Os quatro (Player2 a Player5) morrem como na provar_ressuscita_pacotes.py e cada um recebe a magia forçada pelo Player1. Serve para trocar UMA coisa por vez: o save, a biblioteca dos convidados, ou a área em que morrem (--area leva os cinco para lá antes), as variáveis globais (--globais-de) ou os convidados (--sem-convidados).
Uso: ~/.cache/eet-vaga.sh python3 provar_levanta_onde.py COPIA SAVE DESTINO [--convidados] [--area ID1006,500,400] [--magia SPPR712] [--so-comparar]      ~2 min
Saída 0 = os quatro voltam; 1 = algum não volta (a linha diz a raça de cada um); 2 = sem prova
"""
import argparse
import itertools
import os
import re
import shutil
import struct
import sys
from pathlib import Path

import provar_morto_na_viagem as m

ida = m.ida
VAGAS = (2, 3, 4, 5)


def lua(magia, area=None, globais=()):
    ev = ida.r.eval_
    fs = [(1500, " ".join(ev(f'SetGlobal("{k}","GLOBAL",{v})') for k, v in lote)) for lote in itertools.batched(globais, 12)]
    if area:
        nome, x, y = area.split(",")
        fs += [(9000, " ".join(ev(f'ActionOverride(Player{v},LeaveAreaLUA("{nome}","",[{x}.{y}],0))') for v in (1, *VAGAS)))]
    fs += [(6000, " ".join(ev(f"ActionOverride(Player{v},Kill(Myself))") for v in VAGAS)), (4000, ev("SaveGame(1)")), (500, "uvLog('morreu.')")]
    fs += [(9000, ev(f'ActionOverride(Player1,ReallyForceSpellRES("{magia}",Player{v}))')) for v in VAGAS]
    fs += [(4000, ev("SaveGame(1)")), (500, "uvLog('voltou.')"), (1000, "uvLog('fim')")]
    return ida.r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {ida.p.PRONTO}{z} end}},\n" for ms, z in fs) + "}\n"


def passos():
    return (ida.v.ABRE + "log:UVREF.morreu[.] espera:1 saves:morreu,1 log:UVREF.voltou[.] foto:voltou espera:1 saves:voltou,2 log:UVREF.fim").split()


def equipe(save):
    """{vaga: (nome, raça, morto?)}"""
    g = ida.v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    out = {}
    for q in range(o, o + 352 * n, 352):
        co, ct = struct.unpack_from("<II", g, q + 4)
        b = g[co:co + ct]
        out[struct.unpack_from("<H", g, q + 2)[0] + 1] = (ida.c.txt(b[0x280:0x2A0]), b[0x272], bool(struct.unpack_from("<I", b, 0x20)[0] & 0x800))
    return out


def globais(save):
    b = ida.v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", b, 0x38)
    return {ida.c.txt(b[q:q + 32]): struct.unpack_from("<i", b, q + 0x28)[0] for q in range(o, o + 84 * n, 84)}


def sem_convidados(save, destino):
    """cópia do save com os convidados (lista de familiares) virados gente comum, fora da equipe"""
    novo = destino.with_name(destino.name + "-base") / save.name  # fora do destino: a partida o apaga ao começar
    shutil.copytree(save, novo, dirs_exist_ok=True)
    arq = ida.v.gam_de(novo)
    b = bytearray(arq.read_bytes())
    o, n = struct.unpack_from("<II", b, 0x30)
    for q in range(o, o + 352 * n, 352):
        co, = struct.unpack_from("<I", b, q + 4)
        if co and b[co + 0x270] == ida.FAMILIAR:
            b[co + 0x270] = 128
    arq.write_bytes(b)
    return novo


def area_do_primeiro(save):
    """onde está o Player1, que não morre (a do cabeçalho do save é a da região: ID0000 com a equipe na ID1006)"""
    g = ida.v.gam_de(save).read_bytes()
    o, = struct.unpack_from("<I", g, 0x20)
    return ida.c.txt(g[o + 0x18:o + 0x20]).upper()


def julgar(morreu, voltou):
    """(saída, linhas)"""
    vivos = [v for v in VAGAS if v not in morreu or not morreu[v][2]]
    if vivos or set(VAGAS) - set(voltou):
        return 2, [f"SEM PROVA: não morreram, ou faltam no save, as vagas {vivos or sorted(set(VAGAS) - set(voltou))}"]
    linhas = [f"vaga {v}: {morreu[v][0]}, raça {morreu[v][1]}: {'continua morto' if voltou[v][2] else 'voltou'}" for v in VAGAS]
    return int(any(voltou[v][2] for v in VAGAS)), linhas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("save", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--convidados", action="store_true")
    ap.add_argument("--magia", default="SPPR504")
    ap.add_argument("--area")
    ap.add_argument("--globais-de", type=Path, help="põe na partida as variáveis globais deste save que forem diferentes")
    ap.add_argument("--so", default="", help="com --globais-de: só as que casam com esta expressão regular")
    ap.add_argument("--menos", default="$^", help="com --globais-de: tira as que casam")
    ap.add_argument("--sem-convidados", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.copia.name.startswith("_prova"):
        sys.exit("só em cópia _prova-*")
    if not a.so_comparar:
        os.environ.pop("UVABRIU_SO", None)
        if a.convidados:
            os.environ["UVABRIU_SO"] = str(m.convidados.compilar())
        base, quer = a.save, ()
        if a.globais_de:
            hoje = globais(a.save)
            quer = [(k, v) for k, v in globais(a.globais_de).items() if hoje.get(k) != v and "TIMER" not in k and re.search(a.so, k) and not re.search(a.menos, k)]
            print(len(quer), "variáveis globais trocadas:", *(k for k, _ in quer[:60]))
        if a.sem_convidados:
            base = sem_convidados(a.save, a.destino)
        try:
            ida.p.jogar(argparse.Namespace(copia=a.copia, destino=a.destino, base=base, equipe=ida.equipe()), lua(a.magia, a.area, quer), passos(), 4)
        except SystemExit as e:  # cópia ocupada sai com 1, que aqui quer dizer "não voltou" (01/01/2027)
            print("SEM PROVA: a partida não aconteceu:", e)
            return 2
    s = [ida.v.ultimo(a.destino / "partida" / x) for x in ("morreu", "voltou")]
    if not all(s):
        print("SEM PROVA: falta save")
        return 2
    saida, linhas = julgar(*map(equipe, s))
    onde = {area_do_primeiro(x) for x in s}
    print("área:", *sorted(onde))
    if a.area and onde != {a.area.split(",")[0].upper()}:
        print("SEM PROVA: a viagem não aconteceu")
        return 2
    print(*linhas, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
