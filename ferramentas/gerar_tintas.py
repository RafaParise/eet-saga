#!/usr/bin/env python3
"""gerar_tintas.py - P128, P131, P132: Rupert com a janela de cores (componente 1 do univo_aparencia).

gerar_tintas.py montar JOGO                 monta os itens, os icones, as falas e as tabelas na pasta do mod
gerar_tintas.py instalar JOGO [--aplicar]   monta e instala; reinstala se ja houver. Sem --aplicar so diz o que faria
gerar_tintas.py tirar JOGO [--aplicar]      desinstala so este componente
gerar_tintas.py conferir JOGO               cada uma das 7 x 256 tintas, o icone, a loja e as falas no lugar

As 702 tintas do Rupert (JL#P<A a F><000 a 116>) continuam as mesmas e a venda: so deixam de ser bebidas. As cores que ele nao tinha e a pele
sao itens novos (UVT<parte><cor>). A janela e a de m_uvapar.lua; o que e so do Rupert esta em m_uvrupe.lua. Vem DEPOIS do Rupert e do componente 0.
"""
import argparse
import ctypes
import math
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bam_foto  # noqa: E402
import gerar_aparencias as g  # noqa: E402
import iwd2_ui  # noqa: E402
from chave_jogo import K  # noqa: E402

ITM, DLG, STO, DOISDA = 0x3ED, 0x3F3, 0x3F6, 0x3F4
ANTIGA = {"P": "A", "N": "B", "L": "C", "A": "D", "M": "E", "H": "F"}  # parte da janela -> letra do Rupert; a pele (S) ele nao vendia
DELE = 117  # ele vende as cores 0 a 116
FALAS = ("JL#RUPRT", "JL#RUPR2", "JL#RUPR3", "JL#RUPR4")
LOJA = "UVRUPERT"
CORPOS = {1: 0, 2: 1, 3: 1, 4: 2, 5: 3, 6: 4, 7: 5}


def nome(parte, cor):
    return f"JL#P{ANTIGA[parte]}{cor:03d}" if parte in ANTIGA and cor < DELE else f"UVT{parte}{cor:02X}"


def icone(cor):
    return f"JL#PB{cor:03d}" if cor < DELE else f"UVTI{cor:02X}"


def item(molde, cor):
    """a tinta so com o cabecalho: sem habilidade nao ha o que beber, nem som, nem vaga rapida; continua do tipo pocao, para caber no estojo"""
    b = bytearray(molde[:0x72])
    b[0x3A:0x42] = icone(cor).encode().ljust(8, b"\0")
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 0, 0x72, 0, 0)
    return bytes(b)


def aprende(pal, icones):
    """por quadro: {ponto: degrau} do que e tinta. icones[c] = [imagem RGBA de cada quadro]. O ponto e tinta se muda de cor de um frasco para outro."""
    out = []
    for q in range(len(icones[0])):
        pontos = [list(ic[q].get_flattened_data()) for ic in icones]
        mapa = {}
        for i in range(len(pontos[0])):
            cores = [p[i][:3] for p in pontos]
            if any(p[i][3] == 0 for p in pontos) or max(max(c[k] for c in cores) - min(c[k] for c in cores) for k in range(3)) < 60:
                continue
            mapa[i] = min(range(12), key=lambda d: sum(abs(c[k] - pal[n][d][k]) for n, c in enumerate(cores) for k in range(3)))
        out.append(mapa)
    return out


def pinta(base, mapa, graus):
    im = base.copy()
    px = list(im.get_flattened_data())
    for i, d in mapa.items():
        px[i] = (*graus[d], 255)
    im.putdata(px)
    return im


def centros(b):
    b = bam_foto.abre(b)
    nf, of = struct.unpack_from("<H", b, 8)[0], struct.unpack_from("<I", b, 12)[0]
    return [struct.unpack_from("<hh", b, of + 12 * i + 4) for i in range(nf)]


def estados_da_loja(dlg):
    """numeros dos estados do dialogo que oferecem a primeira loja do Rupert"""
    ns, os_, nt, ot, _, _, _, _, oa, na = struct.unpack_from("<10I", dlg, 8)
    acoes = []
    for i in range(na):
        o, n = struct.unpack_from("<II", dlg, oa + 8 * i)
        acoes.append(dlg[o:o + n].decode("latin1"))
    out = []
    for s in range(ns):
        _, p, n, _ = struct.unpack_from("<IIII", dlg, os_ + 16 * s)
        for t in range(p, p + n):
            fl, _, _, _, a = struct.unpack_from("<5I", dlg, ot + 32 * t)
            if fl & 4 and 'JL#RUP_A"' in acoes[a].upper():
                out.append(s)
                break
    return out


def tabela(k, n):
    """[(chave, {coluna: valor})] de uma 2DA"""
    linhas = [x.split() for x in k.pega(n, DOISDA).decode("latin1").splitlines()[2:] if x.split()]
    return [(x[0], dict(zip(linhas[0], x[1:]))) for x in linhas[1:]]


def quem_e(k):
    """Lua: os textos de raca e de classe (kits inclusive) que a ficha mostra -> o numero da raca e da classe"""
    racas = {v["UPPERCASE"]: v["ID"] for _, v in tabela(k, "RACETEXT") if int(v["ID"]) in CORPOS}
    classes = {v[c]: v["CLASSID"] for _, v in tabela(k, "CLASTEXT") for c in ("LOWER", "MIXED") if int(v[c]) > 0}
    um = lambda d: "{ " + ", ".join(f"[{a}] = {b}" for a, b in d.items()) + " }"  # noqa: E731
    return f"uvRacas = {um(racas)}\nuvClasses = {um(classes)}\n"


def matiz(rgb):
    """a chave da ordem de cores do motor (CGameSprite::SortColors): a matiz, com o vermelho no byte baixo; cinza puro da NaN, como la"""
    r, v, a = rgb & 255, rgb >> 8 & 255, rgb >> 16 & 255
    maior, d = max(r, v, a), max(r, v, a) - min(r, v, a)
    if not d:
        return math.nan
    h = 60 * ((v - a) / d if r == maior else 2 + (a - r) / d if v == maior else 4 + (r - v) / d)
    return h + 360 if h < 0 else h


def ordena(cores, faixas):
    """como o motor: qsort da mesma libc com a diferenca TRUNCADA (empates e NaN dependem dela, por isso nao serve o sort do Python)"""
    class Par(ctypes.Structure):
        _fields_ = [("h", ctypes.c_double), ("cor", ctypes.c_int)]

    @ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(Par), ctypes.POINTER(Par))
    def compara(x, y):
        d = x[0].h - y[0].h
        return -(1 << 31) if d != d else int(d)
    v = (Par * len(cores))(*((matiz(faixas[c]), c) for c in cores))
    ctypes.CDLL(None).qsort(v, ctypes.c_size_t(len(cores)), ctypes.c_size_t(ctypes.sizeof(Par)), compara)
    return [x.cor for x in v]


def ordens(jogo):
    """{hair, skin, cloth: [cor de cada posicao]}: a ficha no Lua (characters[id].colors) da a POSICAO na lista do motor, nao a cor"""
    exe = Path(jogo) / "BaldursGateII"
    onde = {}
    for x in subprocess.run(["nm", "-SC", str(exe)], capture_output=True, text=True, check=True).stdout.splitlines():
        c = x.split(None, 3)
        if len(c) == 4 and c[3] in ("CGameSprite::HAIR_COLORS", "CGameSprite::SKIN_COLORS", "CGameSprite::CLOTH_COLORS", "CVidPalette::RANGE_COLORS"):
            onde[c[3].split("::")[1].split("_")[0].lower()] = int(c[0], 16), int(c[1], 16) // 4
    with exe.open("rb") as f:
        def le(n):
            f.seek(onde[n][0])  # neste programa o endereco e o lugar no arquivo sao iguais; conferido por provar_rupert.py na ficha do save
            return struct.unpack(f"<{onde[n][1]}I", f.read(4 * onde[n][1]))
        faixas = le("range")
        return {n: ordena(le(n), faixas) for n in ("hair", "skin", "cloth")}


def icones_novos(k, pal):
    bams = [k.pega(f"JL#PB{n:03d}", g.BAM) for n in range(DELE)]
    ims = [[bam_foto.quadro(b, q) for q in range(2)] for b in bams]
    mapas, cs = aprende(pal, ims), centros(bams[0])
    ordem = bam_foto.ciclos(bams[0])
    return {icone(c): iwd2_ui.gravar_bam([[(pinta(ims[0][q], mapas[q], pal[c]), *cs[q]) for q in ciclo] for ciclo in ordem]) for c in range(DELE, 256)}


def montar(jogo, mod=g.MOD):
    f = g.Fonte(jogo)
    k, pal = f.k, g.degrades(f)
    d = mod / "dados/tinta"
    shutil.rmtree(d, ignore_errors=True)
    for p in g.FONTE.iterdir():
        shutil.copy2(p, mod)
    molde = {p: k.pega(f"JL#P{ANTIGA.get(p, 'F')}000", ITM) for p, _ in g.PARTES}
    for p in molde:
        (d / p).mkdir(parents=True)
        for c in range(256):
            (d / p / f"{nome(p, c)}.itm").write_bytes(item(molde[p], c))
    (d / "icones").mkdir()
    for n, b in icones_novos(k, pal).items():
        (d / "icones" / f"{n}.bam").write_bytes(b)
    (d / "M_UVQUEM.lua").write_text("-- gerado por ferramentas/gerar_tintas.py\n" + quem_e(k)
                                     + "".join(f"uv{n.capitalize()} = {{ [0] = {', '.join(map(str, v))} }}\n" for n, v in ordens(jogo).items()), encoding="utf-8")
    falas = ""
    for n in FALAS:
        estados = estados_da_loja(k.ov[f"{n}.DLG"].read_bytes())
        assert estados, f"{n} sem a loja do Rupert"
        falas += f"EXTEND_TOP ~{n}~ {' '.join(map(str, estados))}\nIF ~~ THEN REPLY @1 DO ~StartStore(\"{LOJA}\",LastTalkedToBy())~ EXIT\nEND\n\n"
    (d / "rupert.d").write_text(falas)


def conferir(jogo):
    k = K(jogo)
    k.pega("ANIMATE", 0x3F0)
    falhas = [] if instalado(jogo) else ["componente 1 do univo_aparencia fora do WeiDU.log"]
    ruins = []
    for p, _ in g.PARTES:
        for c in range(256):
            x = k.ov.get(f"{nome(p, c)}.ITM")
            b = x.read_bytes() if x else b""
            if len(b) < 0x72 or struct.unpack_from("<H", b, 0x68)[0] or b[0x3A:0x42].rstrip(b"\0").decode().upper() != icone(c):
                ruins.append(nome(p, c))
    falhas += [f"{len(ruins)} tintas faltando, de beber ou com icone trocado: {ruins[:5]}"] if ruins else []
    sem = [icone(c) for c in range(256) if f"{icone(c)}.BAM" not in k.ov]
    falhas += [f"sem icone: {sem[:5]}"] if sem else []
    falhas += [f"falta {n}" for n in (f"{LOJA}.STO", "M_UVRUPE.LUA", "M_UVQUEM.LUA") if n not in k.ov]
    falhas += [f"{n} do jogo nao e o do projeto" for n in ("m_uvapar.lua", "m_uvrupe.lua")
               if n.upper() in k.ov and k.ov[n.upper()].read_bytes() != (g.FONTE / n).read_bytes()]
    for n in FALAS:
        b = k.ov[f"{n}.DLG"].read_bytes()
        if b.upper().count(LOJA.encode()) == 0:
            falhas.append(f"{n} sem a fala da janela")
    return falhas


def instalado(jogo):
    return bool(re.search(r"^~UNIVO_APARENCIA/\S+ #\d+ #1 ", (Path(jogo) / "WeiDU.log").read_text(errors="replace"), re.M | re.I))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("montar", "instalar", "tirar", "conferir"))
    p.add_argument("jogo", type=Path)
    p.add_argument("--aplicar", action="store_true")
    p.add_argument("--final", action="store_true")
    a = p.parse_args(argv)
    jogo = a.jogo.resolve()
    if a.acao == "montar":
        montar(jogo)
        return 0
    if a.acao == "conferir":
        falhas = conferir(jogo)
        print("\n".join(falhas) or "Rupert: 1792 tintas, icones, loja e falas no lugar")
        return int(bool(falhas))
    if jogo == iwd2_ui.FINAL.resolve() and not a.final:
        print("RECUSADO: a versao final so muda com o Rafael (--final)")
        return 2
    tem = instalado(jogo)
    if not a.aplicar:
        print(f"simulacao: {a.acao} em {jogo} (instalado agora: {'sim' if tem else 'nao'})")
        return 0
    if tem:
        g.weidu(jogo, "--force-uninstall", "1")
        if instalado(jogo):
            print("nao desinstalou")
            return 1
    if a.acao == "tirar":
        return 0
    if not g.instalado(jogo):
        print("falta o componente 0: gerar_aparencias.py instalar")
        return 1
    montar(jogo, jogo / "univo_aparencia")
    saida = g.weidu(jogo, "--force-install", "1")
    falhas = conferir(jogo)
    print("\n".join(falhas + saida.splitlines()[-25:]) if falhas else "Rupert com a janela: instalado e conferido")
    return int(bool(falhas))


if __name__ == "__main__":
    sys.exit(main())
