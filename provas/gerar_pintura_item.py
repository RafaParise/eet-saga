#!/usr/bin/env python3
"""gerar_pintura_item.py - P127 da EET: monta o mod univo_item, que faz a tinta ficar na PEÇA (arma, escudo, elmo). Desenho e medidas: PINTAR-O-ITEM.md.

  python3 gerar_pintura_item.py montar JOGO      escreve JOGO/univo_item (3843 magias, 256 BAM da prévia, 256 dos ícones, a tabela de cores originais, de peças únicas e de desenhos); 30 s; não toca no resto do jogo
  python3 gerar_pintura_item.py conferir JOGO    com o mod instalado: magias no lugar, tabela igual aos itens de hoje. Saída 1 = refazer (algum .itm mudou de tinta depois)
Instalar: ./weidu univo_item/univo_item.tp2 --force-install 0, depois do 1160 (é ele que dá cor própria a toda parte; sem isso não há cor original para onde voltar)."""
import argparse
import collections
import re
import shutil
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(Path.home() / "Projetos/univo-unificado/entregas-eet"), str(Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas")]
import cobertura_bonecos as cob  # noqa: E402
import cor_e_figura as cf  # noqa: E402
import gerar_aparencias as ga  # noqa: E402
import icone_pintado as ip  # noqa: E402
import iwd2_menus as m2  # noqa: E402
import numpy as np  # noqa: E402
from gerar_unicos import GENERICO  # noqa: E402
from lojas_itens import Leitor, ler_itm, unico  # noqa: E402

FONTE, FERRAMENTAS = AQUI / "univo_item", Path(ga.__file__).resolve().parent
PARTES = (0, 1, 2, 4, 5)  # pele e cabelo não existem em peça nenhuma: conferido ao montar
MAIOR = 2  # a prévia dobra o desenho que couber; o elmo tem uns 30 pontos de lado


# o ícone no lugar da mochila, medido em 14 ícones (25/12/2026): o maior quadro, no centro, encolhido até 42 dos 46 pontos e nunca ampliado
LADO, CABE, CENTRO = 46, 42, 22.7
VAGAS = ("weapon", "shield", "helmet", "group", "ground")  # onde uma peça de pintar pode estar


def efeito(op, p1, p2, alvo=2):  # 2 = o alvo de quem lança: a magia vai solta, sem ActionOverride
    return struct.pack("<HBBIIBBIBB8sIIiII", op, alvo, 0, p1, p2, 1, 0, 0, 100, 0, b"", 0, 0, 0, 0, 0)


def magia(efeitos):
    """o cabeçalho das UVK da janela de cores, com outros efeitos"""
    m = bytearray(ga.magia(2, 1))[:0x9A]
    struct.pack_into("<H", m, 0x72 + 0x1E, len(efeitos))
    return bytes(m) + b"".join(efeitos)


def magias():
    """{nome: bytes}: UVI<lugar><parte><cor> pinta; UVI<lugar>Z tira toda tinta do lugar"""
    out = {f"UVI{s}Z": magia([efeito(337, s << 4 | q, 7) for q in range(7)]) for s in (1, 2, 3)}
    for s in (1, 2, 3):
        for q in PARTES:
            for c in range(256):
                out[f"UVI{s}{q}{c:02X}"] = magia([efeito(337, s << 4 | q, 7), efeito(7, c, s << 4 | q)])
    return out


def figura(b):
    """o desenho do inventário em cinco máscaras de tons, no meio da tela dos bonecos (128x160) e dobrado se couber"""
    larg, alt = ga.TELA
    ms = ga.mascaras(b)
    if any(any(m) for p, m in enumerate(ms) if p not in PARTES):
        raise ValueError("desenho de peça com pele ou cabelo")
    pontos = [(i % larg, i // larg) for m in ms for i, t in enumerate(m) if t]
    if not pontos:
        raise ValueError("desenho vazio")
    x0, y0 = (min(p[q] for p in pontos) for q in (0, 1))
    w, h = (max(p[q] for p in pontos) + 1 - o for q, o in ((0, x0), (1, y0)))
    e = max(1, min(MAIOR, larg // w, alt // h))
    dx, dy, out = (larg - w * e) // 2, (alt - h * e) // 2, []
    for p in PARTES:
        t = bytearray(larg * alt)
        for y in range(h * e):
            for x in range(w * e):
                t[(y + dy) * larg + x + dx] = ms[p][(y // e + y0) * larg + x // e + x0]
        out.append(bytes(t))
    return out


def previa(jogo, cores):
    """({item: número do desenho}, as máscaras de todos em RLE: quadro = 5 x (número - 1) + lugar da parte em PARTES)"""
    j = cob.Jogo(jogo, FERRAMENTAS)
    bams, numero, desenhos, quadros = j.nomes(cob.BAM), {}, {}, []
    for n in cores:
        letras = cob.pedidos(j.pega(n, cob.ITM))[1]
        if f"WPL{letras}INV" not in bams:  # dois elmos de asas, que ninguém do grupo veste
            continue
        if letras not in numero:
            numero[letras] = len(numero) + 1
            quadros += [ga.rle(m) for m in figura(cf.abre(j.pega(f"WPL{letras}INV", cob.BAM)))]
        desenhos[n] = numero[letras]
    return desenhos, quadros


def pontos_do_icone(b):
    """(cor, lugar, largura, altura) dos pontos do ícone que são da peça: sem o vazio nem a sombra, que é o quase preto e a borda dela (escuro com até 4 vizinhos)"""
    qs, pal = cf.quadros(cf.abre(b))
    w, h, px = max(qs, key=lambda q: q[0] * q[1])
    cor = np.array(pal)[np.frombuffer(px, np.uint8)]
    usa = (np.frombuffer(px, np.uint8) > 1) & (cor.max(1) > 24)
    g = np.pad(usa.reshape(h, w).astype(int), 1)
    viz = sum(np.roll(g, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)[1:-1, 1:-1].ravel()
    i = np.flatnonzero(usa & ((viz > 4) | (cor.max(1) > 70)))
    return cor[i], np.stack([i % w, i // w], 1), w, h


def partes_da_figura(b):
    """{parte: (pontos, tons de 0 a 11)} da figura do inventário"""
    out = {}
    for p, m in enumerate(ga.mascaras(b)):
        a = np.frombuffer(m, np.uint8)
        i = np.flatnonzero((a > 0) & (a < 13))
        if len(i) >= 3:
            out[p] = np.stack([i % ga.TELA[0], i // ga.TELA[0]], 1), a[i].astype(int) - 1
    return out


def camadas(parte, tom, xy, w, h):
    """cinco máscaras LADO x LADO, em RLE, com o ícone onde o motor o põe"""
    e = min(1, CABE / max(w, h))
    tela = np.zeros((h, w, 2), int)
    tela[xy[:, 1], xy[:, 0]] = np.stack([parte + 1, tom + 1], 1)
    eixo = np.arange(LADO) + 0.5 - CENTRO
    x, y = np.floor(eixo / e + w / 2).astype(int), np.floor(eixo / e + h / 2).astype(int)
    g = tela[y.clip(0, h - 1)][:, x.clip(0, w - 1)] * (((y >= 0) & (y < h))[:, None] & ((x >= 0) & (x < w)))[..., None]
    return [ga.rle(np.where(g[..., 0] == p + 1, g[..., 1], 0).astype(np.uint8).tobytes()) for p in PARTES]


def numera(j, cores):
    """({item: número do ícone}, [(ícone, letras, é arma, cores)]). Peças de mesmo ícone, desenho e cor dividem o número"""
    bams, chaves, numero = j.nomes(cob.BAM), {}, {}
    for n, c in cores.items():
        b = j.pega(n, cob.ITM)
        tipo, letras = cob.pedidos(b)[:2]
        ic = b[0x3A:0x42].split(b"\0")[0].decode("latin1").upper()
        if c and ic in bams and f"WPL{letras}INV" in bams:
            numero[n] = chaves.setdefault((ic, letras, cf.classe(tipo) == "arma", tuple(c.items())), len(chaves) + 1)
    return numero, list(chaves)


def um_icone(x):
    """(preferência de lado, {lado: camadas}) de um ícone; None = nada que se pinte nele"""
    ic, figura, graus, comprida = x
    cor, xy, w, h = pontos_do_icone(ic)
    if not figura or len(xy) <= 8:
        return None
    pref, lados = ip.reparte(cor, xy, figura, graus, comprida)
    return pref, {s: camadas(*pt, xy, w, h) for s, pt in lados.items()}


def icones(jogo, cores, fila):
    """({item: número do ícone}, as camadas de todos): quadro = 5 x (número - 1) + lugar da parte em PARTES"""
    j, graus = cob.Jogo(jogo, FERRAMENTAS), ga.degrades(ga.Fonte(jogo))
    numero, chaves = numera(j, cores)
    figs = {l: partes_da_figura(cf.abre(j.pega(f"WPL{l}INV", cob.BAM))) for l in {c[1] for c in chaves}}
    pedidos = []
    for ic, letras, comprida, c in chaves:
        fig = {p: x for p, x in figs[letras].items() if p in dict(c)}
        pedidos.append((j.pega(ic, cob.BAM), fig, {p: graus[dict(c)[p]] for p in fig}, comprida))
    feitos, votos, out = list(fila.map(um_icone, pedidos, chunksize=16)), collections.defaultdict(list), []
    for (_, letras, _, _), x in zip(chaves, feitos):
        votos[letras] += [x[0]] if x else []
    for (_, letras, _, _), x in zip(chaves, feitos):
        # a cor sozinha erra o lado de quem tem cabo e cabeça parecidos; os ícones do mesmo desenho quase sempre apontam para o mesmo lado
        out += x[1][-1 if -1 in x[1] and x[0] + 2 * float(np.mean(votos[letras])) < 0 else 1] if x else [ga.rle(bytes(LADO * LADO))] * 5
    return numero, out


def bam_dos_icones(x):
    """como o da prévia, com quadros LADO x LADO"""
    destino, quadros, graus = x
    b = bytearray(ga.bam_da_cor(quadros, graus))
    for i in range(len(quadros)):
        struct.pack_into("<HH", b, 24 + 12 * i, LADO, LADO)
    ga.grava((destino, bytes(b)))


def mochila(menu):
    """as etiquetas que põem a cor por cima do ícone, uma por parte, em cada lugar da mochila que o ui.menu do jogo tem.
    ignoreEvents: sem ele a etiqueta engole o clique e a peça pintada não sai mais do lugar; com a área de 1 ponto o clique passa, mas o motor corta o desenho (os dois vistos em 25/12/2026)"""
    s = ""
    for area, vaga in re.findall(r'slot\s*\{[^{}]*?area\s+(\d+ \d+ \d+ \d+)[^{}]*?slotinfo\s+"characters\[id\]\.equipment\.(\w+)"', menu):
        if vaga.rstrip("0123456789") in VAGAS:
            for p in range(1, 6):
                s += m2.item("label", f"area {area}", f"enabled \"uvItIcTem('{vaga}',{p})\"", f"bam lua \"uvItIcBam('{vaga}',{p})\"", "sequence 0", f"frame lua \"uvItIcQuadro('{vaga}',{p})\"", "align left top", "ignoreEvents")
    if not s:
        raise ValueError("não achei os lugares da mochila no ui.menu")
    return s


def pecas(jogo):
    """({item: {parte: cor original}}, {itens únicos}, [estranhos])"""
    j, l = cob.Jogo(jogo, FERRAMENTAS), Leitor(jogo)
    cores, unicos, estranhos = {}, set(), []
    for n in sorted(j.nomes(cob.ITM)):
        b = j.pega(n, cob.ITM)
        p = cob.pedidos(b)
        cl = p and p[1] and cf.classe(p[0])
        if not cl:
            continue
        t = cf.tintas(b)
        minhas = cf.das_partes(t, cl)
        if 0xFF not in t and set(minhas) - set(PARTES):
            estranhos.append(n)
        cores[n] = {q: c for q, c in sorted(minhas.items()) if q in PARTES}
        i = ler_itm(b)
        nome = l.txt(i["ident"])
        if unico(l.txt(i["geral"]), nome) and not GENERICO.search(nome):
            unicos.add(n)
    return cores, unicos, estranhos


def tabela(cores, unicos, desenhos, ics):
    linhas = ["-- Gerado por gerar_pintura_item.py; não editar à mão. A cor original de cada parte, as peças únicas e o desenho de cada uma na prévia e no ícone.", "uvItOrig = {"]
    linhas += [f"  ['{n}'] = {{ {', '.join(f'[{q}] = {c}' for q, c in x.items())} }}," for n, x in cores.items() if x]
    return "\n".join(linhas + ["}", "uvItUnico = {"] + [f"  ['{n}'] = true," for n in sorted(unicos)] + ["}", "uvItDes = {"] + [f"  ['{n}'] = {d}," for n, d in desenhos.items()] + ["}", "uvItIco = {"] + [f"  ['{n}'] = {d}," for n, d in ics.items()] + ["}"]) + "\n"


def menus():
    """a janela UV_PECA inteira e o botão que a abre, para a CHARACTER_COLOR; as peças de desenho são as da interface (iwd2_menus.py)"""
    i = m2
    s = i.item("label", "area 0 0 1024 768", "mosaic UI2APAR") + i.rotulo("lua \"'Pintar arma, escudo e elmo'\"", 174, 22, 452, 29, estilo="title")
    s += i.item("text", "area 222 83 580 26", 'text lua "uvItTexto()"', 'text style "label"', "text point 11", "text align center center")
    s += i.item("list", "column { width 100", "\tlabel { area 0 0 262 46 fill 90 74 40 160 enabled \"rowNumber == uvItLinha\" }",
                "\tlabel { area 4 3 40 40 bam UI2SLOT icon lua \"uvItLinhas[rowNumber].icone\" }",
                "\tlabel { area 50 0 210 46 text lua \"uvItLinhas[rowNumber].nome\" text style 'normal' text point 10 text align left center }", "}",
                "area 36 152 288 460", "rowheight 46", "hidehighlight", 'table "uvItLinhas"', "var uvItLinha", "scrollbar 'UI2ROLA'", 'action "uvItEscolhe()"')
    for x, depois in ((402, "false"), (590, "true")):
        ha = f'enabled "uvItTemFig({depois})"'
        s += i.item("text", f"area {x - 52} 152 60 20", f"text lua \"'{'Depois' if depois == 'true' else 'Agora'}'\"", "text style 'normal'", "text point 10", "text align left center", ha)
        for p in range(1, 6):
            s += i.item("label", f"area {x} 148 128 160", ha, f'bam lua "uvItFigBam({p},{depois})"', "sequence 0", f'frame lua "uvItFigQuadro({p})"')
    s += i.item("text", "area 726 152 262 150", 'text lua "uvItSobre()"', "text style 'normal'", "text point 12", "text align left center")
    for p in range(1, 6):
        x = 347 + 93 * (p - 1)
        ha = f'enabled "uvItParteDe({p}) ~= nil"'
        s += i.item("label", f"area {x + 25} 330 42 42", "bam UVACOR", "sequence 0", f'frame lua "uvItCor({p})"', ha)
        s += i.item("text", f"area {x} 372 91 20", f'text lua "uvItRotulo({p})"', "text style 'normal'", "text point 10", "text align center center")
        s += i.item("label", f"area {x} 329 91 64", f'enabled "uvItParte == {p} and uvItParteDe({p}) ~= nil"', "fill 220 190 110 45")
        s += i.item("button", f"area {x} 329 91 64", ha, f'action "uvItParte = {p}"')
    s += i.item("label", "area 347 402 650 253", "mosaic UVAGRAD")
    n = "(rowNumber - 1) * 25 + {}"
    s += i.item("list", *(f"column {{ width 4 label {{ area 0 0 26 23 bam UVAMARC sequence 0 frame lua \"uvItCor(uvItParte) == {n.format(c)} and 1 or 0\" }} }}" for c in range(1, 26)),
                "area 347 402 650 253", "rowheight 23", "hidehighlight", 'table "makeTable(11)"', "var uvItLinhaCor",
                f'action "uvItClica({n.replace("rowNumber", "uvItLinhaCor").format("math.min(math.max(cellNumber or 1, 1), 25)")})"')
    s += i.tecla("return", "uvItPaga()") + i.tecla("escape", "uvItFecha()")
    s += i.botao("lua \"'Outra pessoa'\"", 32, 550, "uvItOutra()", 'clickable lua "Infinity_GetNumCharacters() > 1"')
    s += i.botao("lua \"'Voltar ao Rupert'\"", 342, 550, "uvItFecha()")
    s += i.botao("lua \"'Pintar'\"", 478, 550, "uvItPaga()", 'clickable lua "uvItPode()"', ciclo=1)
    s += i.botao("lua \"'Cor original'\"", 647, 550, "uvItVolta()", 'clickable lua "uvItPodeVoltar()"', ciclo=1)
    botao = i.botao("lua \"'Arma, escudo, elmo'\"", 178, 550, "Infinity_PushMenu('UV_PECA', 0, 0)", 'enabled "uvModo ~= nil and uvModo.rupert ~= nil and uvItAbre ~= nil"')
    return {"UV_PECA": i.menu("UV_PECA", s, "align center center", "ignoreesc", "modal", "onOpen", i.lua("uvItAbre()")), "botao": botao}


def montar(jogo):
    cores, unicos, estranhos = pecas(jogo)
    alvo = jogo / "univo_item"
    dados = alvo / "dados"
    shutil.rmtree(dados, ignore_errors=True)
    (dados / "spl").mkdir(parents=True)
    for n, b in magias().items():
        (dados / "spl" / f"{n}.spl").write_bytes(b)
    desenhos, quadros = previa(jogo, cores)
    (dados / "bam").mkdir()
    graus = ga.degrades(ga.Fonte(jogo))
    for c in range(256):
        ga.grava((dados / "bam" / f"UVIF{c:02X}.bam", ga.bam_da_cor(quadros, graus[c])))
    with ProcessPoolExecutor(5) as fila:
        ics, quadros_ic = icones(jogo, cores, fila)
        list(fila.map(bam_dos_icones, ((dados / "bam" / f"UVIC{c:02X}.bam", quadros_ic, graus[c]) for c in range(256)), chunksize=8))
    (dados / "mochila.menu").write_text(mochila((jogo / "override" / "ui.menu").read_text(encoding="utf-8")), encoding="utf-8")
    (dados / "M_UVITED.LUA").write_text(tabela(cores, unicos, desenhos, ics), encoding="utf-8")
    for n, x in menus().items():
        (dados / f"{n}.menu").write_text(x, encoding="utf-8")
    for f in FONTE.iterdir():
        shutil.copyfile(f, alvo / f.name)
    return cores, unicos, estranhos


def conferir(jogo):
    k = ga.Fonte(jogo).k
    falhas = [f"{len(faltam)} magias faltando"] if (faltam := [n for n in magias() if (n, ga.SPL) not in k.r]) else []
    falhas += [f"{len(faltam)} desenhos da prévia ou dos ícones faltando"] if (faltam := [c for c in range(512) if (f"UVI{'FC'[c >> 8]}{c & 255:02X}", ga.BAM) not in k.r]) else []
    ha = {p.name.lower(): p for p in (jogo / "override").iterdir()}
    posta = ha["m_uvited.lua"].read_text(encoding="utf-8") if "m_uvited.lua" in ha else ""
    cores, unicos, _ = pecas(jogo)
    falhas += [] if posta == tabela(cores, unicos, previa(jogo, cores)[0], numera(cob.Jogo(jogo, FERRAMENTAS), cores)[0]) else ["a tabela de cores originais não é a dos itens de hoje: montar e instalar de novo"]
    return falhas + ([] if "m_uvitem.lua" in ha else ["sem M_UVITEM.lua"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=("montar", "conferir"))
    ap.add_argument("jogo", type=Path)
    a = ap.parse_args(argv)
    jogo = a.jogo.resolve()
    if not (jogo / "chitin.key").is_file():
        ap.error(f"{jogo} não tem chitin.key")
    if a.acao == "conferir":
        falhas = conferir(jogo)
        print(*(falhas or ["univo_item: magias e tabela no lugar"]), sep="\n")
        return int(bool(falhas))
    if not re.fullmatch(r"_prova.*|eet-candidata.*|EET.*", jogo.name):
        ap.error("só em cópia de prova ou na candidata")
    cores, unicos, estranhos = montar(jogo)
    vazias = [n for n, x in cores.items() if not x]
    print(f"{len(cores)} peças, {len(unicos)} únicas, {len(vazias)} sem cor original, {len(estranhos)} com parte fora das cinco", *vazias[:20], *estranhos[:20])
    return int(bool(estranhos))


if __name__ == "__main__":
    sys.exit(main())
