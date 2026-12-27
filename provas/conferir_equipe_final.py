#!/usr/bin/env python3
"""conferir_equipe_final.py JOGO PASTA_DO_provar_equipe - P97: animacao, as sete cores e o equipamento de cada um dos seis, no save, contra o .chr original. So le. 0 = tudo igual."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))


def retrato(f):
    o, n = struct.unpack_from("<II", f, 0x2BC)
    return {"animacao": hex(struct.unpack_from("<I", f, 0x28)[0]), "cores": tuple(f[0x2C:0x33]),
            "equipamento": sorted(f[o + 20 * i:o + 20 * i + 8].split(b"\0")[0].decode("latin1").upper() for i in range(n))}


def main(jogo, pasta):
    import provar_equipe as q
    ruim = 0
    for n in q.LUGAR:
        a = retrato(q.ficha_do_chr(next(x for x in (Path(jogo) / "characters").iterdir() if x.name.lower() == f"{n}.chr".lower()).read_bytes()))
        gams = q.lidos(Path(pasta) / n)
        if not gams:
            print(f"{n}: SEM SAVE")
            ruim = 1
            continue
        b = retrato(q.protagonista(max(gams, key=lambda g: struct.unpack_from("<I", g, 8)[0])))
        b["equipamento"] = [x for x in b["equipamento"] if x != "UVLIVR2"]  # o Diario de Baldur's Gate, que o jogo entrega a todos no comeco (P233)
        d = [f"{k}: {a[k]} -> {b[k]}" for k in a if a[k] != b[k]]
        ruim |= bool(d)
        print(f"{n}: " + ("; ".join(d) or f"igual: {a['animacao']}, cores {a['cores']}, {len(a['equipamento'])} itens"))
    return ruim


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
