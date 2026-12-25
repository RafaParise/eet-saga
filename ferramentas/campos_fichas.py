#!/usr/bin/env python3
"""campos_fichas.py - P46: campo vazio ou quebrado, dos que o EEKeeper mostra, em toda ficha USADA pelo jogo (so le).

Confere: nome; raca, classe, sexo e tendencia existentes nas tabelas do jogo; vida; atributos; jogadas de protecao; roteiros, dialogo e retratos que
existem; biografia de quem entra na equipe. Ficha usada = citada por area, roteiro, dialogo ou tabela.
Excecoes com motivo: docs/campos-motivos.json ({"campo": {"ficha ou prefixo*": "motivo"}}).
Uso: python3 ferramentas/campos_fichas.py JOGO [--json ARQ] [--conferir]
--conferir: saida 1 se ha campo com defeito sem motivo.
"""
import argparse
import collections
import fnmatch
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402
from unicos_repetidos import RE_ASPAS, atores_are, textos_dlg  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
MOTIVOS = RAIZ / "docs/campos-motivos.json"
VAZIOS = {"", "none"}
HUMANOIDE = range(1, 8)  # raca jogavel


def res(b):
    return b.split(b"\0")[0].decode("latin-1").strip().lower()


def ids(l, nome):
    return {int(m[1], 0) for m in re.finditer(r"^\s*(0x[0-9a-fA-F]+|\d+)\s+\S", l.ler(nome, "ids").decode("latin-1"), re.M)}


def usadas(l):
    cita = set()
    for n in l.nomes("are"):
        d = l.ler(n, "are")
        if d[:8] == b"AREAV1.0":
            cita |= atores_are(d)
    for n in l.nomes("bcs"):
        cita |= {x.lower() for x in RE_ASPAS.findall(l.ler(n, "bcs").decode("latin-1"))}
    for n in l.nomes("dlg"):
        cita |= {x.lower() for x in RE_ASPAS.findall(textos_dlg(l.ler(n, "dlg")))}
    for n in l.nomes("2da"):
        cita |= set(l.ler(n, "2da").decode("latin-1").lower().split())
    return cita & set(l.nomes("cre"))


def examinar(d, tab, tem, txt, recrutavel=False):
    """[(campo, valor)] com defeito numa ficha"""
    out = []
    longo, curto = struct.unpack_from("<ii", d, 8)
    if not (txt(longo) or txt(curto)):
        out.append(("nome", ""))
    ea, geral, raca, classe, _esp, sexo = d[0x270:0x276]
    for campo, x in (("raca", raca), ("classe", classe), ("sexo", sexo), ("tendencia", d[0x27B])):
        if x not in tab[campo] or x == 0 and campo in ("raca", "classe", "sexo"):
            out.append((campo, x))
    vida, maxima = struct.unpack_from("<HH", d, 0x24)
    if not maxima:
        out.append(("vida", f"{vida}/{maxima}"))
    if raca in HUMANOIDE:
        a = [d[p] for p in (0x238, 0x23A, 0x23B, 0x23C, 0x23D, 0x23E)]
        if min(a) == 0:
            out.append(("atributos", a))
        if not any(d[0x54:0x59]):
            out.append(("protecao", list(d[0x54:0x59])))
    for campo, ext, posicoes in (("roteiro", "bcs", (0x248, 0x250, 0x258, 0x260, 0x268)), ("dialogo", "dlg", (0x2CC,)), ("retrato", "bmp", (0x34, 0x3C))):
        for p in posicoes:
            r = res(d[p:p + 8])
            if r not in VAZIOS and r not in tem[ext] and not (ext == "bcs" and r in tem["bs"]):
                out.append((campo, r))
    if recrutavel:
        bio, = struct.unpack_from("<i", d, 0xA4 + 4 * 74)  # a 75a fala do conjunto e a biografia
        if not (txt(bio) or "").strip():
            out.append(("biografia", bio))
    return out


def motivo(motivos, campo, ficha):
    return next((m for k, m in motivos.get(campo, {}).items() if fnmatch.fnmatch(ficha, k)), None)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    tab = {"raca": ids(l, "race"), "classe": ids(l, "class"), "sexo": ids(l, "gender"), "tendencia": ids(l, "align") | ids(l, "alignmen")}
    tem = {e: set(l.nomes(e)) for e in ("bcs", "dlg", "bmp")}
    tem["bs"] = {f.stem.lower() for q in ("scripts", "override") if (a.jogo / q).is_dir() for f in (a.jogo / q).iterdir() if f.suffix.lower() == ".bs"}
    juntam = set(l.ler("pdialog", "2da").decode("latin-1").lower().split()) | set(l.ler("bgdialog", "2da").decode("latin-1").lower().split())
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.is_file() else {}
    achados, com = collections.defaultdict(list), 0
    fichas = sorted(usadas(l))
    for n in fichas:
        d = l.ler(n, "cre")
        if d[:8] != b"CRE V1.0":
            continue
        for campo, x in examinar(d, tab, tem, l.txt, res(d[0x280:0x2A0]) in juntam):
            if motivo(motivos, campo, n):
                com += 1
            else:
                achados[campo].append((n, x))
    print(f"{len(fichas)} fichas usadas; com defeito e motivo: {com}; sem motivo:", {k: len(v) for k, v in achados.items()} or 0)
    for k, v in achados.items():
        print(f"  {k}:", ", ".join(f"{n}={x}" for n, x in v[:12]))
    if a.json:
        a.json.write_text(json.dumps(achados, ensure_ascii=False), encoding="utf-8")
    return int(a.conferir and bool(achados))


if __name__ == "__main__":
    sys.exit(main())
