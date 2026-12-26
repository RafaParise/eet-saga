#!/usr/bin/env python3
"""provar_dardo_halfling.py - P191, parte 2 do passivas_racas.tph, numa COPIA: +1 no acerto do halfling com dardo, lido na ficha que o JOGO mostra (pc-linux, 25/12/2026).

Cinco fichas iguais, so a raca e a arma mudam. O humano com a mesma arma e a regua; a funda ja tinha o +1 antes do conserto; o elfo com dardo nao pode ganhar nada.
Uso: python3 provar_dardo_halfling.py COPIA DESTINO [--so-comparar]      1 partida, ~1 min. Num jogo SEM o conserto tem de sair 1.
Saida 0 = como a regra; 1 = diferente; 2 = falta prova.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import provar_risco as r

p, v = r.p, r.v
EQUIPE = Path.home() / "Jogos/_fotos-provas/corpos/base-a"  # so para ter uma ficha de guerreiro criado
HUMANO, ELFO, HALFLING, GUERREIRO = 1, 2, 5, 2
DARDO, FUNDA = (("DART01", 9),), (("SLNG01", 9), ("BULL01", 13))
CASOS = (("halfling dardo", HALFLING, DARDO), ("humano dardo", HUMANO, DARDO), ("elfo dardo", ELFO, DARDO), ("halfling funda", HALFLING, FUNDA), ("humano funda", HUMANO, FUNDA))
REGRA = (("halfling dardo", "humano dardo", 1), ("elfo dardo", "humano dardo", 0), ("halfling funda", "humano funda", 1))  # quem, contra quem, quantos pontos melhor
MEDE = r"""
function uvMede(i)
  local f = characters[currentID]
  uvLog('MEDE ' .. i .. ' |' .. tostring(f.THAC0.current) .. '|' .. (tostring(f.THAC0.details):gsub('[\r\n]+', '; ')) .. '|')
end
"""


def ficha(molde, raca, itens):
    """o guerreiro de nivel 1 sem magias nem efeitos, com a arma na mao"""
    b = bytearray(molde)
    struct.pack_into("<I", b, 0x18, 0)
    struct.pack_into("<HH", b, 0x24, 8, 8)
    b[0x52], b[0x53] = 20, 1
    b[0x234:0x237] = bytes((1, 1, 0))
    struct.pack_into("<I", b, 0x244, 0x40000000)
    b[0x238:0x23F] = bytes((10, 0, 10, 10, 10, 10, 10))  # forca, forca/100, inteligencia, sabedoria, destreza, constituicao, carisma
    b[0x272], b[0x273] = raca, GUERREIRO
    for conta in (0x2A4, 0x2C0, 0x2C8):
        struct.pack_into("<I", b, conta, 0)
    vagas, = struct.unpack_from("<I", b, 0x2B8)
    b[vagas:vagas + 76] = b"\xff" * 76
    struct.pack_into("<HH", b, vagas + 76, 0, 0)  # primeira arma escolhida
    struct.pack_into("<II", b, 0x2BC, len(b), len(itens))
    for i, (nome, lugar) in enumerate(itens):
        b += nome.encode().ljust(8, b"\0") + struct.pack("<HHHHI", 0, 20, 0, 0, 1)
        struct.pack_into("<H", b, vagas + 2 * lugar, i)
    return bytes(b)


def fases():
    out = [(1500, "uvLog('comeca')")]
    for i in range(len(CASOS)):
        out += [(900, f"e:SelectEngine(characterScreen) Infinity_OnPortraitLClick({i + 1})"), (700, f"uvMede({i})")]
    return out + [(600, "uvLog('fim')")]


def ler(log):
    return {CASOS[int(i)][0]: (int(n), det) for i, n, det in re.findall(r"UVREF MEDE (\d) \|(-?\d+)\|(.*)\|", log)}


def julgar(med):
    """[(certo? ou None, texto)]; acerto menor e melhor"""
    out = []
    for quem, contra, pontos in REGRA:
        if quem not in med or contra not in med:
            out.append((None, f"{quem}: nao foi medido"))
        else:
            tem = med[contra][0] - med[quem][0]
            out.append((tem == pontos, f"{quem} {med[quem][0]}, {contra} {med[contra][0]}: {tem:+} ponto(s), a regra da {pontos:+}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.so_comparar:
        reg, molde = next(x for x in v.criados(v.gam_de(EQUIPE).read_bytes()) if x[1][0x273] == GUERREIRO)
        base = o.destino / "base"
        r.shutil.rmtree(base, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(v.montar(gam.read_bytes(), [(reg, ficha(molde, raca, itens)) for _, raca, itens in CASOS]))
        jogo = " ".join(f"log:UVREF.MEDE.{i} foto:f{i}" for i in range(len(CASOS))) + " log:UVREF.fim"
        for z in p.rodar(o.copia, o.destino, {"dardo": fases()}, {"dardo": jogo}, base=base, juntos=1, extra=MEDE).values():
            print(*(y for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
    log = o.destino / "dardo/jogo.log"
    med = ler(log.read_text(errors="replace") if log.exists() else "")
    for quem, (n, det) in med.items():
        print(f"{quem:15} {n:3}  {det}")
    contas = julgar(med)
    for ok, texto in contas:
        print(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {texto}")
    return 2 if any(ok is None for ok, _ in contas) else int(not all(ok for ok, _ in contas))


if __name__ == "__main__":
    sys.exit(main())
