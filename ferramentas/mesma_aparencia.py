#!/usr/bin/env python3
"""mesma_aparencia.py - P377: a mesma criatura tem o mesmo corpo em todos os jogos? A base e o Baldur's Gate (so le)

  mesma_aparencia.py JOGO [--bgee PASTA] [--md SAIDA.md] [--json SAIDA.json]     sai 0 se nao ha corpo diferente sem motivo
Mesma criatura = mesmo nome na tela, sem contar maiuscula nem o que vem entre parenteses. Nome em que a maioria das fichas e de raca de gente (humano, elfo, anao...) fica de fora: ali o nome e um oficio ou uma pessoa.
Onde esta a diferenca: "IWD" = ficha do Icewind Dale com corpo que nenhuma do Baldur's Gate com o mesmo nome usa; "BG" = o proprio Baldur's Gate usa mais de um; "mod" = so ficha de mod.
De que jogo e a ficha: IWD1 e IWD2 pelo registro do WeiDU de cada um; BG2 e ToB pelo .bif; BG1 e SoD pelo jogo de origem (--bgee); o resto e de mod.
Certo = o corpo que as fichas do Baldur's Gate usam para aquele nome. Motivo de uma diferenca que fica: docs/mesma-aparencia-motivos.json, {"nome|CORPO": "motivo"} ou {"ficha:NOME": "motivo"}.
Nao ve: corpo trocado por roteiro ou por magia; nomes diferentes para o mesmo bicho (a tabela por raca, no .md, serve para achar esses).
"""
import argparse
import json
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

BG = ("BG1", "SoD", "BG2", "ToB")
JOGOS = (*BG, "IWD1", "IWD2", "mod")
RACAS_DE_GENTE = {"HUMAN", "ELF", "HALF_ELF", "DWARF", "HALFLING", "GNOME", "HALFORC", "HALF_ORC"}
CORPO_DE_GENTE = re.compile(r"^(CLERIC|FIGHTER|MAGE|THIEF|MONK|BARBARIAN|PALADIN|RANGER|BARD|DRUID)_?(MALE|FEMALE)|^(NOBLE|PEASANT|CHILD|BOY|GIRL|SLAVE|BEGGAR|PROSTITUTE|SIRINE_WOMAN|WOMAN|MAN)|_(MAN|WOMAN|BOY|GIRL)(_|$)")
REGISTROS = {"IWD1": "weidu_external/iwd1_eet/backup/1/UNINSTALL.1", "IWD2": "weidu_external/iwd2_eet/backup/0/UNINSTALL.0"}
PASSO_PROPRIO = "UV_PASSO_"  # UV_PASSO_X ou UV_PASSO_X__passo_circulo_espaco; 2650: o corpo do Baldur's Gate com o passo e o porte do Icewind Dale; na tela e o mesmo desenho, e conta como ele
PINTA = {7: "cor", 8: "cor", 9: "cor", 50: "cor", 51: "cor", 52: "cor", 53: "corpo", 66: "transparencia"}


def desenho(corpo):
    """o corpo cujo desenho aparece na tela"""
    return re.sub(r"__\d+_\d+_\d+$", "", corpo[len(PASSO_PROPRIO):]) if corpo.startswith(PASSO_PROPRIO) else corpo


def chave(nome):
    return re.sub(r"\s*\([^)]*\)", "", nome).strip().casefold()


def origem(nome, registros, do_bg2, do_bg1):
    """registros: {jogo: nomes}; do_bg2: {nome: pacote}; do_bg1: nomes do BGEE"""
    for jogo, nomes in registros.items():
        if nome in nomes:
            return jogo
    if nome in do_bg2:
        return "ToB" if do_bg2[nome].startswith("25") else "BG2"
    if nome in do_bg1:
        return "SoD" if nome.startswith("bd") else "BG1"
    return "mod"


def ler_cre(b):
    """(numero do nome, corpo, sete cores, raca, classe, o que a propria ficha pinta ou troca)"""
    if b[:8] != b"CRE V1.0" or len(b) < 0x2D4:
        return None
    ref, = struct.unpack_from("<i", b, 8)
    corpo, = struct.unpack_from("<I", b, 0x28)
    onde, quantos = struct.unpack_from("<II", b, 0x2C4)
    v2, passo = (True, 264) if b[0x33] else (False, 48)
    mexe = set()
    for k in range(quantos):
        o = onde + passo * k
        if o + passo > len(b):
            break
        op, = struct.unpack_from("<I" if v2 else "<H", b, o + 8 if v2 else o)
        if op in PINTA:
            mexe.add(PINTA[op])
    return ref, corpo, tuple(b[0x2C:0x33]), b[0x272], b[0x273], tuple(sorted(mexe))


def pinta_o_item(b):
    """o que um item muda no desenho de quem o usa"""
    if b[:8] != b"ITM V1  " or len(b) < 0x72:
        return set()
    onde, = struct.unpack_from("<I", b, 0x6A)
    de, quantos = struct.unpack_from("<HH", b, 0x6E)
    ops = {struct.unpack_from("<H", b, onde + 48 * k)[0] for k in range(de, de + quantos) if onde + 48 * (k + 1) <= len(b)}
    return {PINTA[o] for o in ops if o in PINTA}


def itens(b):
    """os itens da ficha"""
    onde, quantos = struct.unpack_from("<II", b, 0x2BC)
    return {b[onde + 20 * k:onde + 20 * k + 8].split(b"\0")[0].decode("latin1").lower() for k in range(quantos) if onde + 20 * (k + 1) <= len(b)}


def par(corpo, do_bg):
    """o corpo do Baldur's Gate que faz o papel deste: o de mesmo nome sem o _IWD, o que mais parece no nome, ou o mais usado"""
    puro = corpo.removesuffix("_IWD")
    if puro in do_bg:
        return puro
    partes = set(puro.split("_"))
    return max(do_bg, key=lambda c: (len(partes & set(c.split("_"))), do_bg[c]))


def julgar(fichas, motivos):
    """fichas: [(ficha, nome na tela, jogo, corpo, ..., raca)] -> (nomes em mais de um jogo, diferencas sem motivo, com motivo, sem base)
    diferenca: (onde, nome, corpo, corpo do BG no lugar, jogos, fichas, corpos do BG)"""
    por = defaultdict(list)
    for f in fichas:
        if f[1]:
            por[chave(f[1])].append(f)
    grupos, ruins, aceitas, sem_base = 0, [], [], []
    for k, fs in sorted(por.items()):
        if len({f[2] for f in fs if f[2] != "mod"}) < 2 or 2 * sum(f[5] in RACAS_DE_GENTE for f in fs) > len(fs):
            continue
        grupos += 1
        do_bg = Counter(f[3] for f in fs if f[2] in BG)
        if not do_bg:
            if len({f[3] for f in fs}) > 1:
                sem_base.append((fs[0][1], sorted({(f[2], f[3]) for f in fs})))
            continue
        base = do_bg.most_common(1)[0][0]
        for corpo in sorted({f[3] for f in fs if f[3] != base}):
            quem = [f for f in fs if f[3] == corpo]
            jogos = sorted({f[2] for f in quem}, key=JOGOS.index)
            onde = "BG" if corpo in do_bg else "mod" if jogos == ["mod"] else "IWD"
            linha = (onde, fs[0][1], corpo, base if onde == "BG" else par(corpo, do_bg), jogos, sorted(f[0] for f in quem), do_bg.most_common())
            (aceitas if f"{k}|{corpo}" in motivos or all(f"ficha:{f[0]}" in motivos for f in quem) else ruins).append(linha)
    return grupos, ruins, aceitas, sem_base


def ids(l, nome):
    out = {}
    for x in l.ler(nome, "ids").decode("latin1").splitlines()[1:]:
        w = x.split()
        if len(w) > 1:
            out.setdefault(int(w[0], 0), w[1])
    return out


def levantar(pasta, bgee):
    from lojas_itens import Jogo, Leitor
    l = Leitor(pasta)
    key = (Path(pasta) / "chitin.key").read_bytes()
    _, _, ob, _ = struct.unpack_from("<IIII", key, 8)

    def pacote(loc):
        _, o, q, _ = struct.unpack_from("<IIHH", key, ob + 12 * (loc >> 20))
        return Path(key[o:o + q].split(b"\0")[0].decode("latin1").replace("\\", "/")).stem.lower()
    do_bg2 = {n: pacote(loc) for (n, t), loc in l.jogo.recursos.items() if t == 0x3F1}
    do_bg1 = {n for n, t in Jogo(bgee).recursos if t == 0x3F1}
    registros = {j: {m.group(1).lower() for m in re.finditer(r"([^/\\\s]+)\.cre\s*$", (Path(pasta) / r).read_text("latin1"), re.I | re.M)} for j, r in REGISTROS.items()}
    corpos, racas, classes = ids(l, "animate"), ids(l, "race"), ids(l, "class")
    out, pinta = [], {}
    for n in l.nomes("cre"):
        b = l.ler(n, "cre")
        x = ler_cre(b)
        if x:
            ref, corpo, cores, raca, classe, mexe = x
            for i in itens(b):
                if i not in pinta:
                    pinta[i] = pinta_o_item(l.ler(i, "itm"))
                mexe += tuple(f"{o} pelo item {i}" for o in sorted(pinta[i]))
            out.append((n, l.txt(ref), origem(n, registros, do_bg2, do_bg1), desenho(corpos.get(corpo, f"0x{corpo:04X}")), cores, racas.get(raca, raca), classes.get(classe, classe), mexe))
    return out


def curto(xs, n=8):
    return ", ".join(xs[:n]) + (f" e mais {len(xs) - n}" if len(xs) > n else "")


def pagina(fichas, r, pasta):
    grupos, ruins, aceitas, sem_base = r
    s = [f"# A mesma criatura com o mesmo corpo (P377)\n\nFeito por `ferramentas/mesma_aparencia.py` sobre `{Path(pasta).name}`; não editar à mão. Base: o corpo mais usado nas fichas do Baldur's Gate para aquele nome.\n",
         f"- {len(fichas)} fichas lidas; {grupos} nomes de criatura em mais de um jogo.", f"- {len(ruins)} corpos diferentes sem motivo, {len(aceitas)} com motivo escrito, {len(sem_base)} nomes sem ficha no Baldur's Gate para servir de base.",
         "- As cores da ficha só aparecem na tela se o corpo aceita tinta (`false_color=1` no `.ini` dele). GOLEM_CLAY, GOLEM_IRON e GOLEM_MINI não aceitam: ali, cor diferente na ficha é o mesmo desenho.\n",
         "## Golens, ficha por ficha\n", "| Nome | Jogo | Corpo | Cores da ficha | Muda o desenho | Fichas |", "|---|---|---|---|---|---|"]
    g = defaultdict(list)
    for f in fichas:
        if "GOLEM" in f[3] or re.search(r"\bgolem", f[1], re.I) or "GOLEM" in f"{f[5]} {f[6]}":
            g[f[1], f[2], f[3], f[4], f[7]].append(f[0])
    s += [f"| {n} | {j} | {c} | {' '.join(map(str, k))} | {', '.join(m) or '-'} | {curto(v)} |" for (n, j, c, k, m), v in sorted(g.items(), key=lambda x: (chave(x[0][0]), JOGOS.index(x[0][1]), x[0][2:]))]
    q = defaultdict(Counter)
    for f in fichas:
        q[f[3]][f[2]] += 1
    s += ["\n## Corpos do Icewind Dale com gêmeo no Baldur's Gate, em fichas de qualquer nome\n", "| Corpo do Icewind Dale | Fichas | Gêmeo | Fichas do gêmeo |", "|---|---|---|---|"]
    s += [f"| {c} | {', '.join(f'{j} {q[c][j]}' for j in JOGOS if q[c][j])} | {c[:-4]} | {', '.join(f'{j} {q[c[:-4]][j]}' for j in JOGOS if q[c[:-4]][j])} |" for c in sorted(q) if c.endswith("_IWD") and c[:-4] in q]
    for onde, titulo in (("IWD", "Icewind Dale com corpo diferente do Baldur's Gate"), ("BG", "O próprio Baldur's Gate com mais de um corpo"), ("mod", "Só ficha de mod com corpo diferente")):
        x = [d for d in ruins if d[0] == onde]
        s += [f"\n## {titulo}: {len(x)}\n", "| Nome | Corpo | No lugar | Jogos | Corpos no Baldur's Gate (fichas) | Fichas |", "|---|---|---|---|---|---|"]
        s += [f"| {n} | {c} | {p} | {', '.join(j)} | {', '.join(f'{a} ({q})' for a, q in b)} | {curto(v)} |" for _, n, c, p, j, v, b in x]
    s += ["\n## Sem base no Baldur's Gate, e com mais de um corpo\n", "| Nome | Jogo e corpo |", "|---|---|"]
    s += [f"| {n} | {', '.join(f'{j}: {c}' for j, c in v)} |" for n, v in sem_base]
    s += ["\n## Por raça da ficha: os corpos de cada jogo\n", "Para achar o mesmo bicho com nomes diferentes. Só raças em mais de um jogo, sem os corpos de gente.\n", "| Raça | " + " | ".join(JOGOS[:-1]) + " |", "|---|" + "---|" * (len(JOGOS) - 1)]
    t = defaultdict(lambda: defaultdict(Counter))
    for f in fichas:
        if not CORPO_DE_GENTE.search(f[3]):
            t[str(f[5])][f[2]][f[3]] += 1
    s += [f"| {k} | " + " | ".join(", ".join(f"{c} ({q})" for c, q in v[j].most_common(5)) or "-" for j in JOGOS[:-1]) + " |" for k, v in sorted(t.items()) if sum(bool(v[j]) for j in JOGOS[:-1]) > 1]
    return "\n".join(s) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jogo")
    p.add_argument("--bgee", default=str(Path.home() / "Jogos/EET/bgee"))
    p.add_argument("--md")
    p.add_argument("--json")
    a = p.parse_args(argv)
    m = Path(__file__).resolve().parent.parent / "docs/mesma-aparencia-motivos.json"
    fichas = levantar(a.jogo, a.bgee)
    r = julgar(fichas, json.loads(m.read_text(encoding="utf-8")) if m.exists() else {})
    if a.md:
        Path(a.md).write_text(pagina(fichas, r, a.jogo), encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps(fichas, ensure_ascii=False), encoding="utf-8")
    print(f"{len(fichas)} fichas ({dict(Counter(f[2] for f in fichas))}); {r[0]} nomes em mais de um jogo; {len(r[1])} corpos diferentes sem motivo {dict(Counter(x[0] for x in r[1]))}, {len(r[2])} com motivo, {len(r[3])} nomes sem base")
    return 1 if r[1] else 0


if __name__ == "__main__":
    sys.exit(main())
