#!/usr/bin/env python3
"""defeitos.py - P61 e P22: referencia quebrada no jogo final (so le; 24/12/2026)

Procura o que o jogo CITA e nao existe: area de destino, criatura e item de area, item e conversa de criatura, item de loja, conversa e estado de
destino de conversa, musica da songlist. Cada achado e hipotese ate ler o caso: item tecnico e criatura de teste entram na lista.
Uso: python3 ferramentas/defeitos.py JOGO [--antes OUTRO_JOGO] [--conferir]
  --antes: so o que NAO existe tambem no outro (defeito que a montagem trouxe)
  --conferir: saida 1 se sobrar achado sem linha em docs/defeitos-motivos.json ({"tipo:quem:alvo" ou "tipo:*:alvo": "motivo"})
"""
import argparse
import collections
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, ler_sto, res  # noqa: E402
from matriz_mods import jogo_da_area  # noqa: E402
from unicos_repetidos import atores_are  # noqa: E402

MOTIVOS = Path(__file__).resolve().parent.parent / "docs/defeitos-motivos.json"


RESISTENCIAS = {27: "ácido", 28: "frio", 29: "eletricidade", 30: "fogo", 31: "mágico", 84: "fogo mágico", 85: "frio mágico", 86: "corte", 87: "esmagamento", 88: "perfuração", 89: "projétil"}


def resistencias_absurdas(d):
    """{"ácido 284411 tipo 0"}: valor alem de 200 ou tipo que nao existe (so ha 0, 1 e 2). 25/12/2026: a Concha Divina do iwd2_eet tinha um numero de texto no lugar do 10"""
    if len(d) < 0x72 or d[:4] not in (b"SPL ", b"ITM "):
        return set()
    out = set()
    for o in range(struct.unpack_from("<I", d, 0x6A)[0], len(d) - 47, 48):
        op, valor, tipo = struct.unpack_from("<H2xiI", d, o)
        if op in RESISTENCIAS and (abs(valor) > 200 or tipo > 2):
            out.add(f"{RESISTENCIAS[op]} {valor} tipo {tipo}")
    return out


def varrer(l, pasta):
    tem = {e: set(l.nomes(e)) for e in ("are", "cre", "itm", "dlg", "sto", "bcs", "spl")}
    out, vivos = set(), set()
    # nome de linha da tabela de sorteio nao e arquivo: o jogo troca por um item na hora
    tem["itm"] |= {x.split()[0] for t in ("rndtres", "rndtreas", "rndmagic", "rndscrol", "rndwep", "rndequip") for x in l.ler(t, "2da").decode("latin-1").lower().splitlines()[3:] if x.split()}

    def falta(tipo, quem, alvo, ext):
        if alvo and alvo != "none" and alvo not in tem[ext]:
            out.add((tipo, quem, alvo))

    for ext in ("spl", "itm"):
        for n in tem[ext]:
            for r in resistencias_absurdas(l.ler(n, ext)):
                out.add(("resistencia absurda", f"{n}.{ext}", r))
    for a in tem["are"]:
        d = l.ler(a, "are")
        if d[:8] != b"AREAV1.0" or not jogo_da_area(a):
            continue
        for c in atores_are(d):
            falta("criatura de area", a, c, "cre")
            vivos.add(c)
        n, = struct.unpack_from("<H", d, 0x5A)
        o, = struct.unpack_from("<I", d, 0x5C)
        for k in range(n):
            if struct.unpack_from("<H", d, o + 0xC4 * k + 0x20)[0] == 2:
                falta("saida de area", a, res(d[o + 0xC4 * k + 0x38:o + 0xC4 * k + 0x40]), "are")
        q, = struct.unpack_from("<H", d, 0x76)
        o, = struct.unpack_from("<I", d, 0x78)
        for k in range(q):
            falta("item de area", a, res(d[o + 20 * k:o + 20 * k + 8]), "itm")
        falta("roteiro de area", a, res(d[0x94:0x9C]), "bcs")
    for c in vivos & tem["cre"]:
        d = l.ler(c, "cre")
        if d[:8] == b"CRE V1.0":
            falta("conversa de criatura", c, res(d[0x2CC:0x2D4]), "dlg")
            o, n = struct.unpack_from("<II", d, 0x2BC)
            for k in range(n):
                falta("item de criatura", c, res(d[o + 20 * k:o + 20 * k + 8]), "itm")
            for p in (0x248, 0x250, 0x258, 0x260, 0x268):
                falta("roteiro de criatura", c, res(d[p:p + 8]), "bcs")
    for s in tem["sto"]:
        d = l.ler(s, "sto")
        if d[:8] == b"STORV1.0":
            for i, _q, _f in ler_sto(d)[2]:
                falta("item de loja", s, i, "itm")
    estados = {}
    for n in tem["dlg"]:
        d = l.ler(n, "dlg")
        estados[n] = struct.unpack_from("<I", d, 8)[0] if d[:8] == b"DLG V1.0" else 0
    for n in tem["dlg"]:
        d = l.ler(n, "dlg")
        if not estados[n]:
            continue
        nt, ot = struct.unpack_from("<II", d, 0x10)
        for t in range(nt):
            f, alvo, st = struct.unpack_from("<I", d, ot + 32 * t)[0], res(d[ot + 32 * t + 20:ot + 32 * t + 28]), struct.unpack_from("<I", d, ot + 32 * t + 28)[0]
            if not f & 8:
                falta("destino de conversa", n, alvo, "dlg")
                if alvo in estados and st >= estados[alvo]:
                    out.add(("estado de conversa", n, f"{alvo} {st}"))
    mus = {p.name.lower() for p in (pasta / "music").iterdir()} if (pasta / "music").is_dir() else set()
    for x in l.ler("songlist", "2da").decode("latin-1").lower().splitlines()[3:]:
        p = x.split()
        if len(p) > 2 and p[-1].endswith(".mus") and p[-1] not in mus:
            out.add(("musica", p[1], p[-1]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--antes", type=Path)
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    x = varrer(Leitor(a.jogo), a.jogo)
    if a.antes:
        x -= varrer(Leitor(a.antes), a.antes)
    mot = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else {}
    sem = [y for y in sorted(x) if not any(f"{y[0]}:{q}:{y[2]}" in mot for q in (y[1], "*")) and f"{y[0]}:*:*" not in mot]
    print(f"{len(x)} referencias quebradas; {len(x) - len(sem)} com motivo escrito;", dict(collections.Counter(y[0] for y in sem)))
    por = collections.defaultdict(list)
    for t, q, alvo in sem:
        por[t, alvo].append(q)
    for (t, alvo), qs in sorted(por.items()):
        print(f"  {t}: {alvo} <- {' '.join(qs[:6])}{f' (+{len(qs) - 6})' if len(qs) > 6 else ''}")
    return int(a.conferir and bool(sem))


if __name__ == "__main__":
    sys.exit(main())
