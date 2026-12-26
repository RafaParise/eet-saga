#!/usr/bin/env python3
"""fontes_armadilha.py - P275: tudo o que acha armadilha no jogo, por programa. So le.

Uso: python3 ferramentas/fontes_armadilha.py JOGO [--json ARQ]
Acha = efeito 150 (revelar armadilhas em volta) ou efeito 91 com valor positivo (soma na pericia Achar Armadilhas, que no motor tambem desarma: provar_desarme.py do univo-core).
Segue a corrente: item ou magia que lanca outra magia ou .eff (efeitos de REFERENCIA) conta pela que chega la. Quem da a magia: tabelas (.2da), fichas (.cre) e conversas/roteiros.
Saida 0 = lista feita; 2 = a pasta nao e um jogo.
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402

REVELA, PERICIA = 150, 91
REFERENCIA = {146, 147, 148, 171, 177, 183, 206, 214, 218, 232, 248, 249, 255, 272, 283, 326, 333, 341}
SO_CITA = {147, 171, 206}  # 147 ensina a magia, 171 da a habilidade, 206 protege dela (nao conta)


def efeitos(d, tipo):
    """[(efeito, valor, recurso)] de um SPL ou ITM"""
    tam = 0x28 if tipo == "spl" else 0x38
    fim = 0x72
    if len(d) < fim:
        return []
    ha, na, fo, cb, cn = *struct.unpack_from("<IH", d, 0x64), *struct.unpack_from("<IHH", d, 0x6A)
    quais = {cb + i for i in range(cn)}
    for k in range(na):
        if ha + k * tam + 0x22 <= len(d):
            n, i0 = struct.unpack_from("<HH", d, ha + k * tam + 0x1E)
            quais |= set(range(i0, i0 + n))
    out = []
    for i in sorted(quais):
        b = fo + 0x30 * i
        if b + 0x30 <= len(d):
            out.append((struct.unpack_from("<H", d, b)[0], struct.unpack_from("<i", d, b + 4)[0], struct.unpack_from("<i", d, b + 8)[0], res(d[b + 0x14:b + 0x1C])))
    return out


def efeito_eff(d):
    """o EFF V2 solto: um efeito so"""
    return [(struct.unpack_from("<I", d, 0x10)[0], struct.unpack_from("<i", d, 0x1C)[0], struct.unpack_from("<i", d, 0x20)[0], res(d[0x30:0x38]))] if len(d) >= 0x38 else []


def como(nome, tudo, vistos=()):
    """{'revela'} e/ou {'pericia +N'} de um recurso, seguindo a corrente; ('ensina X') quando so ensina ou da a habilidade"""
    r = set()
    for op, valor, modo, ref in tudo.get(nome, ()):
        if op == REVELA:
            r.add("revela")
        elif op == PERICIA and (valor > 0 or modo == 1):
            r.add(f"pericia {'=' if modo == 1 else '%' if modo == 2 else '+'}{valor}")
        elif op in REFERENCIA and op != 206 and ref and ref not in vistos and ref != nome:
            for x in como(ref, tudo, (*vistos, nome)):
                r.add(f"ensina {ref}: {x}" if op in SO_CITA else x)
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    if not (a.jogo / "chitin.key").is_file():
        print(f"{a.jogo}: nao e pasta de jogo")
        return 2
    l, tudo, nome = Leitor(a.jogo), {}, {}
    for t in ("spl", "itm"):
        for n in l.nomes(t):
            d = l.ler(n, t)
            # item e magia com o mesmo nome de arquivo: o item ganha sufixo para a corrente nao se cruzar
            tudo[n if t == "spl" else n + ".itm"] = efeitos(d, t)
            g, i = struct.unpack_from("<ii", d, 8) if len(d) > 16 else (-1, -1)
            nome[n if t == "spl" else n + ".itm"] = (l.txt(i) if t == "itm" else "") or l.txt(g)
    for n in l.nomes("eff"):
        tudo.setdefault(n, efeito_eff(l.ler(n, "eff")))
    acha = {n: sorted(r) for n in tudo if (r := como(n, tudo))}
    # quem da cada magia que acha: tabela, ficha, conversa ou roteiro
    magias = {n for n in acha if n in nome and not n.endswith(".itm")}
    onde = collections.defaultdict(lambda: collections.defaultdict(set))
    pal = re.compile(rb"(?i)(?<![a-z0-9_#-])(?:[ag][pa]_)?(" + b"|".join(sorted((re.escape(m.encode()) for m in magias), key=len, reverse=True)) + rb")(?![a-z0-9_#-])")
    from universo import fontes  # so aqui: carrega os alcances
    from matriz_mods import alcance
    tem = fontes(l, alcance(l))
    for t in ("2da", "cre", "bcs", "dlg"):
        for n in l.nomes(t):
            d = l.ler(n, t)
            for m in {x.decode("latin1").lower() for x in pal.findall(d)}:
                onde[m][t].add(n)
    saida = []
    for n, r in sorted(acha.items()):
        if n in nome:
            i = n.removesuffix(".itm")
            saida.append({"arq": n, "nome": nome[n], "acha": r,
                          "jogos": {j: len(tem[j][i]) for j in tem if i in tem[j]} if n.endswith(".itm") else {},
                          "de": {t: sorted(v)[:12] + ([f"... {len(v)}"] if len(v) > 12 else []) for t, v in onde[n].items()}})
    if a.json:
        a.json.write_text(json.dumps(saida, ensure_ascii=False, indent=1))
    for x in saida:
        print(f"{x['arq']:14} {x['nome'][:44]:44} {'; '.join(x['acha'])[:70]:70} {x['jogos'] or ''} {x['de'] or ''}"[:420])
    print(len(saida), "fontes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
