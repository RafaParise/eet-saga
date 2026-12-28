#!/usr/bin/env python3
"""auditar_itens_texto.py - P138, P108 e P130: a descricao de cada item diz os mesmos numeros que o arquivo dele? (so le)

Confere peso, fator de velocidade, dano, bonus de acerto (PACA0/THAC0), atributo minimo e resistencias em TODOS os itens com descricao identificada.
Uso: python3 ferramentas/auditar_itens_texto.py JOGO [--md docs/ITENS-TEXTO.md] [--campo Peso]     saida 1 = ha diferenca
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_progressao as a  # noqa: E402

MOTIVOS = Path(__file__).resolve().parents[1] / "docs/itens-texto-motivos.json"

ATR = {"Força": 0x26, "Inteligência": 0x2A, "Destreza": 0x2C, "Sabedoria": 0x2E, "Constituição": 0x30, "Carisma": 0x32}
UM_BYTE = {"Inteligência", "Destreza", "Sabedoria", "Constituição"}  # o byte seguinte e outro campo (kits proibidos; pericia): lido junto dava 512 e 32786
ARMA = {5, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 29, 30, 31, 57, 69}  # tipos de item que se empunham ou disparam


def dado(b):
    """o que o arquivo diz; habilidade 0 = o golpe comum"""
    oh, nh = struct.unpack_from("<IH", b, 0x64)
    d = {"Peso": struct.unpack_from("<I", b, 0x4C)[0], **{n: b[o] if n in UM_BYTE else struct.unpack_from("<H", b, o)[0] for n, o in ATR.items()}}
    if nh and struct.unpack_from("<H", b, 0x1C)[0] in ARMA:
        h = oh
        d["Velocidade"] = b[h + 0x12]
        d["Acerto"] = struct.unpack_from("<h", b, h + 0x14)[0]
        d["Dano"] = (b[h + 0x18], b[h + 0x16] if b[h + 0x18] else 0, struct.unpack_from("<h", b, h + 0x1A)[0])  # sem dado, o lado nao conta
    return d


def texto(t):
    """o que a descricao diz, so de linha que comeca pelo nome do campo"""
    d = {}
    for linha in t.replace("\r", "").split("\n"):
        s = linha.strip(" -–•")
        if m := re.match(r"Peso:\s*(\d+)\s*$", s):
            d["Peso"] = int(m[1])
        elif m := re.match(r"Fator de Velocidade:\s*(\d+)\s*$", s, re.I):
            d["Velocidade"] = int(m[1])
        elif m := re.match(r"(?:PACA0|THAC0|TAC0):\s*(?:b[ôo]nus\s*(?:de\s*)?)?([+-]?\d+)", s, re.I):
            d.setdefault("Acerto", abs(int(m[1])))
        elif m := re.match(r"Dano:\s*(\d+)\s*d\s*(\d+)\s*(?:([+-])\s*(\d+))?", s, re.I):
            d.setdefault("Dano", (int(m[1]), int(m[2]), int((m[3] or "+") + (m[4] or "0"))))
        elif m := re.match(r"Dano:\s*([+-]\s*\d+)\s*(?:\(.*\)\s*)?$", s, re.I):  # arco, besta e funda: so o que somam ao projetil
            d.setdefault("Dano", (0, 0, int(m[1].replace(" ", ""))))
        elif m := re.match(r"(\d+)\s+(?:de\s+)?(" + "|".join(ATR) + r")\s*$", s):
            d[m[2]] = int(m[1])
        elif m := re.match(r"(?:Requer:?\s*)?(" + "|".join(ATR) + r"):?\s*(\d+)\s*$", s):
            d[m[1]] = int(m[2])
    return d


def tudo(x):
    """[(item, numero do texto, nome, campo, no texto, no arquivo)]"""
    out = []
    for n in sorted({n for n, t in x.k.r if t == a.ITM} | {n[:-4] for n in x.k.ov if n.endswith(".ITM")}):
        b = x.k.pega(n, a.ITM)
        if len(b) < 0x72:
            continue
        i = struct.unpack_from("<i", b, 0x54)[0]
        t = x.texto(i)
        if not t:
            continue
        nome = x.texto(struct.unpack_from("<i", b, 0xC)[0]) or x.texto(struct.unpack_from("<i", b, 8)[0]) or ""
        d, e = dado(b), texto(t)
        out += [(n, i, nome, c, e[c], d[c]) for c in e if c in d and e[c] != d[c]]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--campo")
    o = ap.parse_args(argv)
    x = a.Auditoria(o.jogo)
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.is_file() else {}  # triagem do univo-core (25/12): cada numero que fica, com o porque
    todos = [z for z in tudo(x) if not o.campo or z[3] == o.campo]
    from gemeas import original
    r = [z for z in todos if f"{z[0].upper()}:{z[3]}" not in motivos and f"{original(z[0]).upper()}:{z[3]}" not in motivos]
    linhas = []
    for c, n in collections.Counter(z[3] for z in r).most_common():
        linhas += [f"## {c} ({n})", *(f"- {n2} ({i}) {nome}: texto {e}, arquivo {d}" for n2, i, nome, c2, e, d in r if c2 == c), ""]
    linhas.append(f"{len(r)} numeros diferentes em {len({z[0] for z in r})} itens, {len({z[1] for z in r})} textos; {len(todos) - len(r)} com motivo escrito em {MOTIVOS.name}")
    print("\n".join(linhas))
    if o.md:
        o.md.write_text("# Itens: o que o texto diz x o que o arquivo faz\n\nGerado por `ferramentas/auditar_itens_texto.py`.\n\n" + "\n".join(linhas) + "\n", encoding="utf-8")
    return int(bool(r))


if __name__ == "__main__":
    sys.exit(main())
