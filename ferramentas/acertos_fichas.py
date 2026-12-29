#!/usr/bin/env python3
"""acertos_fichas.py - P108 e P96: nome, descricao e poder errados num arquivo SO, sem mudar o texto que outros itens usam.

  nomes       docs/nomes-propostas.json: item troca o nome de identificado (e o outro, se eram o mesmo); criatura troca os dois
  DESCRICOES  trecho errado da descricao de um item que divide o texto com outros: ganha um texto so dele
  PODERES     magia de classe que um mod mudou: alcance, alvo e duracao de cada efeito voltam aos do jogo original comprado
Texto novo entra no fim do dialog.tlk e do dialogf.tlk; se ja existe um igual nos dois, usa o numero dele.
Uso: python3 ferramentas/acertos_fichas.py JOGO [--aplicar | --desfazer | --conferir]
Saidas: 0 certo; 1 (--conferir) falta acertar. O que havia fica em JOGO/univo_acertos (o texto novo fica no fim do tlk: ninguem mais o usa).
"""
import argparse
import json
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from consertar_tlk_eet import gravar as gravar_tlk, ler as ler_tlk  # noqa: E402
from kits_saga import ORIGINAIS, PROJETO  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

PROPOSTAS = PROJETO / "docs/nomes-propostas.json"
TLKS = ("dialog.tlk", "dialogf.tlk")
# (item, trecho errado, trecho certo): o efeito do z0shld16 e +3, como no IWD2 (escudo grande +2, e o +1); o texto era o do escudo do BG
DESCRICOES = [("z0shld16", "Classe de Armadura: +2, com", "Classe de Armadura: +3, com"),
              ("ohnhairb", "Este é um diadema simples", "Esta é uma faixa de cabelo simples")]  # Hairband no BG2; diadema e o band01 (Circlet)
DESENHO = {140, 141, 215}
PODERES = {"spcl213": "BG1"}  # Protecao contra o Mal do paladino: o IWDification 100 pos 7200 s e so em si mesmo; BG1 e BG2 sao 60 s, por toque
SEM_SOM = struct.pack("<H8sII", 1, b"", 0, 0)


class Textos:
    """os dois tlk, com procura do texto igual"""

    def __init__(s, pares):
        s.tlk, s.novos = pares, 0
        a, b = (e for _, e in pares)
        if len(a) != len(b):
            raise ValueError("dialog.tlk e dialogf.tlk com quantidade diferente de textos")
        s.onde = {}
        for i, (x, y) in enumerate(zip(a, b)):
            if x[1] == y[1] and not x[0][2:10].strip(b"\0"):  # texto com voz nao serve de nome
                s.onde.setdefault(x[1], i)

    def numero(s, texto):
        t = texto.encode()
        if t not in s.onde:
            s.onde[t] = len(s.tlk[0][1])
            for _, e in s.tlk:
                e.append((SEM_SOM, t))
            s.novos += 1
        return s.onde[t]

    def le(s, i):
        e = s.tlk[0][1]
        return e[i][1].decode() if 0 <= i < len(e) else ""


def dar_nome(b, ext, texto, textos):
    a, c = struct.unpack_from("<ii", b, 8)
    if textos.le(c) == texto and (ext == "itm" or textos.le(a) == texto):
        return b
    n, b = textos.numero(texto), bytearray(b)
    struct.pack_into("<ii", b, 8, n if ext == "cre" or a == c else a, n)
    return bytes(b)


def dar_descricao(b, errado, certo, textos):
    b = bytearray(b)
    for o in (0x50, 0x54):
        t = textos.le(struct.unpack_from("<i", b, o)[0])
        if errado in t:
            struct.pack_into("<i", b, o, textos.numero(t.replace(errado, certo)))
    return bytes(b)


def efeitos(b):
    """[(posicao do efeito, codigo)] dos cabecalhos de uma magia"""
    o, n, fx = struct.unpack_from("<IHI", b, 0x64)
    faixa = [struct.unpack_from("<HH", b, o + 40 * i + 0x1E) for i in range(n)]
    return [(fx + 48 * e, struct.unpack_from("<H", b, fx + 48 * e)[0]) for q, i in faixa for e in range(i, i + q)]


def dar_poder(b, original):
    """alcance e alvo de cada cabecalho; alvo, tipo de tempo e duracao de cada efeito. Para se a magia ja nao tem os mesmos efeitos"""
    ea, eo = (sorted(efeitos(x), key=lambda e: (e[1], e[0])) for x in (b, original))  # a ordem dos efeitos muda entre as edicoes
    if [c for _, c in ea] != [c for _, c in eo]:  # o 2320 e o 2340, que vem depois, poem desenho: ele fica como esta
        ea, eo = ([x for x in y if x[1] not in DESENHO] for y in (ea, eo))
    if [c for _, c in ea] != [c for _, c in eo] or b[0x68:0x6A] != original[0x68:0x6A]:
        raise ValueError("a magia nao tem os mesmos efeitos do original")
    certo = bytearray(b)
    ha, ho = (struct.unpack_from("<I", x, 0x64)[0] for x in (b, original))
    for i in range(struct.unpack_from("<H", b, 0x68)[0]):
        certo[ha + 40 * i + 0xC:ha + 40 * i + 0x10] = original[ho + 40 * i + 0xC:ho + 40 * i + 0x10]
    for (p, _), (q, _) in zip(ea, eo):
        certo[p + 2] = original[q + 2]
        certo[p + 0xC:p + 0x12] = original[q + 0xC:q + 0x12]
    return bytes(certo)


def planejar(l, textos, nomes, originais):
    """{arquivo: conteudo certo} do que falta"""
    out = {}

    def faz(arq, f):
        n, ext = arq.rsplit(".", 1)
        antes = out.get(arq) or l.ler(n, ext)
        if not antes:
            raise ValueError(f"{arq} nao existe neste jogo")
        depois = f(antes, ext)
        if depois != antes:
            out[arq] = depois
    for x in nomes:
        faz(x["arquivo"], lambda b, ext, x=x: dar_nome(b, ext, x["nome"], textos))
    for n, a, c in DESCRICOES:
        faz(n + ".itm", lambda b, _, a=a, c=c: dar_descricao(b, a, c, textos))
    for n, j in PODERES.items():
        faz(n + ".spl", lambda b, _, n=n, j=j: dar_poder(b, originais(j).ler(n, "spl")))
    return out


def do_bif(j):
    o = Leitor(PROJETO / ORIGINAIS[j])
    o.over = {}  # a pasta do BG1 tem mods no override
    return o


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    g = ap.add_mutually_exclusive_group()
    for o in ("--aplicar", "--desfazer", "--conferir"):
        g.add_argument(o, action="store_true")
    a = ap.parse_args(argv)
    guarda, over, lang = a.jogo / "univo_acertos", a.jogo / "override", a.jogo / "lang/pt_BR"
    if a.desfazer:
        reg = json.loads((guarda / "registro.json").read_text()) if guarda.is_dir() else {}
        for arq, havia in reg.items():
            if havia:
                shutil.copy2(guarda / arq, over / havia)
            else:
                (over / arq).unlink(missing_ok=True)
        shutil.rmtree(guarda, ignore_errors=True)
        print(f"{len(reg)} ficha(s) de volta")
        return 0
    l, textos = Leitor(a.jogo), Textos([ler_tlk(lang / n) for n in TLKS])
    falta = planejar(l, textos, json.loads(PROPOSTAS.read_text(encoding="utf-8")), do_bif)
    if a.aplicar and falta:
        guarda.mkdir(exist_ok=True)
        f = guarda / "registro.json"
        reg = json.loads(f.read_text()) if f.is_file() else {}
        if textos.novos:  # o texto antes da ficha que aponta para ele
            for n, (lingua, e) in zip(TLKS, textos.tlk):
                gravar_tlk(lang / n, lingua, e)
        for arq, b in falta.items():
            p = l.over.get(arq)
            if arq not in reg:
                if p:
                    shutil.copy2(p, guarda / arq)
                reg[arq] = p.name if p else None
                f.write_text(json.dumps(reg, indent=1))
            (p or over / arq).write_bytes(b)
    print(*falta, f"{len(falta)} ficha(s) {'acertadas' if a.aplicar else 'a acertar'}, {textos.novos} texto(s) novo(s)", sep="\n")
    return int(a.conferir and bool(falta))


if __name__ == "__main__":
    sys.exit(main())
