#!/usr/bin/env python3
"""conferir_municao.py - o pacote da municao pegou MESMO neste jogo? So leitura, nenhuma partida (pc-linux, 28/12/2026)

O pacote troca numeros de tiro lidos do jogo em que foi gerado; instalado noutra montagem, item nenhum muda e o WeiDU nao avisa. Aqui cada arma de arremesso, bala, flecha e seta e lida ja instalada.
Uso: python3 conferir_municao.py JOGO      saida 0 = tudo na cor; 1 = diz item e motivo
"""
import re
import struct
import sys
from pathlib import Path

import arremesso_na_cor as a
import flecha_na_cor as f


def tiros(b):
    o, n = struct.unpack_from("<IH", b, 0x64)
    return {struct.unpack_from("<H", b, o + 56 * i + 0x2A)[0] for i in range(n) if b[o + 56 * i] == 2 or b[0x1C] in (5, 14, 31)}


def falhas(j):
    ids, itens, out = f.projeteis(j), j.nomes(f.cb.ITM), []
    out += [f"{n}: " + ("tiro que nao aparece no ar" if v[0] in a.SEM_DESENHO else "arremesso ainda com o tiro antigo") for n, v in a.armas(j)[0].items()]
    for tipo in (f.FLECHA, f.VIROTE):
        for n, c in f.cores(j, tipo).items():
            if c and {17, 18} - set(a.cores(j.pega(n, f.cb.ITM))):
                out.append(f"{n}: sem cor na corda")
    tph = Path(__file__).with_name("bala_na_cor.tph").read_text(encoding="utf-8").split("uv_bala BEGIN")[1].split("END")[0]
    for n, cor in re.findall(r"~(\w+)~ => (\d+)", tph):
        if n.upper() in itens and a.cores(j.pega(n.upper(), f.cb.ITM)).get(16) != int(cor):
            out.append(f"{n.upper()}: bala sem a cor {cor}")
    for n in itens:
        b = j.pega(n, f.cb.ITM)
        for t in tiros(b) if len(b) > 0x72 else ():
            nome = ids.get(t, "")
            if re.fullmatch(r"UV(A|T|BL|HAMT)\d+", nome):
                ve = a.pro(j, nome)[0x104:0x10C].split(b"\0")[0].decode("latin1").upper()
                if not ve or (ve, f.cb.BAM) not in j.k.r and f"{ve}.BAM" not in j.k.ov:
                    out.append(f"{n}: o tiro {nome} nao tem desenho")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2 or "-h" in sys.argv:
        sys.exit(print(__doc__) or 2)
    ruins = falhas(f.cb.Jogo(Path(sys.argv[1]), f.EET))
    print(*ruins, f"{len(ruins)} falha(s)", sep="\n")
    sys.exit(bool(ruins))
