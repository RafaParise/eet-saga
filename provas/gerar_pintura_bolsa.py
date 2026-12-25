#!/usr/bin/env python3
"""gerar_pintura_bolsa.py - P198 da EET: toda bolsa (saco, cinturão de munição, estojos, chaveiros) pintável no Rupert, cada tinta só no material dela. Desenho: PINTAR-A-BOLSA.md.

  python3 gerar_pintura_bolsa.py folha JOGO SAIDA.png   os desenhos: de fábrica, as partes em cor falsa e pintados; para olhar
  python3 gerar_pintura_bolsa.py montar JOGO            escreve JOGO/univo_bolsa; não toca no resto do jogo
  python3 gerar_pintura_bolsa.py conferir JOGO          com o mod instalado: toda bolsa com loja tem partes marcadas e desenho. Saída 1 = alguma sem
Instalar depois do univo_item: ./weidu univo_bolsa/univo_bolsa.tp2 --force-install 0
A bolsa não tem boneco, só o ícone, e o jogo inteiro usa poucos: REGRAS diz, à mão, a cor de cada material em cada um. Ícone novo sem regra é acusado, não adivinhado."""
import argparse
import re
import shutil
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import gerar_pintura_item as pi  # noqa: E402
import listar_bolsas as lb  # noqa: E402
import numpy as np  # noqa: E402
from icone_pintado import lab  # noqa: E402

cf, cob, ga, m2 = pi.cf, pi.cob, pi.ga, pi.m2
FONTE = AQUI / "univo_bolsa"
METAL, DETALHE, PANO, COURO, FORA = 0, 1, 2, 4, -1  # as partes da janela de cores; FORA = o que está dentro da bolsa (flecha, frasco, pergaminho)
TUDO = (0, 0, 999, 999)
# ícone: [(material, cores que ele tem no desenho, caixa x0 y0 x1 y1 onde pode estar)]
REGRAS = {
    "IBAG02": [(PANO, "3d2a6e 1f0a45 75659a 0f0524"), (DETALHE, "e0dc20 8f8a10 d8d890 b0a060")],
    "IBAG03": [(COURO, "6b4a20 8a6a35 3a2812 3c302a 54401e"), (DETALHE, "c0a860 a89048 d8c888"), (METAL, "a0a0a0 d8d8d8 808080 f0f0f0")],
    "IBAG04": [(PANO, "2060d0 104070 082040 60a0f0 1020c0 0a5a90"), (DETALHE, "a02038 701828 c03048", (13, 11, 30, 34))],
    "IBAG05": [(COURO, "7a4030 4a2010 a06850 c09080 2a1008"), (METAL, "c0a010 807010 e0d020 504008"), (FORA, "e00000 a00000 ff1010 700000")],
    "IBAG06": [(COURO, "9a6a30 805018 b88850 604010"), (DETALHE, "a08800 c0a800 706000 504400"), (FORA, "4060a0 208090 d0d0e0 302030 6080c0 603020", (8, 1, 23, 8))],
    "IBAGHOLD": [(PANO, "6a5a28 4a4018 8a7a40 2a2408"), (DETALHE, "8a5020 703c14 a06028")],
    "IBDKEYR": [(METAL, "808890 505050 b0b8c0 303030 687078"), (DETALHE, "b07860 805040 e0b0a0 603828")],
    "IGBAG": [(COURO, "8a7060 5a4a3c 3a2c24 b09880 5a3428"), (DETALHE, "802820 601c14 a03c30", (15, 14, 40, 40))],
    "IHBAGNA": [(COURO, "5a4430 3a2a1c 7a6248 241810"), (DETALHE, "6e3820 84482c", (23, 20, 40, 28))],
    "IMISC01": [(COURO, "e0dcd0 a09880 ffffff 605840 705020")],
    "IPBAG": [(COURO, "a07c60 806850 c09c7c 3c201c 28140f 5c4838"), (DETALHE, "702c20 903828 501c14 803024", (10, 23, 37, 43)), (METAL, "a0a0a0 c8c8c8 707070", (10, 23, 37, 43))],
    "ISCASE": [(COURO, "3a3630 24221e 504a40 18140f 402018"), (FORA, "e0c8a0 b09470 f0e0c0 805040", (22, 11, 36, 25)), (METAL, "827e77 6a635c 4b4745", (21, 29, 25, 29)), (METAL, "5a5b5a 555450 64605c", (25, 30, 25, 36)), (DETALHE, "653d32 652f24 512b23 49261e 8a665d 8f8f8b 51362c", (22, 35, 24, 41))],
    "OHHIBAG": [(COURO, "d08020 804808 402000 ffa030")],
    "RGWANDC1": [(COURO, "3c3024 2a2018 54442f 18120c"), (METAL, "80807c a0a09c 5c5c58", (6, 18, 13, 26)), (DETALHE, "207020 104c10 40a040 284820", (6, 24, 13, 32))],
}
NOMES = {PANO: "Tecido", COURO: "Couro", METAL: "Metal", DETALHE: "Detalhe"}
CLARO, VIZINHO = 0.45, 0.35  # a claridade pesa menos que a cor; o voto dos vizinhos tira ponto solto
PREVIA = 2


def hexa(s):
    return np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in s.split()])


def reparte(nome, cor, xy):
    """a parte de cada ponto do ícone"""
    regras = [(p, hexa(s), cx[0] if cx else TUDO) for p, s, *cx in REGRAS[nome]]
    L, custo = lab(cor), []
    for _, cs, (x0, y0, x1, y1) in regras:
        d = np.sqrt((((L[:, None] - lab(cs)[None]) * (CLARO, 1, 1)) ** 2).sum(-1)).min(1)
        custo.append(np.where((xy[:, 0] >= x0) & (xy[:, 0] <= x1) & (xy[:, 1] >= y0) & (xy[:, 1] <= y1), d, 1e6))
    custo = np.stack(custo, 1)
    dono, grade, ix = custo.argmin(1), np.full(xy.max(0) + 3, -1), xy + 1
    for _ in range(2):
        grade[ix[:, 0], ix[:, 1]] = dono
        viz = np.stack([grade[ix[:, 0] + a, ix[:, 1] + b] for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b], 1)
        dono = (custo - VIZINHO * 10 * np.stack([(viz == i).sum(1) for i in range(len(regras))], 1) / 8).argmin(1)
    return np.array([r[0] for r in regras])[dono]


def tons(cor, parte, claro_primeiro):
    """0 a 11 pela claridade, dentro de cada parte; os 3% de cada ponta não esticam a escala"""
    c, out = lab(cor)[:, 0], np.zeros(len(cor), int)
    for p in set(parte.tolist()) - {FORA}:
        i = parte == p
        a, b = np.percentile(c[i], (3, 97))
        out[i] = np.rint(((c[i] - a) / max(b - a, 1)).clip(0, 1) * 11)
    return 11 - out if claro_primeiro else out


def original(cor, parte, tom, graus):
    """{parte: a tinta que mais parece a cor de fábrica}: é o que a janela mostra como cor de agora"""
    G, L, out = lab(np.array(graus)), lab(cor), {}
    for p in sorted(set(parte.tolist()) - {FORA}):
        i = parte == p
        out[p] = int(np.sqrt(((G[:255][:, tom[i]] - L[i][None]) ** 2).sum(-1)).mean(1).argmin())
    return out


class Bolsas:
    def __init__(self, jogo):
        self.j = cob.Jogo(jogo, pi.FERRAMENTAS)
        self.graus = ga.degrades(ga.Fonte(jogo))
        g = lab(np.array(self.graus))[:, :, 0]
        self.claro_primeiro = bool(np.median(g[:, 1] - g[:, 10]) > 0)
        bams, self.item, self.sem = self.j.nomes(cob.BAM), {}, []
        for n, loja in lb.bolsas(jogo).items():
            ic = self.j.pega(n, cob.ITM)[0x3A:0x42].split(b"\0")[0].decode("latin1").upper()
            if ic in REGRAS and ic in bams:
                self.item[n] = ic
            else:
                self.sem.append((n, ic, "com loja" if loja else "sem loja"))
        self.nomes = sorted(set(self.item.values()))
        self.d = {}
        for ic in self.nomes:
            cor, xy, w, h = pi.pontos_do_icone(self.j.pega(ic, cob.BAM))
            parte = reparte(ic, cor, xy)
            tom = tons(cor, parte, self.claro_primeiro)
            self.d[ic] = {"cor": cor, "xy": xy, "w": w, "h": h, "parte": parte, "tom": tom, "orig": original(cor, parte, tom, self.graus)}

    def defeitos(self):
        out = [f"{n}: ícone {ic or '(nenhum)'} sem partes marcadas ({l})" for n, ic, l in self.sem]
        for ic, d in self.d.items():
            for p, *_ in REGRAS[ic]:
                if (n := int((d["parte"] == p).sum())) < 4:
                    out.append(f"{ic}: {NOMES.get(p, 'conteúdo')} ficou com {n} pontos")
        return out


def quadro_previa(d, p):
    """a máscara de uma parte (ou o ícone inteiro, p=None, em índices de paleta) dobrada e no meio da tela de 128x160"""
    larg, alt = ga.TELA
    t = np.zeros((alt, larg), np.uint8)
    dx, dy = ((s - PREVIA * int(v)) // 2 for s, v in ((larg, d["w"]), (alt, d["h"])))
    for (x, y), v in zip(d["xy"], d["indice"] if p is None else np.where(d["parte"] == p, d["tom"] + 1, 0)):
        if v:
            t[dy + PREVIA * y:dy + PREVIA * (y + 1), dx + PREVIA * x:dx + PREVIA * (x + 1)] = v
    return ga.rle(t.tobytes())


def bam_de_fabrica(d):
    """o ícone de fábrica, dobrado, para ficar por baixo da prévia: a parte que não foi pintada tem de continuar como é"""
    cores = np.unique(d["cor"], axis=0)
    d["indice"] = np.array([int(np.flatnonzero((cores == c).all(1))[0]) + 1 for c in d["cor"]])
    pal = bytearray(1024)
    pal[:4] = b"\0\xff\0\0"
    for i, (r, g, b) in enumerate(cores.tolist()):
        pal[4 * (i + 1):4 * (i + 2)] = bytes((b, g, r, 0))
    q = quadro_previa(d, None)
    of, op, ol = 24, 24 + 12 + 4, 24 + 12 + 4 + 1024
    return b"BAM V1  " + struct.pack("<HBB3I", 1, 1, 0, of, op, ol) + struct.pack("<HHhhI", *ga.TELA, 0, 0, ol + 2) + struct.pack("<HH", 1, 0) + bytes(pal) + struct.pack("<H", 0) + q


def tabela(b):
    num = {ic: i + 1 for i, ic in enumerate(b.nomes)}
    s = ["-- Gerado por gerar_pintura_bolsa.py; não editar à mão. uvBoIco = número do desenho de cada bolsa; uvBoCor = a tinta mais parecida com a cor de fábrica de cada parte, por desenho.",
         f"uvBoVazio = {5 * len(num)}", "uvBoIco = {"]
    s += [f"  ['{n}'] = {num[ic]}," for n, ic in b.item.items()] + ["}", "uvBoCor = {"]
    s += [f"  {{ {', '.join(f'[{p}] = {c}' for p, c in b.d[ic]['orig'].items())} }}, -- {ic}" for ic in b.nomes] + ["}"]
    return "\n".join(s) + "\n"


def montar(jogo):
    b = Bolsas(jogo)
    alvo = jogo / "univo_bolsa"
    dados = alvo / "dados"
    shutil.rmtree(dados, ignore_errors=True)
    (dados / "bam").mkdir(parents=True)
    vagas, grandes = [], []
    for i, ic in enumerate(b.nomes):
        d = b.d[ic]
        ga.grava((dados / "bam" / f"UVBOF{i + 1:02d}.bam", bam_de_fabrica(d)))
        vagas += pi.camadas(d["parte"], d["tom"], d["xy"], d["w"], d["h"])
        grandes += [quadro_previa(d, p) for p in pi.PARTES]
    vagas.append(ga.rle(bytes(pi.LADO ** 2)))
    grandes.append(ga.rle(bytes(ga.TELA[0] * ga.TELA[1])))  # o quadro vazio: parte que não muda
    for c in range(256):
        pi.bam_dos_icones((dados / "bam" / f"UVBOI{c:02X}.bam", vagas, b.graus[c]))
        ga.grava((dados / "bam" / f"UVBOG{c:02X}.bam", ga.bam_da_cor(grandes, b.graus[c])))
    (dados / "M_UVITZB.LUA").write_text(tabela(b), encoding="utf-8")
    fundo = "".join(m2.item("label", f"area {x} 148 128 160", f'enabled "uvBoTem({dep})"', 'bam lua "uvBoFabrica()"', "sequence 0", "frame 0") for x, dep in ((402, "false"), (590, "true")))
    (dados / "fundo.menu").write_text(fundo, encoding="utf-8")
    for f in FONTE.iterdir():
        shutil.copyfile(f, alvo / f.name)
    return b


def conferir(jogo):
    b, k = Bolsas(jogo), ga.Fonte(jogo).k
    out = b.defeitos()
    quer = [f"UVBO{t}{c:02X}" for t in "IG" for c in range(256)] + [f"UVBOF{i + 1:02d}" for i in range(len(b.nomes))]
    if faltam := [n for n in quer if (n, ga.BAM) not in k.r]:
        out.append(f"{len(faltam)} desenhos faltando")
    ha = {p.name.lower(): p for p in (jogo / "override").iterdir()}
    if "m_uvitzb.lua" not in ha or ha["m_uvitzb.lua"].read_text(encoding="utf-8") != tabela(b):
        out.append("a tabela das bolsas não é a dos itens de hoje: montar e instalar de novo")
    return out + ([] if "m_uvitzc.lua" in ha else ["sem M_UVITZC.lua"])


FALSAS = {METAL: (90, 200, 255), DETALHE: (255, 230, 0), PANO: (60, 200, 60), COURO: (230, 120, 30), FORA: (255, 0, 160)}


def folha(b, saida, pintar=(37, 46, 93)):
    from PIL import Image, ImageDraw
    E, L = 3, 200
    im = Image.new("RGB", (L * (2 + len(pintar)), L * len(b.nomes)), (110, 110, 120))
    dr = ImageDraw.Draw(im)
    for li, ic in enumerate(b.nomes):
        d = b.d[ic]
        cols = [d["cor"], np.array([FALSAS[p] for p in d["parte"].tolist()])]
        for k, c in enumerate(pintar):  # cada coluna pinta UMA parte: a tinta tem de ficar só nela
            ps = [p for p, *_ in REGRAS[ic] if p != FORA]
            alvo = ps[k % len(ps)]
            cols.append(np.where((d["parte"] == alvo)[:, None], np.array(b.graus[c])[d["tom"]], d["cor"]))
        for co, cores in enumerate(cols):
            t = Image.new("RGB", (int(d["w"]), int(d["h"])), (110, 110, 120))
            for (x, y), v in zip(d["xy"].tolist(), cores.tolist()):
                t.putpixel((x, y), tuple(int(q) for q in v))
            im.paste(t.resize((t.width * E, t.height * E), 0), (co * L + 2, li * L + 4))
        dr.text((L - 60, li * L + 4), ic, fill="white")
    im.save(saida)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=("folha", "montar", "conferir"))
    ap.add_argument("jogo", type=Path)
    ap.add_argument("saida", type=Path, nargs="?")
    a = ap.parse_args(argv)
    jogo = a.jogo.resolve()
    if not (jogo / "chitin.key").is_file():
        ap.error(f"{jogo} não tem chitin.key")
    if a.acao == "conferir":
        falhas = conferir(jogo)
        print(*(falhas or ["univo_bolsa: toda bolsa com partes, desenho e tabela no lugar"]), sep="\n")
        return int(bool(falhas))
    if a.acao == "folha":
        b = Bolsas(jogo)
        folha(b, a.saida)
    else:
        if not re.fullmatch(r"_prova.*|eet-candidata.*|EET.*", jogo.name):
            ap.error("só em cópia de prova ou na candidata")
        b = montar(jogo)
    ruins = b.defeitos()
    print(f"{len(b.item)} bolsas em {len(b.nomes)} desenhos", *(f"{ic}: {d['orig']} pontos " + str({NOMES.get(p, 'fora'): int((d['parte'] == p).sum()) for p in set(d['parte'].tolist())}) for ic, d in b.d.items()), *ruins, sep="\n")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
