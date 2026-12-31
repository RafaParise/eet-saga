#!/usr/bin/env python3
"""itens_de_autor.py - P341: que item de vestir ou empunhar, ao alcance da equipe, é invenção de autor de mod? (só lê; parise-linux, 30/12/2026)

Original = o arquivo .itm existe no chitin.key de BG1 (com Dragonspear), BG2 (com o Trono), IWD:EE ou IWD2. O conversor do IWD2 renomeia (`00amul30` vira `z0amul30`; `10...` vira `z1...`): conta como original.
Cópia = arquivo de mod com o nome (sem contar o "+N") de um original, ou de outro item já reconhecido. As `uvj*`, que põem à venda o que ficou no Norte, caem aqui ou apontam para a invenção que copiam.
Autor = o que sobra. O mod é o componente que criou o arquivo, pelo registro do WeiDU na própria cópia (*/backup/N/UNINSTALL.N e MAPPINGS.N), lido por Python: o WeiDU não roda.
Alcance = o caminho do origem_dos_itens.py (área, criatura, conversa, roteiro, sorteio, loja). O que não tem caminho fica fora.
O julgamento de cada um (propriedade, fonte, conta) mora em itens_de_autor.json; o --md junta os dois.
Uso: python3 itens_de_autor.py JOGO [--md ARQ]      0 = todo item de autor tem linha na tabela; 1 = apareceu um sem julgamento, ou a tabela cita um que não se alcança mais; 2 = falta dado. ~100 s com o PC cheio
"""
import argparse
import json
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)"
sys.path[:0] = [str(AQUI)]
TABELA = AQUI / "itens_de_autor.json"
ORIGINAIS = {"BG1": EET / "Baldur's Gate Enhanced Edition", "SoD": Path.home() / "Jogos/EET/bgee", "BG2": EET / "Baldur's Gate II Enhanced Edition", "IWD1": EET / "Icewind Dale Enhanced Edition"}
IWD2 = EET / "Icewind Dale 2/CHITIN.KEY"
VESTE = {1, 2, 3, 4, 6, 7, 10, 12, 32, 41, 47, 49, 53, *range(60, 69), 72, 73}
MUNICAO = {5, 14, 31}
NOSSOS = re.compile(r"uv(?!j)")  # as armas e azagaias do univo_eet e do univo_municao: têm documento próprio na EET


def norma(s):
    return re.sub(r"\W+", " ", re.sub(r"\s*\+\s*\d+", "", (s or "").lower())).strip()


def do_key(b):
    """{nome} dos .itm de um chitin.key"""
    n, _, o = struct.unpack_from("<III", b, 12)
    return {b[o + 14 * i:o + 14 * i + 8].split(b"\0")[0].decode("latin-1").lower() for i in range(n) if struct.unpack_from("<H", b, o + 14 * i + 8)[0] == 0x3ED}


def do_iwd2(n, iwd2, copiados=()):
    """o arquivo do IWD2 de que o conversor fez este"""
    if n in iwd2:
        return n
    if (m := re.fullmatch(r"z(.+)z", n)) and (m[1] in copiados or "00" + m[1] in iwd2):  # zring30z e zbrac03z: cópia do anel e dos braçais que o jogo já tinha
        return m[1]
    return next((k for k in sorted(iwd2) if re.fullmatch(re.escape(n[1]) + r"\d" + re.escape(n[2:]), k)), None) if re.match(r"z\d", n) else None


def quem_criou(jogo):
    """{item: 'mod #componente'} do primeiro componente, na ordem do WeiDU.log, que criou o arquivo"""
    pastas = {}
    for d in [*jogo.glob("*/backup"), *jogo.glob("weidu_external/backup/*"), *jogo.glob("weidu_external/*/backup")]:
        if d.parent.name != "weidu_external":
            pastas |= {((d.parent.name if d.name == "backup" else d.name).lower(), n.name): n for n in d.iterdir() if n.is_dir() and n.name.isdigit()}
    out = {}
    for tp, c in re.findall(r"(?m)^~([^~]+)~ #\d+ #(\d+)", (jogo / "WeiDU.log").read_text(encoding="latin-1")):
        mod = re.split(r"[/\\]", tp.lower())[0]
        if not (n := pastas.get((mod, c))) or not (u := n / f"UNINSTALL.{c}").is_file():
            continue
        antes = {x.split("\t")[0].strip().lower() for x in m.read_text(encoding="latin-1").splitlines()} if (m := n / f"MAPPINGS.{c}").is_file() else set()
        for x in map(str.strip, u.read_text(encoding="latin-1").lower().splitlines()):
            if x.startswith("override/") and x.endswith(".itm") and x not in antes:
                out.setdefault(x[9:-4], f"{mod} #{c}")
    return out


def separar(itens, originais, iwd2, nomes):
    """itens = {arquivo: nome}; nomes = {nome normalizado dos originais}. Devolve {nome do item de autor: [arquivos]}, com o arquivo do autor antes das cópias"""
    resto, bons = {}, set(nomes)
    for n, t in itens.items():
        if n in originais or do_iwd2(n, iwd2, originais):
            bons.add(norma(t))
        elif norma(t) not in nomes:
            resto[n] = t
    out = defaultdict(list)
    for n, t in sorted(resto.items(), key=lambda x: (x[0].startswith("uvj"), x[0])):
        if norma(t) not in bons and not NOSSOS.match(n):
            out[t].append(n)
    return dict(out)


def ler(jogo):
    import armas_de_longe  # noqa: F401  o daqui, antes do da EET
    import origem_dos_itens as o
    from triar_itens import Tlk
    l = o.Leitor(jogo)
    g = o.Grafo(l)
    g.sorteios({n: t.decode("latin-1") for n in ("rndtreas", "rndtres", "rndequip", "rndmagic", "rndscrol", "rndwep") if (t := l.ler(n, "2da"))})
    onde = g.montar().andar()
    itens = {}
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if len(d) < 0x72 or d[:4] != b"ITM " or not d[0x18] & 4 or not (set(onde.get(n, {})) - {"?"} or g.nas_lojas.get(n)):
            continue
        cat = struct.unpack_from("<H", d, 0x1C)[0]
        if cat in VESTE or 89 <= d[0x31] <= 115 and cat not in MUNICAO:
            itens[n] = l.txt(struct.unpack_from("<i", d, 12)[0]) or l.txt(struct.unpack_from("<i", d, 8)[0])
    originais, nomes = set(), set()
    for p in ORIGINAIS.values():
        ks, j, t = do_key((p / "chitin.key").read_bytes()), type(l.jogo)(p), Tlk(p / "lang/pt_BR/dialog.tlk")
        originais |= ks
        for n in ks:
            if (d := j.conteudo(n, 0x3ED)) and d[:4] == b"ITM ":
                nomes |= {norma(t(struct.unpack_from("<i", d, k)[0])) for k in (12, 8)}
    return itens, originais, do_key(IWD2.read_bytes()), nomes - {""}, onde, g.nas_lojas


def lugares(ns, onde, lojas):
    """'IWD1: cre cmking < are id7000; loja ToB sarbar01', sem repetir"""
    out = []
    for n in ns:
        out += [f"{j}: `{c.replace(' < ', ' ← ')}`" for j, c in onde.get(n, {}).items() if j != "?"]
        out += [f"{j}: loja `{s}`" for j, s in (lojas.get(n) or {}).items()]
    return "; ".join(dict.fromkeys(out))


def faltas(achados, tabela):
    """(sem julgamento, julgado que sumiu)"""
    arqs = {ns[0]: t for t, ns in achados.items()}
    return [f"{n} ({t})" for n, t in arqs.items() if n not in tabela["itens"]], [n for n, x in tabela["itens"].items() if n not in arqs and not x.get("nome_comum")]


def documento(jogo, achados, tabela, criou, onde, lojas):
    por = {ns[0]: (t, ns) for t, ns in achados.items()}
    m = [tabela["titulo"], "", f"Gerado por `itens_de_autor.py {jogo.name} --md`, com o julgamento de `itens_de_autor.json`. Não editar à mão.", "", *tabela["abertura"], ""]
    for chave, titulo in tabela["grupos"].items():
        m += [f"## {titulo}", "", "| Item | Mod | Onde se pega | O que dá | Fonte oficial e conta | Sugestão |", "|---|---|---|---|---|---|"]
        for n, x in tabela["itens"].items():
            if x["grupo"] == chave and (n in por or x.get("nome_comum")):
                t, ns = por.get(n, (x.get("nome", n), [n]))
                m.append(f"| {t} (`{n}`{', cópia à venda `' + '`, `'.join(ns[1:]) + '`' if ns[1:] else ''}) | {criou.get(n) if not x.get('mod') else x['mod']} | {lugares(ns, onde, lojas)} | {x['da']} | {x['fonte']} | {x['sugestao']} |")
        m.append("")
    return "\n".join(m + tabela["fecho"]) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    if falta := [str(p) for p in (a.jogo / "chitin.key", IWD2, *(x / "chitin.key" for x in ORIGINAIS.values())) if not p.is_file()]:
        print("falta:", *falta)
        return 2
    tabela = json.loads(TABELA.read_text(encoding="utf-8"))
    itens, originais, iwd2, nomes, onde, lojas = ler(a.jogo)
    achados = separar(itens, originais, iwd2, nomes)
    novos, sumiram = faltas(achados, tabela)
    print(f"{len(itens)} itens de vestir ou empunhar ao alcance; {len(achados)} são de autor; {len(novos)} sem julgamento; {len(sumiram)} julgados que não se alcançam")
    for x in novos:
        print("  SEM JULGAMENTO:", x)
    for x in sumiram:
        print("  NÃO SE ALCANÇA MAIS:", x)
    if a.md:
        a.md.write_text(documento(a.jogo, achados, tabela, quem_criou(a.jogo), onde, lojas), encoding="utf-8")
    return int(bool(novos or sumiram))


if __name__ == "__main__":
    sys.exit(main())
