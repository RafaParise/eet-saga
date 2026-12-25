#!/usr/bin/env python3
"""alto_nivel.py - P96 do EET: poderes de alto nível e formas do druida têm, na saga, os números do original? (só lê; 24/12/2026)

Alto nível: a LUABBR diz a tabela de cada classe e kit; compara linha por linha (nível, quantas vezes, exigência, exclusão) com o BG2
e os números de cada magia, abrindo também a arma que ela põe na mão. Kit que o BG2 não tem é comparado com a classe dele (BASE).
Formas: arma, golpe, CA, força, destreza, resistências, ataques, cura e imunidades, venha a ficha da magia (IWD1) ou da arma (BG2).
TAC0, vida e salvaguardas da criatura NÃO entram: a metamorfose da Enhanced Edition não os copia (IESDP, efeito 135).

  alto_nivel.py JOGO [--jogos PASTA_DOS_ORIGINAIS] [--md ARQ] [--motivos ARQ]
Saída: 0 tudo igual ou com motivo escrito; 1 há diferença sem motivo; 2 não deu para ler.
"""
import argparse
import json
import struct
import sys
from pathlib import Path

import habilidades_originais as h

BASE = {**dict.fromkeys(("OHILMATER", "OHSELUNE", "OHOGHMA", "OHBANE", "OHMASK", "LATHANDER_X"), "CLERIC"),
        **dict.fromkeys(("PL_ILMATER", "PL_HELM", "PL_MYSTRA"), "PALADIN"), **dict.fromkeys(("OLD_ORDER", "BROKEN_ONES"), "MONK")}
# jogo original, poder lá, poder na saga (o IWDification trocou o nome dos do IWD1)
FORMAS = [("BG2", "spcl632", "spcl632", "Aranha Espada"), ("BG2", "spcl633", "spcl633", "Serpe Filhote"), ("BG2", "spcl634", "spcl634", "Salamandra de Fogo"),
          ("BG2", "spcl643", "spcl643", "Lobisomem"), ("BG2", "spcl644", "spcl644", "Lobisomem Maior"),
          ("BG2", "sppr731", "sppr731", "Elemental do Fogo (alto nível)"), ("BG2", "sppr732", "sppr732", "Elemental da Terra (alto nível)"),
          ("IWD1", "spcl107", "cdidrww", "Lobo da Neve"), ("IWD1", "spcl108", "cdidrbb", "Besouro Broca"), ("IWD1", "spcl101", "cdidrpb", "Urso Polar"),
          ("IWD1", "spcl112", "cdidrfe", "Elemental do Fogo"), ("IWD1", "spcl113", "cdidree", "Elemental da Terra"), ("IWD1", "spcl114", "cdidrwe", "Elemental da Água")]
# na arma: aparência, marcadores e botões desligados não são número; 0, 126, 135 e 272 são lidos à parte
FORA = h.VISUAL | h.TECNICO | {0, 53, 126, 135, 144, 145, 176, 272, 335}  # 335: botão de voltar à forma natural
RES = "fogo frio eletricidade ácido magia fogo-mágico frio-mágico corte esmagamento perfuração projétil".split()


def abreviacoes(fonte):
    return {x[0].upper(): x[1].lower() for x in h.linhas(fonte.ler("luabbr", "2da"))[1:] if len(x) > 1}


def tabela_lu(fonte, abrev):
    """{poder: (nível mínimo, máximo, vezes, exige, exclui, alinhamento)} ou None se a tabela não existe"""
    b = fonte.ler("lu" + abrev, "2da")
    return None if not b else {x[1].lower(): tuple(y.upper() for y in x[4:]) for x in h.linhas(b)[1:] if len(x) > 4 and x[1] != "*"}


def abrir(fonte, nome, fundo=0):
    """[efeitos] da 1ª forma de uma magia, com as magias chamadas por ela (146, 326) abertas no lugar"""
    d = fonte.ler(nome, "spl")
    if not d or len(d) < 0x72 or fundo > 3:
        return []
    m, out = h.magia(d), []
    for e in m["globais"] + (m["niveis"][0][2] if m["niveis"] else []):
        out += abrir(fonte, e["rec"], fundo + 1) if e["op"] in (146, 326) and e["rec"] else [e]
    return out


def arma(fonte, nome):
    """(efeitos de quem segura, [golpes], encantamento) de um item"""
    d = fonte.ler(nome, "itm")
    if not d or len(d) < 0x72:
        return [], [], None
    ho, hn, eo, gi, gn = struct.unpack_from("<IHIHH", d, 0x64)
    golpes = []
    for k in range(hn):
        a = ho + 56 * k
        n, ini = struct.unpack_from("<HH", d, a + 0x1E)
        efs = frozenset((e["op"], e["p1"], e["p2"], e["dur"], e["dados"], e["save"], e["bonus"]) for e in (h.efeito(d, eo + 48 * (ini + i)) for i in range(n))
                        if e["op"] not in h.VISUAL | h.TECNICO)
        acerto, bonus, tipo = struct.unpack_from("<h", d, a + 0x14)[0], struct.unpack_from("<h", d, a + 0x1A)[0], struct.unpack_from("<H", d, a + 0x1C)[0]
        golpes.append({"dano": f"{d[a + 0x18]}d{d[a + 0x16]}" + (f"{bonus:+d}" if bonus else ""), "acerto": acerto, "tipo de dano": tipo, "velocidade": d[a + 0x12],
                       "soma a força": d[a + 0x26] & 1, "no acerto": efs})
    return [h.efeito(d, eo + 48 * (gi + k)) for k in range(gn)], golpes, struct.unpack_from("<I", d, 0x60)[0]


def ficha(fonte, magia):
    """{campo: valor} de uma forma; {} se a magia não põe arma na mão"""
    efs = abrir(fonte, magia)
    armas = [e for e in efs if e["op"] == 111 and e["rec"]]
    if not armas:
        return {}
    veste, golpes, enc = arma(fonte, armas[0]["rec"])
    out = {"arma +": enc, "cura": sum(e["p1"] for e in efs if e["op"] == 17), "duração": 0 if armas[0]["dur"] > 86400 else armas[0]["dur"]}
    for i, g in enumerate(golpes):
        out.update({f"{k}" + (f" {i + 1}" if i else ""): v for k, v in g.items()})
    bicho = next((fonte.ler(e["rec"], "cre") for e in efs + veste if e["op"] == 135 and e["rec"]), None)
    if bicho:
        out.update({"CA": struct.unpack_from("<h", bicho, 0x46)[0], "CA por tipo": struct.unpack_from("<4h", bicho, 0x4A), "ataques": bicho[0x53],
                    "força": (bicho[0x238], bicho[0x239]), "destreza": bicho[0x23C]})
        out.update({f"resistência a {n}": struct.unpack_from("<b", bicho, 0x59 + i)[0] for i, n in enumerate(RES)})
    for e in veste:
        if e["op"] == 0 and e["p2"] == 16:
            out["CA"] = min(out.get("CA", 10), e["p1"])
    out["movimento"] = max([e["p1"] for e in veste if e["op"] in (126, 176)], default=100)
    efs = [h.efeito_v2(x) if e["op"] == 177 and (x := fonte.ler(e["rec"], "eff")) else e for e in veste]  # 177 só carrega outro efeito
    out["dons"] = frozenset((e["op"], e["p1"], e["p2"]) for e in efs if e["op"] not in FORA)
    return out


def diferencas(a, b):
    """{campo: (original, saga)}; nos dons, só o que entrou ou saiu"""
    out = {}
    for c in sorted(a.keys() | b.keys()):
        x, y = a.get(c), b.get(c)
        if c == "dons" and x is not None and y is not None:
            out.update({f"perdeu o efeito {op}": ((p, q), "-") for op, p, q in sorted(x - y)})
            out.update({f"ganhou o efeito {op}" + (f" {q}" if op == 83 else ""): ("-", (p, q)) for op, p, q in sorted(y - x)})
        elif x != y:
            out[c] = (x, y)
    return out


def medir(origens, final):
    """[{grupo, quem, campo, original, saga}] de tudo que difere, e quantas coisas foram comparadas"""
    bg2, out, n = origens["BG2"], [], {"kits": 0, "magias": 0, "formas": 0}
    a, f = abreviacoes(bg2), abreviacoes(final)

    def anota(grupo, quem, campo, x, y):
        out.append({"grupo": grupo, "quem": quem, "campo": campo, "original": x, "saga": y})
    for kit in sorted(set(h.kits(final.ler("kitlist", "2da"))) - set(f)):
        anota("kit", kit, "sem linha na LUABBR", "-", "-")
    usadas = {}
    for kit, abrev in sorted(f.items()):
        n["kits"] += 1
        ref = a.get(kit) or a.get(BASE.get(kit, ""))
        x, y = tabela_lu(bg2, ref) if ref else None, tabela_lu(final, abrev)
        if x is None or y is None:
            anota("kit", kit, "kit sem referência" if x is None else "tabela não existe", ref, abrev)
            continue
        for p in sorted(x.keys() | y.keys()):
            if x.get(p) != y.get(p):
                anota("kit", kit, p[3:], x.get(p), y.get(p))
        usadas.update({p[3:]: 1 for p in x if p in y})
    for p in sorted(usadas):
        n["magias"] += 1
        if not final.ler(p, "spl"):
            anota("magia", p, "arquivo", "existe", "falta")
        elif bg2.conteudo(p) != final.conteudo(p) and not h.mesmos_numeros(bg2, p, final, p):
            anota("magia", p, "números", h.resumo(bg2, p), h.resumo(final, p))
        i, j = ([e["rec"] for e in abrir(s, p) if e["op"] == 111 and e["rec"]] for s in (bg2, final))
        if i and p not in {x[1] for x in FORMAS} and [arma(bg2, x)[1:] for x in i] != [arma(final, x)[1:] for x in j]:
            anota("magia", p, "arma", i, j)
    for jogo, o, s, _ in FORMAS:
        n["formas"] += 1
        x, y = ficha(origens[jogo], o), ficha(final, s)
        if not x or not y:
            anota("forma", s, "ficha", bool(x), bool(y))
            continue
        for c, (p, q) in diferencas(x, y).items():
            anota("forma", s, c, p, q)
    return out, n


def motivo(m, motivos):
    return motivos.get(f'{m["quem"]}:{m["campo"]}') or motivos.get(f'*:{m["campo"]}') or (motivos.get(m["quem"]) if m["grupo"] == "magia" else None)


def tabela(origens, final, difs, motivos):
    """Markdown: o que difere, com o motivo, e a ficha das formas dos dois lados"""
    out = ["| Onde | O quê | Original | Na saga | Motivo |", "|---|---|---|---|---|"]
    limpa = lambda v: str(sorted(v) if isinstance(v, frozenset) else v).replace("|", "/")  # noqa: E731
    for m in difs:
        out.append(f'| {m["grupo"]} `{m["quem"]}` | {m["campo"]} | {limpa(m["original"])} | {limpa(m["saga"])} | {motivo(m, motivos) or "**SEM MOTIVO: DEFEITO**"} |')
    out += ["", "## Formas do druida (original → saga quando muda)", "", "| Forma | Dano | Arma | Ataques | CA | Força | Destreza | Cura | Duração |", "|---|---|---|---|---|---|---|---|---|"]
    for jogo, o, s, nome in FORMAS:
        x, y = ficha(origens[jogo], o), ficha(final, s)
        cel = [limpa(x.get(c)) + (f" → {limpa(y.get(c))}" if x.get(c) != y.get(c) else "") for c in ("dano", "arma +", "ataques", "CA", "força", "destreza", "cura", "duração")]
        out.append(f"| {nome} (`{s}`, {jogo}) | " + " | ".join(cel) + " |")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--jogos", type=Path, default=h.EET)
    ap.add_argument("--motivos", type=Path, default=h.EET / "docs/alto-nivel-motivos.json")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    try:
        origens, final = h.abrir(a.jogo, a.jogos)
        difs, n = medir(origens, final)
    except (OSError, ValueError, KeyError, TypeError) as e:
        print("não deu para ler:", repr(e))
        return 2
    motivos = json.loads(a.motivos.read_text()) if a.motivos.exists() else {}
    if a.md:
        a.md.write_text(tabela(origens, final, difs, motivos))
    sem = [m for m in difs if not motivo(m, motivos)]
    print(", ".join(f"{v} {k}" for k, v in n.items()), f"| {len(difs)} diferenças, {len(sem)} sem motivo escrito")
    for m in sem:
        print(f'{m["grupo"]} {m["quem"]}: {m["campo"]}: {m["original"]} -> {m["saga"]}')
    return int(bool(sem))


if __name__ == "__main__":
    sys.exit(main())
