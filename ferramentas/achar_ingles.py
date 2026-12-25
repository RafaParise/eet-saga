#!/usr/bin/env python3
"""achar_ingles.py - P19: texto em ingles que o jogador ve, mesmo UMA frase no meio de um texto em portugues.

O corrigir_textos.py so conhece os textos da lista dele. Em 25/12/2026 oito magias tinham o corpo em portugues e a ultima frase em ingles, e titulos
de missao e notas de mapa do Icewind Dale estavam inteiros em ingles, com o P19 dado como pronto. Aqui um texto reprova quando ALGUM arquivo do
jogo o cita num campo de texto (ou, em roteiro, tabela e Lua, pelo numero) e
  frase    tem frase com 2 ou mais palavras so do ingles e nenhuma do portugues;
  palavra  nao tem palavra do portugues e tem alguma do dicionario ingles (hunspell) que os textos em portugues do jogo nao usam ("Ilmater Temple").
Fica de fora o que esta em traducao/ingles_que_fica.json ({"impressao digital do texto ou comeco da frase": "motivo"};
nunca o numero, que muda a cada montagem). So le o jogo.

Uso: python3 ferramentas/achar_ingles.py PASTA_DO_JOGO [--json ARQ]             saida 0 = nada; 1 = ha ingles; 2 = nao deu para ler   (~20 s)
"""
import argparse
import json
import multiprocessing
import re
import struct
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consertar_tlk_eet as C  # noqa: E402
from corrigir_textos import digital  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

TRAD = Path(__file__).resolve().parent.parent / "traducao"
FICA = TRAD / "ingles_que_fica.json"
EN = set("the of and to with you your is are was were this that these those from by for not have has had will would can could may might be been when which their they it its his "
         "her she he we our my what who where why how if then than there here into upon only all any each other must should shall does did don't can't won't i'm it's you're on at "
         "an but or while against target caster spell damage level".split())
PT = set("o os as um uma de da do das dos e em no na nos nas que com para por pelo pela se ao aos à às seu sua seus suas é não mais foi ser são está você ele ela eu meu minha isto isso "
         "este esta esse essa quando como mas ou nível magia dano alvo sem até".split())
FRASE = re.compile(r"(?<=[.!?:;])\s+|\n+")
PALAVRA = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?")
MARCA = re.compile(r"<[^>]*>|^\s*\[[^\]]*\]")  # <CHARNAME> e a etiqueta de estudio do comeco, que o motor nao mostra
TEXTO = ("2da", "bcs")
OPS = {103, 139, 180, 181, 206, 253, 254, 267, 289, 290, 291, 330, 332}  # efeitos cujo parametro 1 e numero de texto
NUMERO = re.compile(rb"(?<![\w.])\d{2,6}(?![\w.])")


def palavras(t):
    return [x.lower().replace("’", "'") for x in PALAVRA.findall(MARCA.sub(" ", t))]


def inglesa(frase):
    p = palavras(frase)
    return len(p) >= 3 and len({x for x in p if x in EN}) >= 2 and not any(x in PT for x in p)


def frases(t):
    return [f.strip() for f in FRASE.split(t) if inglesa(f)]


def campos(d, ext):
    """os numeros de texto que um recurso binario cita, so nos campos que o jogador le"""
    u = lambda p, f="I": struct.unpack_from("<" + f, d, p)[0] if p + 4 <= len(d) else 0xFFFFFFFF  # noqa: E731
    out = set()

    def tab(o, q, tam, *offs):
        if o < len(d) and o + tam * q <= len(d) + tam:
            out.update(u(o + tam * k + x) for k in range(q) for x in offs)
    if ext == "dlg":
        tab(u(12), u(8), 16, 0)
        for k in range(u(16)):
            p = u(20) + 32 * k
            out.update(u(p + x) for x, bit in ((4, 1), (8, 16)) if p + 32 <= len(d) and u(p) & bit)
    elif ext == "cre":
        out.update(u(x) for x in (8, 12, *range(0xA4, 0x234, 4)))
    elif ext in ("itm", "spl"):
        out.update(u(x) for x in (8, 12, 0x50, 0x54))
        out.update(u(p + 4) for p in range(u(0x6A), len(d) - 47, 48) if u(p, "H") in OPS)
    elif ext == "eff" and u(0x10) in OPS:
        out.add(u(0x1C))
    elif ext == "sto":
        out.add(u(12))
        tab(u(0x4C), u(0x50), 20, 8)
    elif ext == "wmp":
        for k in range(u(8)):
            m = u(12) + 184 * k
            out.add(u(m + 0x10))
            tab(u(m + 0x24), u(m + 0x20), 240, 0x40, 0x44)
    elif ext == "are":
        tab(u(0x5C), u(0x5A, "H"), 196, 0x64)
        tab(u(0x70), u(0x74, "H"), 192, 0x84)
        tab(u(0xA8), u(0xA4), 200, 0xB8)
        out.update(u(u(0xC0) + x) for x in range(0x20, 0x48, 4))
        tab(u(0xC4), u(0xC8), 52, 4)
    return out


def _parte(a):
    ext, nomes = a
    out = {}
    for n in nomes:
        try:
            d = L.ler(n, ext)
        except Exception:  # recurso que so existe no indice
            continue
        for i in {int(x) for x in NUMERO.findall(d)} if ext in TEXTO else campos(d, ext) if len(d) > 0x20 else ():
            out.setdefault(i, f"{n}.{ext}")
    return out


def citados(jogo):
    """{numero do texto: um arquivo que o cita}"""
    global L
    L = Leitor(jogo)
    lotes = []
    for ext in ("dlg", "cre", "itm", "spl", "eff", "sto", "wmp", "are", "2da", "bcs"):
        ns = L.nomes(ext)
        lotes += [(ext, ns[k:k + 400]) for k in range(0, len(ns), 400)]
    out = {}
    with multiprocessing.get_context("fork").Pool(4) as p:
        for d in p.imap_unordered(_parte, lotes):
            out.update(d)
    for p in (Path(jogo) / "override").iterdir():
        if p.suffix.lower() in (".lua", ".menu"):
            for x in NUMERO.findall(p.read_bytes()):
                out.setdefault(int(x), p.name)
    return out


def so_do_ingles(textos):
    """as palavras do dicionario ingles que aparecem nos textos dados e que os textos em portugues usam menos de 3 vezes"""
    portugues, todas = Counter(), set()
    for t in textos.values():
        p = palavras(t)
        todas.update(p)
        if len(p) > 5 and sum(x in PT for x in p) * 5 >= len(p):
            portugues.update(set(p))
    cand = sorted(x for x in todas if len(x) > 2 and x.isascii() and portugues[x] < 3)
    ruins = set(subprocess.run(["hunspell", "-d", "en_US", "-l"], input="\n".join(cand), capture_output=True, text=True, check=True).stdout.split("\n"))
    return set(cand) - ruins


def achar(textos, fica):
    """{numero: (motivo, trecho)}"""
    comecos = tuple(k for k in fica if " " in k)
    so = so_do_ingles(textos)
    out = {}
    for i, t in textos.items():
        if digital(t.encode()) in fica:
            continue
        limpo, p, f = MARCA.sub("", t).strip(), palavras(t), [x for x in frases(t) if not x.startswith(comecos)]
        if f:
            out[i] = ("frase", f[0])
        elif len(p) < 25 and not limpo.startswith(comecos) and any(x in so for x in p) and not any(x in PT for x in p):
            out[i] = ("palavra", limpo)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta", type=Path)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    jogo = a.pasta
    if not (jogo / "lang/pt_BR/dialog.tlk").is_file():
        print(f"NAO da: falta {jogo / 'lang/pt_BR/dialog.tlk'}")
        return 2
    quem = citados(jogo)
    fica = json.loads(FICA.read_text(encoding="utf-8")) if FICA.is_file() else {}
    ruim = {}
    for nome in ("dialog.tlk", "dialogf.tlk"):
        if (jogo / "lang/pt_BR" / nome).is_file():
            e = C.ler(jogo / "lang/pt_BR" / nome)[1]
            ruim = achar({i: e[i][1].decode("utf-8", "replace") for i in quem if 0 <= i < len(e)}, fica) | ruim
    for i, (m, t) in sorted(ruim.items()):
        print(f"{i} {m} {quem[i]}: {t[:160]!r}")
    if a.json:
        a.json.write_text(json.dumps({i: [m, quem[i], t] for i, (m, t) in sorted(ruim.items())}, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"[{'FAIL' if ruim else 'PASS'}] {len(ruim)} texto(s) em ingles entre {len(quem)} citados")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
