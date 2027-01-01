#!/usr/bin/env python3
"""remocoes_no_texto.py - P154: a magia que derruba protecao diz, no texto, exatamente as protecoes que o arquivo tira (01/01/2027, so le).

O efeito 220, 221, 229 ou 230 tira por tipo (o tipo secundario da magia) ate um nivel. A lista certa sai dos arquivos: toda magia de livro daquele tipo e nivel,
menos a que torna o dono imune ao poder do proprio efeito (102): o Escudo Antimagia barra os poderes 1 a 9, e so o Golpe de Feitico, de poder 10, o tira.
Acusa nome repetido na mesma lista, nome que falta e nome que a magia nao tira.
Uso: python3 ferramentas/remocoes_no_texto.py JOGO [--com-correcoes]      (~5 s; --com-correcoes confere o texto ja com o traducao/correcoes_tlk.json)
Saida 0 = tudo bate; 1 = ha diferenca.
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chave_jogo import K  # noqa: E402

REMOVE_TIPO = (221, 230)  # todas do tipo; a mais alta do tipo
LIVRO = re.compile(r"SP(?:WI|PR)[1-9]([0-4]\d)$")


def norma(t):
    return re.sub(r"\W+", " ", re.sub(r"\b(\d+) metros?\b", r"\1 m", t.lower())).strip()


def listas(texto, nomes):
    """[[nomes na ordem]]: as frases do texto que citam quatro protecoes ou mais"""
    rx = re.compile(r"\b(?:" + "|".join(re.escape(n) for n in sorted(nomes, key=len, reverse=True)) + r")\b")
    achadas = [rx.findall(norma(f)) for f in re.split(r"(?<=\.)\s", texto)]
    return [a for a in achadas if len(set(a)) >= 4]


def defeitos(texto, tira, todas):
    """tira = {nome normal: de livro?}; todas = nomes de toda protecao do jogo"""
    ditos = collections.Counter()
    fora = []
    for l in listas(texto, todas):
        fora += [f"repete {n}" for n, v in collections.Counter(l).items() if v > 1]
        ditos.update(l)
    if not ditos:
        return ["nao traz a lista"]
    fora += [f"falta {n}" for n, livro in sorted(tira.items()) if livro and n not in ditos]
    return fora + [f"nao tira {n}" for n in sorted(ditos) if n not in tira]


def ler(jogo, com_correcoes=False):
    """(remocoes {magia: (nome, texto, {(tipo, nivel maximo, poder)})}, protecoes [(nome, tipo, nivel, de livro, {poderes que barra})])"""
    k = K(jogo)
    tl = (Path(jogo) / "lang/pt_BR/dialog.tlk").read_bytes()
    n, base = struct.unpack_from("<II", tl, 10)
    pares = []
    if com_correcoes:
        import corrigir_textos
        pares = corrigir_textos.trocas()

    def texto(r):
        if not 0 <= r < n:
            return ""
        o, t = struct.unpack_from("<II", tl, 18 + 26 * r + 18)
        s = tl[base + o:base + o + t].decode("utf-8", "replace")
        for a, b in pares:
            s = s.replace(a, b)
        return s
    remocoes, protecoes = {}, []
    nomes = {x for x, t in k.r if t == 0x3EE} | {p.stem.upper() for p in (Path(jogo) / "override").iterdir() if p.suffix.lower() == ".spl"}
    for x in sorted(nomes):
        if not re.match(r"SP(WI|PR)\d{3}$", x):
            continue
        d = k.pega(x, 0x3EE)
        titulo, desc = (texto(struct.unpack_from("<i", d, o)[0]) for o in (8, 0x50))
        tipo, nivel = d[0x27], struct.unpack_from("<I", d, 0x34)[0]
        livro = bool(LIVRO.match(x))
        oh, nh, oe = struct.unpack_from("<IHI", d, 0x64)
        alvo, barra = set(), set()
        for i in range(nh):
            ne, ie = struct.unpack_from("<HH", d, oh + 40 * i + 0x1E)
            for j in range(ie, ie + ne):
                op, _, poder, p1, p2 = struct.unpack_from("<HBBii", d, oe + 48 * j)
                if op in REMOVE_TIPO:
                    alvo.add((p2, p1, poder))
                elif op == 102:
                    barra.add(p1)
        if titulo and tipo:
            protecoes.append((titulo, tipo, nivel, livro, barra))
        if livro and desc and alvo:
            remocoes[x] = (titulo, desc, alvo)
    return remocoes, protecoes


def conferir(jogo, com_correcoes=False):
    remocoes, protecoes = ler(jogo, com_correcoes)
    fora = {}
    for x, (titulo, desc, alvo) in remocoes.items():
        tipos = {x[0] for x in alvo}
        todas = {norma(n) for n, t, *_ in protecoes if t in tipos | {1, 2, 7}}
        tira = {}
        for n, t, nivel, livro, barra in protecoes:
            if any(t == a and nivel <= m and p not in barra for a, m, p in alvo):
                tira[norma(n)] = tira.get(norma(n), False) or livro
        if d := defeitos(desc, tira, todas):
            fora[x] = (titulo, d)
    return remocoes, fora


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--com-correcoes", action="store_true")
    o = a.parse_args(argv)
    remocoes, fora = conferir(o.jogo, o.com_correcoes)
    for x, (t, _, alvo) in remocoes.items():
        print(x, t, "tipo/nivel/poder", sorted(alvo), ":", "; ".join(fora[x][1]) if x in fora else "certo")
    print(f"{len(remocoes)} magias que tiram protecao, {len(fora)} com o texto diferente do arquivo")
    return 1 if fora or not remocoes else 0


if __name__ == "__main__":
    sys.exit(main())
