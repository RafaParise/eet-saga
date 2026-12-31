#!/usr/bin/env python3
"""nomes_nos_saves.py - P389, P392 e P394: que nomes de recurso (feitico, item, criatura) os saves citam. So le.

Le o .gam e, por dentro do .sav, cada area e loja guardada. Conta todo pedaco de 2 a 8 letras com cara de nome: na duvida, conta como citado.
Uso: python3 ferramentas/nomes_nos_saves.py PASTA... [--json ARQ]      PASTA = a do jogo, ou qualquer uma acima dos saves
Saida 0 = leu todos; 1 = algum save nao abriu (aparece o nome); 2 = nenhum save
"""
import argparse
import concurrent.futures as cf
import json
import os
import re
import struct
import sys
import zlib
from pathlib import Path

NOME = re.compile(rb"[A-Za-z0-9_#!$&@~'+\-]{2,8}")


def nomes(dados):
    """nomes em minusculas; uma sequencia mais longa que 8 (campo cheio colado no seguinte) conta em cada posicao"""
    out = {x.lower().decode() for x in NOME.findall(dados)}
    for m in re.finditer(rb"[A-Za-z0-9_#!$&@~'+\-]{9,}", dados):
        t = m[0].lower().decode()
        out |= {t[i:i + k] for i in range(len(t) - 1) for k in range(2, 9) if i + k <= len(t)}
    return out


def dentro(sav):
    """[(nome do arquivo, conteudo)] de um .sav"""
    if sav[:8] != b"SAV V1.0":
        raise ValueError("nao e SAV V1.0")
    o, out = 8, []
    while o < len(sav):
        n = struct.unpack_from("<I", sav, o)[0]
        nome = sav[o + 4:o + 4 + n].split(b"\0")[0].decode("latin1")
        _, k = struct.unpack_from("<II", sav, o + 4 + n)
        o += 12 + n
        if o + k > len(sav):
            raise ValueError(f"{nome} passa do fim")
        out.append((nome, zlib.decompress(sav[o:o + k])))
        o += k
    return out


def do_save(pasta):
    """nomes que um save cita"""
    out = set()
    for f in Path(pasta).iterdir():
        if f.suffix.lower() == ".gam":
            out |= nomes(f.read_bytes())
        elif f.suffix.lower() == ".sav":
            for nome, d in dentro(f.read_bytes()):
                if not nome.lower().endswith((".tot", ".toh")):
                    out |= nomes(d)
    return out


def saves(raizes):
    """pastas com um .gam dentro de save, mpsave, bpsave...; as copias de prova e os guardados do WeiDU nao contam"""
    out = []
    for r in raizes:
        for p, ds, fs in os.walk(r):
            ds[:] = [d for d in ds if d.lower() not in ("override", "backup", "weidu_external", "data", "movies", "lang") and not d.startswith("_prova")]
            if any(f.lower() == "baldur.gam" for f in fs) and "save" in Path(p).parent.name.lower():
                out.append(Path(p))
    return sorted(set(out))


def _um(p):
    try:
        return str(p), do_save(p), None
    except Exception as e:  # noqa: BLE001
        return str(p), set(), str(e)


def ler(raizes):
    """({nome: numero de saves}, [(save, erro)], total)"""
    ps, conta, ruins = saves(raizes), {}, []
    with cf.ProcessPoolExecutor(max_workers=3) as ex:
        for p, ns, e in ex.map(_um, ps, chunksize=4):
            if e:
                ruins.append((p, e))
            for n in ns:
                conta[n] = conta.get(n, 0) + 1
    return conta, ruins, len(ps)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pastas", type=Path, nargs="+")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    conta, ruins, total = ler(a.pastas)
    print(f"{total} saves, {len(conta)} nomes, {len(ruins)} sem abrir")
    for p, e in ruins[:20]:
        print("  NAO ABRIU", p, e)
    if a.json:
        a.json.write_text(json.dumps(conta))
    return 2 if not total else int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
