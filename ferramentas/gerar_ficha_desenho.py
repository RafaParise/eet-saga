#!/usr/bin/env python3
"""gerar_ficha_desenho.py - P130 (base do P115 ao P133 e do P147): a ficha de desenho de 100% dos itens visiveis no corpo, por programa (so le o jogo).

Por item: nome, tipo, texto original, dados, icone, boneco, quem divide o icone e o boneco, tamanho, material e cor que o texto cita, tinta propria e o que contradiz.
Junta os itens em ARTES (mesmo desenho de icone, mesmo tipo): cada arte e um trabalho de desenho.
Uso: python3 ferramentas/gerar_ficha_desenho.py JOGO [--saida PASTA] [--md docs/FICHAS-DE-DESENHO.md]
A saida completa leva texto comprado do jogo: fica em ~/Jogos/_fichas-desenho, nunca no git. O --md leva so contagens e nomes. Saida 1 = item visivel sem ficha.
"""
import argparse
import collections
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_itens_texto as ait  # noqa: E402
import auditar_progressao as a  # noqa: E402
import bam_foto  # noqa: E402
from corpos_armas import TIPOS as ARMAS  # noqa: E402

VESTE = {7: "elmo", 12: "escudo", 41: "broquel", 47: "escudo grande", 49: "escudo médio", 53: "escudo pequeno", 72: "elmo", 2: "armadura", 60: "armadura de couro", 61: "couro batido",
         62: "cota de malha", 63: "cota de talas", 64: "meia armadura", 65: "armadura completa", 66: "couraça", 67: "manto", 68: "roupa", 32: "capa"}
MATERIAL = "aço ferro bronze prata ouro mithral mitral adamantina adamantita madeira carvalho osso marfim couro cristal vidro obsidiana pedra gelo escama dragão chifre pena seda veludo".split()
COR = "preto preta negro negra branco branca vermelho vermelha azul verde dourado dourada prateado prateada roxo roxa cinza marrom amarelo amarela".split()
GRANDE = r"gigante|ettin|ogro|enorme|imens[oa]|descomunal|maciç[oa]|grande demais|pesadíssim"


def cores_do_item(b):
    """{parte: cor} que o item pinta em quem o veste (efeito 7 dos efeitos de equipar)"""
    oe = struct.unpack_from("<I", b, 0x6A)[0]
    ini, n = struct.unpack_from("<HH", b, 0x6E)
    return {struct.unpack_from("<I", b, q + 8)[0]: struct.unpack_from("<I", b, q + 4)[0] & 0xFF for q in range(oe + 48 * ini, oe + 48 * (ini + n), 48)
            if q + 48 <= len(b) and struct.unpack_from("<H", b, q)[0] == 7}


def cita(t, palavras):
    return sorted({p for p in palavras if re.search(rf"\b{p}\b", t, re.I)})


def medidas(t):
    """tamanhos que o texto cita (alcance e raio de efeito nao sao tamanho do item)"""
    out = []
    for linha in t.split("\n"):
        if not re.search(r"alcance|raio|área|distância|visão|movimento", linha, re.I):
            out += re.findall(r"\d+(?:,\d+)?\s*(?:metros?|cm|centímetros|m)\b", linha)
    return out


def fichas(x):
    tipos = {**VESTE, **ARMAS}
    dif = collections.defaultdict(list)
    for n, _, _, campo, no_texto, no_arquivo in ait.tudo(x):
        dif[n].append(f"{campo}: texto {no_texto}, arquivo {no_arquivo}")
    arte, out, sem = {}, [], []
    for n in sorted({n for n, t in x.k.r if t == a.ITM} | {n[:-4] for n in x.k.ov if n.endswith(".ITM")}):
        b = x.k.pega(n, a.ITM)
        if len(b) < 0x72:
            continue
        t, larga = struct.unpack_from("<H", b, 0x1C)[0], struct.unpack_from("<I", b, 0x18)[0] & 4
        icone = b[0x3A:0x42].split(b"\0")[0].decode("latin1").upper()
        boneco = b[0x22:0x24].decode("latin1").strip("\0 ").upper()
        if t not in tipos or not larga or not icone:
            continue
        if icone not in arte:
            try:
                q = bam_foto.quadro(x.k.pega(icone, a.BAM), 0)
                arte[icone] = hashlib.sha1(repr(q.size).encode() + q.tobytes()).hexdigest()[:12]
            except (KeyError, StopIteration, TypeError, struct.error, IndexError):
                arte[icone] = ""
        if not arte[icone]:
            sem.append((n, icone))
        nome = x.texto(struct.unpack_from("<i", b, 0xC)[0]) or x.texto(struct.unpack_from("<i", b, 8)[0]) or ""
        texto = (x.texto(struct.unpack_from("<i", b, 0x54)[0]) or x.texto(struct.unpack_from("<i", b, 0x50)[0]) or "").replace("\r", "")
        historia = "\n".join(y for y in texto.split("\n") if ":" not in y[:40])
        out.append({"item": n, "nome": nome.strip(), "tipo": tipos[t], "icone": icone, "arte": arte[icone], "boneco": boneco, "duas maos": bool(b[0x18] & 2),
                    "dados": {k: v for k, v in ait.dado(b).items() if v}, "tinta propria": cores_do_item(b), "material": cita(historia, MATERIAL), "cor citada": cita(nome + " " + historia, COR),
                    "tamanhos": medidas(historia), "gigante": bool(re.search(GRANDE, nome + " " + historia, re.I)), "contradiz": dif.get(n, []), "texto": texto})
    return out, sem


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--saida", type=Path, default=Path.home() / "Jogos/_fichas-desenho")
    ap.add_argument("--md", type=Path)
    o = ap.parse_args(argv)
    fs, sem = fichas(a.Auditoria(o.jogo))
    artes = collections.defaultdict(list)
    for f in fs:
        artes[f["arte"], f["tipo"]].append(f)
    bonecos = collections.defaultdict(set)
    for f in fs:
        bonecos[f["tipo"], f["boneco"]].add(f["arte"])
    for f in fs:
        f["divide icone com"] = [g["item"] for g in artes[f["arte"], f["tipo"]] if g is not f and g["nome"] != f["nome"]]
        f["desenhos no mesmo boneco"] = len(bonecos[f["tipo"], f["boneco"]])
    o.saida.mkdir(parents=True, exist_ok=True)
    (o.saida / "fichas.json").write_text(json.dumps(fs, ensure_ascii=False, indent=1), encoding="utf-8")
    por = collections.defaultdict(lambda: [0, set(), set(), 0, 0, 0])
    for f in fs:
        p = por[f["tipo"]]
        p[0] += 1
        p[1].add(f["arte"])
        p[2].add(f["boneco"])
        p[3] += bool(f["divide icone com"])
        p[4] += f["gigante"]
        p[5] += bool(f["contradiz"])
    linhas = ["| Tipo | Itens | Desenhos de ícone | Bonecos | Dividem ícone com item de outro nome | Texto fala em tamanho grande | Texto contradiz os dados |", "|---|---|---|---|---|---|---|"]
    linhas += [f"| {t} | {p[0]} | {len(p[1])} | {len(p[2])} | {p[3]} | {p[4]} | {p[5]} |" for t, p in sorted(por.items(), key=lambda q: -q[1][0])]
    linhas += ["", f"{len(fs)} itens visíveis, {len(artes)} artes a desenhar, {len(bonecos)} bonecos de hoje; {len(sem)} sem ícone que abra: {', '.join(n for n, _ in sem[:20])}", "",
               "## Texto fala em tamanho grande (candidatos do P122)", *(f"- {f['item']} {f['nome']} ({f['tipo']})" for f in fs if f["gigante"])]
    print("\n".join(linhas[:len(por) + 4]))
    if o.md:
        o.md.write_text("# Fichas de desenho de todos os itens visíveis (P130)\n\nGerado por `ferramentas/gerar_ficha_desenho.py`; a ficha completa fica em `~/Jogos/_fichas-desenho/fichas.json` (texto comprado, fora do git).\n"
                        "Tamanho, material e cor saem de palavras do texto: são pista para ler a ficha, não decisão.\n\n" + "\n".join(linhas) + "\n", encoding="utf-8")
    return int(bool(sem))


if __name__ == "__main__":
    sys.exit(main())
