#!/usr/bin/env python3
"""vozes_mudas.py - P78: falas dos mods de personagem que pedem um som que o jogo nao tem, e onde esse som esta no pacote (so le)

  python3 ferramentas/vozes_mudas.py ANTES DEPOIS [--mods PASTA_DOS_PACOTES] [--json ARQ]
ANTES e DEPOIS = a mesma instalacao sem e com os mods (os registros .p78-MOD-N.log dizem de quem e cada fala nova).
Conta NOMES de som, nao falas: um som de silencio repetido em 170 falas e um nome so. Para cada nome: no pacote (e em que pasta: componente
opcional ou outra lingua) ou em lugar nenhum. Saida 0 = nenhuma muda; 1 = ha mudas.
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import historia_intacta as H  # noqa: E402

SOM = {".wav", ".ogg", ".acm"}


def donos(depois):
    """[(ate que numero de fala, mod)] em ordem"""
    fim = []
    for f in depois.glob(".p78-*.log"):
        m = re.findall(r"dialog\.tlk\] created, (\d+)", f.read_bytes().decode("latin-1"))
        if m:
            fim.append((int(m[-1]), re.sub(r"-\d+$", "", f.name[5:-4])))
    return sorted(fim)


def mudas(antes, depois):
    """{mod: {som: quantas falas}} do que falta"""
    tem = {p.stem.upper() for p in (depois / "override").iterdir() if p.suffix.lower() == ".wav"} | {x for x, t in H.Jogo(depois).r if t == 4} \
        | {p.stem.upper() for p in depois.glob("lang/*/sounds/*")}
    d, n0 = (depois / "lang/pt_BR/dialog.tlk").read_bytes(), len(H.tlk(antes / "lang/pt_BR/dialog.tlk"))
    n, = struct.unpack_from("<I", d, 10)
    fim, out = donos(depois), collections.defaultdict(collections.Counter)
    for i in range(n0, n):
        s = H.nome8(d[18 + 26 * i + 2:18 + 26 * i + 10])
        if s and s.upper() not in tem:
            out[next((x for k, x in fim if i < k), "?")][s.upper()] += 1
    return out


def no_pacote(mods):
    """{som: {pastas onde ele esta}}"""
    out = collections.defaultdict(set)
    for p in mods.rglob("*"):
        if p.suffix.lower() in SOM:
            out[p.stem.upper()].add(str(p.parent.relative_to(mods)))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("antes", type=Path)
    p.add_argument("depois", type=Path)
    p.add_argument("--mods", type=Path, default=Path.home() / ".cache/eet-p78/mods")
    p.add_argument("--json", type=Path)
    a = p.parse_args()
    m, onde = mudas(a.antes, a.depois), no_pacote(a.mods)
    for mod, sons in m.items():
        pastas = collections.Counter(x for s in sons for x in onde.get(s, ()))
        fora = sorted(s for s in sons if s not in onde)
        print(f"{mod}: {len(sons)} sons, {sum(sons.values())} falas; fora do pacote {len(fora)} {fora[:8]}")
        for q, k in pastas.most_common(4):
            print(f"    {k} em {q}")
    if a.json:
        a.json.write_text(json.dumps({k: {s: [n, sorted(onde.get(s, ()))] for s, n in v.items()} for k, v in m.items()}, ensure_ascii=False, indent=1))
    return 1 if m else 0


if __name__ == "__main__":
    sys.exit(main())
