#!/usr/bin/env python3
"""provar_liia.py - P176 (e P175, T2), numa COPIA: depois de Sarevok, a Liia solta magia nos duques e o palacio vira batalha? (pc-linux, 26/12/2026)

Relato: Endless BG1 + Stratagems; se a instalacao sorteia para ela o kit invocador (dw#mg400 com o gatilho dw#tg21), o gatilho dispara sem conferir lado. O sorteio e por INSTALACAO: uma montagem nova pode mudar.
  como-esta    a ficha deste jogo
  invocadora   CONTROLE: a mesma, com o roteiro e o gatilho do relato. Diz se a prova pegaria o defeito
Uso: ~/.cache/eet-vaga.sh python3 provar_liia.py COPIA DESTINO [--so-comparar]      2 partidas de ~2 min. OLHAR AS FOTOS.
Saida 0 = como esta, ninguem fica hostil nem morre; 1 = fica; 2 = falta prova. O controle so informa.
"""
import argparse
import re
import struct
import sys
import zlib
from pathlib import Path

import provar_saidas as q

p, E = q.p, q.E
CASOS, DUQUES = ("como-esta", "invocadora"), ("liia", "eltan")  # Belt nao fica no salao depois de Sarevok
HOSTIL = 200  # EVILCUTOFF


def invocadora(d):
    """o que o relato descreve: dw#mg400 no lugar do roteiro sorteado, e dw#tg21 no lugar do gatilho dele"""
    d, a = re.subn(rb"(?i)dw#mg\d{3}", b"DW#MG400", d)
    d, b = re.subn(rb"(?i)dw#tg\d+\0*", lambda m: b"DW#TG21".ljust(len(m[0]), b"\0")[:max(len(m[0]), 7)], d)
    if not a or not b:
        raise ValueError("a ficha nao tem roteiro ou gatilho do Stratagems para trocar")
    return d


def areas(sav):
    """{nome: bytes} de um BALDUR.SAV"""
    o, out = 8, {}
    while o < len(sav):
        n, = struct.unpack_from("<I", sav, o)
        nome = sav[o + 4:o + 4 + n].split(b"\0")[0].decode("latin-1").lower()
        _cheio, k = struct.unpack_from("<II", sav, o + 4 + n)
        out[nome] = zlib.decompress(sav[o + 12 + n:o + 12 + n + k])
        o += 12 + n + k
    return out


def gente(are):
    """[(nome de roteiro, lado, morto?)] de quem esta na area salva"""
    t = lambda b: b.split(b"\0")[0].decode("latin-1").lower()  # noqa: E731
    o, n = struct.unpack_from("<I", are, 0x54)[0], struct.unpack_from("<H", are, 0x58)[0]
    for i in range(n):
        a, k = struct.unpack_from("<II", are, o + 272 * i + 0x88)
        c = are[a:a + k]
        if c[:4] == b"CRE ":
            yield t(c[0x280:0x2A0]), c[0x270], bool(struct.unpack_from("<I", c, 0x20)[0] & 0x800)


def fases():
    out = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"),
           (12000, " ".join(E(x) for x in ('SetGlobal("Chapter","GLOBAL",7)', 'SetGlobal("EnteredPalace","GLOBAL",1)', 'SetGlobal("SPRITE_IS_DEADSarevok","GLOBAL",1)')) + " uvC:MoveToArea('BG0108')"),
           (4000, E('ActionOverride(Player1,JumpToPoint([640.420]))')), (3000, "game:SelectAll() game:CenterOnGroupLeader() uvLog('chegou')")]
    out += [(2500, "uvSegue(true)")] * 4 + [(500, "uvLog('meio')")] + [(2500, "uvSegue(true)")] * 8
    return out + [(9000, "game:SelectAll() game:CenterOnGroupLeader() " + E("SaveGame(1)")), (500, "uvLog('salvo')"), (8000, "uvLog('fim')")]


def julgar(pessoas):
    """(certo? ou None, texto)"""
    if not pessoas or not all(any(n == d for n, _l, _m in pessoas) for d in DUQUES):
        return None, f"falta {'o save' if not pessoas else 'Liia ou Eltan na area salva'}"
    ruim = sorted({f"{n} {'morto' if m else 'hostil'}" for n, lado, m in pessoas if (m or lado >= HOSTIL)})
    return not ruim, "; ".join(ruim) or f"{len(pessoas)} pessoas, nenhuma hostil nem morta"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.copia.resolve().name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    if not o.so_comparar:
        f = q.achar(o.copia.resolve() / "override", "liia.cre")
        antes = f.read_bytes()
        try:
            for c in CASOS:
                f.write_bytes(invocadora(antes) if c == "invocadora" else antes)
                passos = "log:UVREF.chegou foto:chegou log:UVREF.meio foto:meio log:UVREF.salvo foto:salvo saves:fim,0 log:UVREF.fim"
                for z in p.rodar(o.copia.resolve(), o.destino, {c: fases()}, {c: passos}, base={c: p.BASE}, juntos=1, extra=q.TELA).values():
                    print(f"== {c}", *(y[:200] for y in z if y.startswith(("FALA", "ERRO", "nao"))), sep="\n   ")
        finally:
            f.write_bytes(antes)
    r = {}
    for c in CASOS:
        s = max((x for x in (o.destino / c / "fim").rglob("*") if x.name.lower() == "baldur.sav" and x.parent.name.startswith("000000001")), key=lambda x: x.stat().st_mtime, default=None)
        are = areas(s.read_bytes()).get("bg0108.are") if s else None
        r[c] = julgar(list(gente(are)) if are else [])
        print(f"{'SEM PROVA' if r[c][0] is None else 'ok' if r[c][0] else 'HOSTIL':9} {c}: {r[c][1]}")
    return 2 if r["como-esta"][0] is None else int(not r["como-esta"][0])


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
