#!/usr/bin/env python3
"""livros_da_saga.py - P233: um diario de cada jogo para colecionar. De que jogo e cada anotacao do diario, e a arte dos sete livros.

  python3 livros_da_saga.py JOGO                 so mede: quantas anotacoes tem jogo provado, quantas por vizinhanca e quanto a vizinhanca erra
  python3 livros_da_saga.py JOGO --montar PASTA  grava em PASTA a tabela m_uvlivd.lua e os desenhos uvlivrN.bam / uvlivcN.bam (icone e figura); quem instala e o livros_saga.tph
  python3 livros_da_saga.py JOGO --conferir      0 = a tabela instalada da o jogo certo a toda anotacao, e todo livro tem ficha, arte, botao e quem o entregue; 1 = lista o que falta
  python3 livros_da_saga.py JOGO --folha ARQ.png desenha os sete para ver

O numero dos textos muda a cada montagem: a tabela se monta na hora de instalar, com os outros mods ja postos.
O capitulo NAO serve para separar: os Icewind Dale nao mexem nele. Vale o lugar de quem escreve a anotacao (conversa ou roteiro, pela area); sem lugar, a missao dela; sem missao,
o vizinho de numero mais proximo, porque os textos de cada jogo entraram em bloco.
A arte sai do BIGLOGO.BAM do proprio jogo instalado e nao vai para o repositorio: e desenho da Beamdog.
"""
import argparse
import bisect
import collections
import io
import random
import re
import struct
import sys
import zlib
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bam_foto  # noqa: E402
import missoes as m  # noqa: E402
from iwd2_ui import gravar_bam  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from matriz_mods import JOGOS, jogo_da_area  # noqa: E402

DO_JOGADOR = 3000000
TABELA = "m_uvlivd.lua"
PAGINAS = "m_uvlivp.lua"  # as paginas do mago que abrem e fecham os livros dos dois Vales (P290, P291); cada mod que escreve uma pagina a registra ali
MAGOS = ("fciwdelm",)  # as conversas do mago das viagens: toda anotacao delas tem de estar em PAGINAS
# jogo: (quadro do BIGLOGO, cor do couro)
LIVROS = {"BP": (4, (92, 38, 26)), "BG1": (0, (104, 70, 42)), "SoD": (1, (74, 24, 28)), "BG2": (2, (44, 62, 58)), "ToB": (3, (122, 62, 20)), "IWD1": (7, (44, 72, 96)), "IWD2": (9, (66, 48, 92))}


# ---------- de que jogo e cada anotacao

def provas(l):
    """({anotacao: Counter de jogos}, {anotacao: missao}): o voto e de cada conversa ou roteiro que so existe num jogo"""
    achou = next((p for n, p in l.over.items() if n.lower() == "bgee.lua"), None)
    de = m.diario(achou.read_text(encoding="utf-8", errors="replace"))[1] if achou else {}
    onde, rot, ator = m.lugares(l)
    fala, voto = collections.defaultdict(set), collections.defaultdict(collections.Counter)
    for c in l.nomes("cre"):
        d = l.ler(c, "cre")
        if d[:8] == b"CRE V1.0":
            fala[m.res(d[0x2CC:0x2D4])].add(c)
    for ext, entradas in (("dlg", m.entradas_dlg), ("bcs", lambda d: m.entradas_bcs(d.decode("latin-1")))):
        for n in l.nomes(ext):
            anota = entradas(l.ler(n, ext))
            if not anota:
                continue
            areas = {a for c in fala.get(n, ()) for a in onde.get(c, ())} | {a for a, _ in ator.get(n, ())} if ext == "dlg" else {*rot.get(n, ()), n}
            jogos = {jogo_da_area(a) for a in areas} - {None}
            for j in anota:
                voto[j].update(jogos if len(jogos) == 1 else ())
    for j in de:
        voto[j]  # noqa: B018  a anotacao de missao que ninguem escreve tambem entra na conta
    return voto, de


def vizinho(chaves, jogo, x):
    """o jogo da anotacao provada de numero mais proximo de x, sem contar a propria"""
    i = bisect.bisect_left(chaves, x)
    perto = [k for k in chaves[max(0, i - 1):i + 2] if k != x]
    return jogo[min(perto, key=lambda k: abs(k - x))] if perto else None


def classificar(voto, de):
    """({anotacao: jogo}, {anotacao: como se soube}, [anotacao de dois jogos])"""
    jogo, como, dois = {}, {}, sorted(j for j, v in voto.items() if len(v) > 1)
    for j, v in voto.items():
        if len(v) == 1:
            jogo[j], como[j] = next(iter(v)), "lugar"
    certos, chaves = dict(jogo), sorted(jogo)
    da_missao = collections.defaultdict(collections.Counter)
    for j, q in de.items():
        if j in certos:
            da_missao[q][certos[j]] += 1
    for j in sorted(set(voto) - set(certos)):
        c = da_missao.get(de.get(j))
        if c and len(c) == 1:
            jogo[j], como[j] = next(iter(c)), "missao"
        elif chaves:
            jogo[j], como[j] = vizinho(chaves, certos, j), "vizinho"
    return jogo, como, dois


def erro_do_vizinho(jogo, como):
    """[(anotacao, jogo provado, o que a vizinhanca diria)]: a regra da vizinhanca posta a prova nas anotacoes de lugar provado"""
    certos = {j: g for j, g in jogo.items() if como[j] == "lugar"}
    chaves = sorted(certos)
    return [(j, certos[j], v) for j in chaves if (v := vizinho(chaves, certos, j)) != certos[j]]


def faixas(jogo):
    """[(primeira anotacao, jogo)]: de cada numero ate o seguinte da lista, todas sao do mesmo jogo"""
    out = []
    for j in sorted(jogo):
        if not out or out[-1][1] != jogo[j]:
            out.append((j, jogo[j]))
    return out


def tabela(fx):
    num = {j: i + 1 for i, j in enumerate(JOGOS)}
    return ("-- Gerado por ferramentas/livros_da_saga.py: a partir de que anotacao o diario e de cada jogo (1 = " + JOGOS[0] + " ... 7 = " + JOGOS[-1] + "). O numero muda a cada montagem.\n"
            "uvLivroFaixas = {" + ", ".join(f"{{{a}, {num[g]}}}" for a, g in fx) + "}\n")


# ---------- a arte

def pagina(b):
    """imagem de um PVRZ (DXT1, 3 ou 5)"""
    b = zlib.decompress(b[4:])
    alt, larg = struct.unpack_from("<II", b, 24)
    nome = {7: b"DXT1", 9: b"DXT3", 11: b"DXT5"}[struct.unpack_from("<I", b, 8)[0]]
    dds = b"DDS " + struct.pack("<7I", 124, 0x81007, alt, larg, 0, 0, 1) + bytes(44) + struct.pack("<2I4s5I", 32, 4, nome, 0, 0, 0, 0, 0) + struct.pack("<5I", 0x1000, 0, 0, 0, 0)
    return Image.open(io.BytesIO(dds + b[52 + struct.unpack_from("<I", b, 48)[0]:])).convert("RGBA")


def quadro_v2(b, n, paginas):
    """quadro n de um BAM V2; paginas(numero) -> imagem"""
    _, _, _, of, _, ob = struct.unpack_from("<6I", b, 8)
    w, h, _, _, ini, q = struct.unpack_from("<HHhhHH", b, of + 12 * n)
    im = Image.new("RGBA", (w, h))
    for k in range(ini, ini + q):
        p, sx, sy, bw, bh, x, y = struct.unpack_from("<7I", b, ob + 28 * k)
        im.paste(paginas(p).crop((sx, sy, sx + bw, sy + bh)), (x, y))
    return im


def tom(cor, k):
    return tuple(max(0, min(255, round(c * k))) for c in cor)


def livro(emblema, cor, larg, alt):
    """livro fechado de capa de couro, de frente: lombada, folhas a direita e embaixo, cantos de metal e o emblema no meio"""
    s = 4 if alt > 100 else 8
    w, h = larg * s, alt * s
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    u = h / 100  # a medida toda em centesimos da altura
    x0, y0, x1, y1 = (w - 80 * u) / 2, 4 * u, (w + 80 * u) / 2, 96 * u
    d.rounded_rectangle((x0 + 3 * u, y0 + 3 * u, x1, y1), 5 * u, tom(cor, .45))  # contracapa
    d.rectangle((x0 + 6 * u, y0 + 6 * u, x1 - 2 * u, y1 - 2.5 * u), (214, 196, 156))  # folhas
    for k in range(3):
        d.line((x1 - (3 + 1.1 * k) * u, y0 + 7 * u, x1 - (3 + 1.1 * k) * u, y1 - 3 * u), (158, 138, 100), max(1, round(.35 * u)))
        d.line((x0 + 7 * u, y1 - (3.4 + 1.1 * k) * u, x1 - 3 * u, y1 - (3.4 + 1.1 * k) * u), (158, 138, 100), max(1, round(.35 * u)))
    cx1, cy1 = x1 - 6 * u, y1 - 6 * u
    capa = Image.new("L", (w, h))
    ImageDraw.Draw(capa).rounded_rectangle((x0, y0, cx1, cy1), 4 * u, 255)
    grao = random.Random(233)  # semente fixa: a mesma arte sempre, senao o --conferir reprovaria a propria
    ruido = Image.frombytes("L", (larg, alt), bytes(grao.randrange(175, 236) for _ in range(larg * alt))).resize((w, h), Image.BICUBIC)
    luz = Image.linear_gradient("L").resize((w, h)).point(lambda v: 255 - v // 3)
    couro = ImageChops.multiply(Image.new("RGB", (w, h), tom(cor, 1.45)), Image.merge("RGB", [ImageChops.multiply(ruido, luz)] * 3))
    im.paste(couro, (0, 0), capa)
    d.rounded_rectangle((x0, y0, cx1, cy1), 4 * u, None, tom(cor, .35), max(1, round(1.2 * u)))
    d.rectangle((x0 + 7 * u, y0 + u, x0 + 8.4 * u, cy1 - u), tom(cor, .4))  # vinco da lombada
    for k in (18, 50, 82):  # nervuras
        y = y0 + (cy1 - y0) * k / 100
        d.rounded_rectangle((x0 + .6 * u, y - 1.8 * u, x0 + 7 * u, y + 1.8 * u), 1.5 * u, tom(cor, 1.7), tom(cor, .4), max(1, round(.4 * u)))
    ouro, fio = (196, 154, 74), max(1, round(.8 * u))
    d.rounded_rectangle((x0 + 12 * u, y0 + 5 * u, cx1 - 4 * u, cy1 - 5 * u), 2 * u, None, ouro, fio)
    for px, py, dx, dy in ((cx1, y0, -1, 1), (cx1, cy1, -1, -1)):  # cantoneiras
        d.polygon(((px, py), (px + 13 * u * dx, py), (px, py + 13 * u * dy)), ouro, (92, 66, 24))
    meio, vao = ((x0 + 8.4 * u + cx1) / 2, (y0 + cy1) / 2), 62 * u
    caixa = emblema.getbbox()
    e = emblema.crop(caixa)
    k = vao / max(e.size)
    e = e.resize((max(1, round(e.width * k)), max(1, round(e.height * k))), Image.LANCZOS)
    onde = (round(meio[0] - e.width / 2), round(meio[1] - e.height / 2))
    sombra = Image.new("RGBA", (w, h))
    sombra.paste((0, 0, 0, 170), (onde[0] + round(u), onde[1] + round(1.4 * u)), e.getchannel("A"))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(1.6 * u)))
    im.alpha_composite(e, onde)
    im = im.resize((larg, alt), Image.LANCZOS)
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v > 110 else 0))
    return im


def arte(l):
    """{nome do bam: bytes}: uvlivrN = icone (arrastado e no espaco), uvlivcN = figura da descricao"""
    b, guarda, out = l.ler("biglogo", "bam"), {}, {}
    if b[:8] != b"BAM V2  ":
        raise SystemExit("BIGLOGO.BAM fora do formato conhecido (BAM V2)")

    def paginas(n):
        if n not in guarda:
            guarda[n] = pagina(l.ler(f"mos{n:04d}", "pvrz"))
        return guarda[n]
    for i, j in enumerate(JOGOS, 1):
        n, cor = LIVROS[j]
        e = quadro_v2(b, n, paginas)
        out[f"uvlivr{i}"] = gravar_bam([[(livro(e, cor, 56, 60), 28, 30)], [(livro(e, cor, 32, 32), 0, 0)]])
        out[f"uvlivc{i}"] = gravar_bam([[(livro(e, cor, 220, 240), 110, 120)]])
    return out


def folha(bams, alvo):
    im = Image.new("RGB", (7 * 230, 320), (58, 52, 46))
    for i in range(1, 8):
        g, p, c = bam_foto.quadro(bams[f"uvlivr{i}"], 0), bam_foto.quadro(bams[f"uvlivr{i}"], 1), bam_foto.quadro(bams[f"uvlivc{i}"], 0)
        x = 230 * (i - 1) + 5
        im.paste(c, (x, 4), c)
        im.paste(g, (x + 50, 252), g)
        im.paste(p, (x + 130, 264), p)
    im.save(alvo)


# ---------- conferir

def lida(texto):
    """[(primeira anotacao, jogo)] de uma tabela instalada"""
    return [(int(a), JOGOS[int(n) - 1]) for a, n in re.findall(r"\{(\d+), ([1-7])\}", texto)]


def pela_tabela(fx, x):
    i = bisect.bisect_right([a for a, _ in fx], x) - 1
    return fx[i][1] if i >= 0 else None


def paginas_lidas(texto):
    """{anotacao: (papel, livro ou None)} de uma m_uvlivp.lua"""
    return {int(j): (p, JOGOS[int(n) - 1] if n else None) for j, p, n in re.findall(r"uvLivroPaginas\[(\d+)\] = \{'(abre|fecha|meio)'(?:, ([1-7]))?\}", texto)}


def conferir_paginas(paginas, do_mago, escritas):
    """[defeito]: toda pagina do mago registrada, toda registrada escrita por alguem, abertura e fecho dos dois Vales"""
    ruim = [f"a pagina {j} do mago nao diz que livro abre ou fecha" for j in sorted(set(do_mago) - set(paginas))]
    ruim += [f"a pagina {j} esta registrada e ninguem a escreve" for j in sorted(set(paginas) - set(escritas))]
    ruim += [f"nenhuma pagina fecha o livro do {v}" for v in ("IWD1", "IWD2") if ("fecha", v) not in paginas.values()]
    if ("abre", None) not in paginas.values():
        ruim.append("nenhuma pagina abre os livros dos Vales")
    return ruim


def conferir(l, jogo):
    """[defeito]"""
    ruim, posto = [], l.over.get(TABELA)
    fx = lida(posto.read_text(encoding="utf-8")) if posto else []
    erradas = [j for j, g in sorted(jogo.items()) if pela_tabela(fx, j) != g]
    if not fx:
        ruim.append(f"falta override/{TABELA}")
    elif erradas:
        ruim.append(f"a tabela instalada poe {len(erradas)} anotacoes no livro errado: {erradas[:10]}")
    for i in range(1, 8):
        ruim += [f"falta ou nao abre override/{n}.bam" for n, q in ((f"uvlivr{i}", 2), (f"uvlivc{i}", 1)) if l.ler(n, "bam")[:4] not in (b"BAM ", b"BAMC") or len(bam_foto.ciclos(l.ler(n, "bam"))) != q]
    menu = l.over.get("ui.menu")
    menu = menu.read_text(encoding="utf-8", errors="replace") if menu else ""
    ruim += [f"ui.menu sem {x}" for x in ("name 'UV_LIVRO'", "uvLivroNaMao and uvLivroNaMao()") if x not in menu]
    if PAGINAS in l.over:  # componente 1810
        do_mago = {j for c in MAGOS for j in m.entradas_dlg(l.ler(c, "dlg"))}
        ruim += conferir_paginas(paginas_lidas(l.over[PAGINAS].read_text(encoding="utf-8")), do_mago, jogo)
    else:
        ruim.append(f"falta override/{PAGINAS}: as paginas do mago caem fora dos livros dos Vales (componente 1810)")
    if "m_uvlivr.lua" not in l.over:
        ruim.append("falta override/m_uvlivr.lua (o que o botao chama)")
    roteiros = collections.Counter()
    for n in l.nomes("bcs"):
        t = l.ler(n, "bcs")
        if b"uvlivr" in t.lower():
            roteiros.update(i for i in range(1, 8) if f'"uvlivr{i}"'.encode() in t.lower())
    for i, j in enumerate(JOGOS, 1):
        d = l.ler(f"uvlivr{i}", "itm")
        if not d:
            ruim.append(f"falta uvlivr{i}.itm ({j})")
            continue
        if m.res(d[0x3A:0x42]) != f"uvlivr{i}" or m.res(d[0x58:0x60]) != f"uvlivc{i}":
            ruim.append(f"uvlivr{i}.itm sem o icone ou a figura dele")
        if not roteiros[i]:
            ruim.append(f"nenhuma area entrega o livro {i} ({j})")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--montar", type=Path)
    ap.add_argument("--conferir", action="store_true")
    ap.add_argument("--folha", type=Path)
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    voto, de = provas(l)
    jogo, como, dois = classificar(voto, de)
    erra, fx = erro_do_vizinho(jogo, como), faixas(jogo)
    print(f"{len(jogo)} anotacoes:", dict(collections.Counter(como.values())), "| de dois jogos:", dois)
    print("por jogo:", {j: sum(v == j for v in jogo.values()) for j in JOGOS}, f"| {len(fx)} faixas")
    print(f"a vizinhanca, posta a prova nas de lugar provado, erra {len(erra)} de {sum(c == 'lugar' for c in como.values())}:", erra[:12])
    if faltam := set(JOGOS) - set(jogo.values()):
        print("sem anotacao nenhuma de:", *sorted(faltam))
        return 2
    if a.montar or a.folha:
        bams = arte(l)
        if a.folha:
            folha(bams, a.folha)
        if a.montar:
            a.montar.mkdir(parents=True, exist_ok=True)
            (a.montar / TABELA).write_text(tabela(fx), encoding="utf-8")
            for n, b in bams.items():
                (a.montar / f"{n}.bam").write_bytes(b)
            print(f"{a.montar}: {TABELA} e {len(bams)} desenhos")
    if a.conferir:
        ruim = conferir(l, jogo)
        print(*(ruim or ["livros da saga: tudo no lugar"]), sep="\n")
        return int(bool(ruim))
    return 0


if __name__ == "__main__":
    sys.exit(main())
