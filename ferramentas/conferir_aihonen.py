#!/usr/bin/env python3
"""conferir_aihonen.py - P161: a Lâmina de Aihonen (JHOSWD2 e JHOSWD3) dá +5 sempre, no arquivo e na descrição? (só lê)
Uso: python3 ferramentas/conferir_aihonen.py JOGO     saída 0 = sim; 1 = não"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_itens_texto as t  # noqa: E402
import auditar_progressao as a  # noqa: E402


def erros(nome, b, texto, vida):
    r = []
    d, e = t.dado(b), t.texto(texto)
    if (d["Acerto"], d["Dano"], struct.unpack_from("<I", b, 0x60)[0]) != (5, (1, 8, 5), 5):
        r.append(f"{nome}: arquivo com acerto {d['Acerto']}, dano {d['Dano']}")
    if (e.get("Acerto"), e.get("Dano")) != (5, (1, 8, 5)):
        r.append(f"{nome}: texto com acerto {e.get('Acerto')}, dano {e.get('Dano')}")
    fx = struct.unpack_from("<I", b, 0x6A)[0]
    efeitos = [struct.unpack_from("<HBBiiB", b, o) for o in range(fx, len(b) - 47, 48)]
    if not any(op == 18 and valor == vida and quando == 2 for op, _a, _p, valor, _m, quando in efeitos):
        r.append(f"{nome}: sem os {vida} pontos de vida enquanto empunhada")
    if not re.search(rf"^– Pontos de Vida Máximos: \+{vida}$", texto.replace("\r", ""), re.M):
        r.append(f"{nome}: a linha dos pontos de vida não diz +{vida}")
    if "Dinneshere\n" in texto.replace("\r", "").split("ESTATÍSTICAS")[-1]:
        r.append(f"{nome}: os números ainda dependem do lago")
    return r


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    x, r = a.Auditoria(Path(sys.argv[1])), []
    for nome, vida in (("JHOSWD2", 5), ("JHOSWD3", 10)):
        b = x.k.pega(nome, a.ITM)
        r += erros(nome, b, x.texto(struct.unpack_from("<i", b, 0x54)[0]) or "", vida)
    print("\n".join(r) or "Aihonen: +5 sempre nas duas lâminas, no arquivo e na descrição")
    return int(bool(r))


if __name__ == "__main__":
    sys.exit(main())
