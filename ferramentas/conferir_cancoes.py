#!/usr/bin/env python3
"""conferir_cancoes.py - P94: todo kit de bardo aprende as seis canções do Icewind Dale nos níveis do bardo comum e tem como voltar à própria? (só lê)

Confere TODA linha de bardo da KITLIST (de qualquer mod), o alto nível, a descrição e as fichas prontas (.chr).
Uso: python3 ferramentas/conferir_cancoes.py JOGO     saída 0 = sim; 1 = falta algo"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_progressao as a  # noqa: E402

DOIS, SPL = 1012, 1006
CANCOES = {2 * i + 1: f"#BARD{i + 1}" for i in range(6)}


def tabela(b):
    """[(nível, 'GA' ou 'AP', poder)]"""
    linhas = [x.split() for x in b.decode("latin-1").splitlines()]
    return [(n, c[:2].upper(), c[3:].upper()) for x in linhas[3:] for n, c in enumerate(x[1:], 1) if c[:3].upper() in ("GA_", "AP_")]


def efeitos(b):
    fx = struct.unpack_from("<I", b, 0x6A)[0]
    return [(struct.unpack_from("<H", b, o)[0], b[o + 20:o + 28].split(b"\0")[0].decode("latin-1").upper()) for o in range(fx, len(b) - 47, 48)]


def canta(pega, poder):
    """a canção que o poder põe em uso, ou None"""
    b = pega(poder, SPL)
    return next((r for op, r in efeitos(b) if op == 251), None) if b else None


def erros_da_tabela(t, pega):
    dadas, r = {p: n for n, como, p in t if como == "GA"}, []
    r += [f"{p} no nível {dadas.get(p)}, e não no {n}" for n, p in CANCOES.items() if dadas.get(p) != n]
    propria = next((s for _, como, p in t if como == "AP" and (s := canta(pega, p))), None)
    if propria and not any(n == 1 and canta(pega, p) == propria for p, n in dadas.items()):
        r.append(f"nenhum poder do 1º nível volta à canção própria ({propria})")
    r += [f"{p}: poder que não existe" for p in dadas if not pega(p, SPL)]
    return r


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    x, r = a.Auditoria(Path(sys.argv[1])), []
    kits = [z for z in (y.split() for y in x.k.pega("KITLIST", DOIS).decode("latin-1").splitlines()[3:]) if len(z) > 8 and z[8] == "5"]
    for z in kits:
        r += [f"{z[1]}: {e}" for e in erros_da_tabela(tabela(x.k.pega(z[5].upper(), DOIS)), x.k.pega)]
        if "Não conhece automaticamente" in (x.texto(int(z[4])) or "") or "seis canções" not in (x.texto(int(z[4])) or ""):
            r.append(f"{z[1]}: a descrição não diz que ele aprende as seis")
    r += [f"bardo sem kit: {e}" for e in erros_da_tabela(tabela(x.k.pega("CLABBA01", DOIS)), x.k.pega)]
    if (146, "#BARD7A") in efeitos(x.k.pega("SPCL920", SPL)) or not x.k.pega("#BARD7", SPL):
        r.append("SPCL920: a Canção Melhorada não deixa o poder que volta a ela")
    fichas = [p for p in Path(sys.argv[1], "characters").iterdir() if p.suffix.lower() == ".chr"]
    n = 0
    for p in fichas:
        b = p.read_bytes()
        c = b[struct.unpack_from("<I", b, 0x28)[0]:]
        if c[0x273] == 5 and struct.unpack_from("<H", c, 0x246)[0] in (0x400D, 0x400E, 0x400F):
            o, q = struct.unpack_from("<II", c, 0x2A0)
            tem = {c[o + 12 * i:o + 12 * i + 8].split(b"\0")[0].decode("latin-1").upper() for i in range(q)}
            n += 1
            if "#BARD1" not in tem or not any(t.startswith("UVBAR") for t in tem) or len(c) != struct.unpack_from("<I", b, 0x2C)[0]:
                r.append(f"{p.name}: ficha pronta sem as canções do 1º nível")
    print("\n".join(r) or f"canções: {len(kits)} kits de bardo, o bardo sem kit e {n} ficha(s) pronta(s), tudo certo")
    return int(bool(r))


if __name__ == "__main__":
    sys.exit(main())
