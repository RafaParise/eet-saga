#!/usr/bin/env python3
"""boneco_martelo2m.py - P312: o martelo de duas maos (componente 2080): bonecos, icones, itens uvmal0 a uvmal4 e as lojas.

O boneco sai da alabarda do proprio jogo (HB): as poses ficam, a haste encurta (Combat & Tactics: 3 a 4 pes), a lamina sai e entra a cabeca quadrada.

Em cada quadro a haste da a direcao, e a lamina da o lugar da cabeca e para que lado ela aponta (a perspectiva ja vem pronta). Tintas: lamina e cabeca = faixa 5, haste = faixa 4, a mesma conta de cor do jogo.
O icone e o mesmo desenho, na inclinacao dos icones do jogo, com as cores do item. Dado, velocidade e peso: C&T, tabela geral (2d4, 8, 10 lb), docs/ARMAS-LIVROS.md.
Lojas: a regra do gerar_arremesso.py (loja que ja vende arma, ate o melhor encantamento dela e do jogo); o comum sem fim, o magico um por loja.
Uso: python3 boneco_martelo2m.py montar JOGO PASTA --tph ARQ     grava BAM em PASTA e o que o componente 2080 inclui em ARQ (so le o jogo)
     python3 boneco_martelo2m.py conferir JOGO     depois de instalar: boneco completo, numeros do livro, texto e loja em cada jogo da saga
     python3 boneco_martelo2m.py folha JOGO SAIDA.png [ARQUIVO...]     so desenha (ex.: WQLHBA2 WPLHBINV; ICONES = os cinco icones)
"""
import argparse
import concurrent.futures
import io
import re
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_corpos as gc  # noqa: E402
from cobertura_bonecos import BAM, ITM, Jogo  # noqa: E402

METAL, HASTE, PONTA = 5, 4, 0


def faixa(m):
    """a faixa de tinta de cada ponto (0 a 6); -1 = vazio, sombra ou cor fixa"""
    f = (m.astype(int) - 4) // 12
    return np.where((m >= 4) & (m < 88), f, -1)


def eixo(m):
    """(meio, direcao do pe da haste para a cabeca, lamina em pontos) ou None se nao ha lamina a vista"""
    f = faixa(m)
    y, x = np.nonzero(m >= 4)
    if len(x) < 6:
        return None
    p, fp = np.stack([x, y], 1).astype(float), f[y, x]
    haste = p[fp == HASTE] if (fp == HASTE).sum() >= 5 else p
    meio = haste.mean(0)
    d = np.linalg.svd(haste - meio, full_matrices=False)[2][0]
    metal = p[(fp == METAL) | (fp == PONTA)]
    if len(metal) < 3:
        return None
    # a cabeca e a ponta com mais metal; o pe da haste tambem tem um pouco
    t = (metal - meio) @ d
    if (t > 0).sum() < (t < 0).sum():
        d, t = -d, -t
    lamina = metal[t > 0]
    return (meio, d, lamina) if len(lamina) >= 3 else None


def cabeca(t, s, d, n, comp, alto):
    """(onde ha cabeca, tom de 0 a 11) na grade em que t anda ao longo da haste e s atravessa, contados do meio da cabeca"""
    a, b = t / alto, s / comp
    cab = (np.abs(a) <= 1) & (np.abs(b) <= 1)
    # um bloco de ferro: a luz do jogo vem de cima e da esquerda; o tom claro e o de numero menor. Cintas nas duas pontas, chanfro na beira, colar da haste no meio
    luz = -(0.45 * (d[0] * a + n[0] * b) + 0.9 * (d[1] * a + n[1] * b))
    tom = 5 - 2.6 * luz
    fino = 1 / alto
    tom = np.where(np.abs(a) > 1 - 1.3 * fino, tom + np.where(d[1] * a + d[0] * a * 0.5 < 0, -1.5, 2), tom)
    tom = np.where(np.abs(b) > 1 - 1.2 / comp, tom + 1.5, tom)
    if alto > 6:
        cinta = np.abs(np.abs(b) - 0.68) < 0.05
        tom = np.where(cinta, tom + 3, np.where(np.abs(np.abs(b) - 0.76) < 0.035, tom - 2, tom))
        cab &= ~((np.abs(a) > 1 - 2.2 * fino) & (np.abs(b) > 1 - 2.2 / comp))
    return cab, np.clip(np.rint(tom), 0, 11).astype(np.uint8)


def martelo(q, tamanho):
    """o quadro com a cabeca de martelo; tamanho = (meio comprimento, meia altura) da cabeca, em pontos, vista de frente"""
    m, cx, cy = q
    e = eixo(m)
    if e is None:
        return q
    meio, d, lamina = e
    n = np.array([-d[1], d[0]])
    t, s = (lamina - meio) @ d, (lamina - meio) @ n
    onde = np.quantile(t, 0.25)  # a haste do malho e mais curta que a da alabarda
    larga = max(abs(s.max()), abs(s.min()))
    cheio, alto = tamanho
    comp = min(cheio, max(larga, cheio * 0.45))
    folga = int(cheio + alto) + 3
    m2 = np.pad(m, folga)
    f = faixa(m2)
    yy, xx = np.mgrid[:m2.shape[0], :m2.shape[1]]
    dx, dy = xx - folga - meio[0], yy - folga - meio[1]
    tt, ss = dx * d[0] + dy * d[1], dx * n[0] + dy * n[1]
    o = m2.copy()
    grossa = 1.6 if q[0].shape[0] < 120 and cheio < 12 else 3.2
    some = (m2 >= 2) & (tt > t.min() - 2) & ((np.abs(ss) > grossa) | (tt > onde + alto))  # tambem as cores misturadas (88 em diante) da beira da lamina
    o[some] = 0
    # o resto da ponta de metal vira haste
    muda = (m2 >= 4) & (tt > 0) & ~some & (f != HASTE)
    o[muda] = 4 + 12 * HASTE + (o[muda] - 4) % 12
    cab, tom = cabeca(tt - onde, ss, d, n, comp, alto)
    o[cab] = 4 + 12 * METAL + tom[cab]
    return o, cx + folga, cy + folga


def _pinta(m):
    cor = np.array([(255, 60, 60), (60, 255, 60), (60, 60, 255), (255, 255, 0), (200, 130, 60), (190, 205, 235), (255, 0, 255), (90, 90, 90)], float)
    f = faixa(m)
    tom = np.where(f >= 0, 1 - ((m.astype(int) - 4) % 12) / 15, 1)
    return np.where((m > 1)[..., None], cor[f] * tom[..., None], 40).astype(np.uint8)


TAMANHO = (8, 4)  # meio comprimento e meia altura da cabeca no humano (WQL), cuja alabarda mede 67 pontos no golpe A2
FIGURA = (17, 10.5)  # o mesmo na figura do inventario
ALABARDA = 67
LIVRES = [f"V{x}" for x in "CDEFGHIJKLMNOPQRSTUVWXYZ"]
# encantamento: preco, saber, cor da cabeca, cor da haste. Preco e saber da escada da alabarda do jogo (halb02 a 04); as cores +3 e +4 sao as dos martelos de arremesso do mesmo degrau
DEGRAUS = {0: (20, 0, 27, 21), 1: (2000, 30, 30, 29), 2: (3500, 60, 28, 39), 3: (5500, 65, 17, 57), 4: (10000, 80, 99, 92)}
FALA = ["O malho é uma marreta militar feita para as duas mãos: cerca de um metro de cabo e uma cabeça quadrada e pesada de ferro. Era a arma da tropa leve, como os arqueiros, contra cavaleiros derrubados do cavalo.",
        "Como outros malhos, este tem cerca de um metro de cabo e uma cabeça quadrada de ferro. Mas ele também recebeu algumas propriedades mágicas, que o tornam mais eficiente no combate.",
        "A cabeça deste malho foi forjada em aço de primeira e encantada por um mago de ofício. Apesar do peso, ele se levanta com uma facilidade que surpreende.",
        "O aço azulado deste malho leva um encantamento forte, que poucos ferreiros sabem repetir. O golpe cai rápido demais para o peso que tem.",
        "A cabeça dourada deste malho leva um encantamento raro, que fere até criaturas que quase nenhuma arma alcança."]


def tamanho_de(j, altura):
    """a cabeca na escala da raca, pelo comprimento da alabarda dela"""
    maior = 0
    for m, _, _ in gc.le_quadros(j.pega(f"{altura}HBA2", BAM))[0]:
        p = np.argwhere(m >= 4)
        if len(p) > 5:
            maior = max(maior, np.hypot(*np.ptp(p, axis=0)))
    e = float(np.clip(maior / ALABARDA, 0.6, 1.4))
    return TAMANHO[0] * e, TAMANHO[1] * e


def aperta(b):
    return b"BAMCV1  " + len(b).to_bytes(4, "little") + zlib.compress(b, 9)


def tintas(j):
    """as linhas de 12 tons do jogo, do claro ao escuro"""
    from PIL import Image
    p = j.k.ov.get("RANGES12.BMP")
    return np.array(Image.open(io.BytesIO(p.read_bytes() if p else j.k.ler("RANGES12", 1))).convert("RGB"))


def icone(rampas, cor, haste, lado=64):
    """o malho deitado como nos icones do jogo, em RGB com fundo -1"""
    g = lado / 64
    d = np.array([-0.62, -0.785])
    n = np.array([-d[1], d[0]])
    yy, xx = np.mgrid[:lado, :lado] / g
    dx, dy = xx - 18.5, yy - 15.5
    t, s = dx * d[0] + dy * d[1], dx * n[0] + dy * n[1]
    o = np.full((lado, lado, 3), -1)
    cabo = (np.abs(s) <= 1.7) & (t < 0) & (t > -57)
    tom = np.clip(np.rint(5 + 2.2 * s), 1, 10).astype(int)
    tom = np.where((t % 6 < 1.2) & (t < -34), np.minimum(tom + 3, 11), tom)  # a empunhadura enrolada
    o[cabo] = rampas[haste][tom[cabo]]
    pe = (np.abs(s) <= 2.3) & (t <= -55) & (t > -58)
    o[pe] = rampas[cor][tom[pe]]
    cab, tc = cabeca(t, s, d, n, 14.5, 9)
    o[cab] = rampas[cor][tc[cab]]
    return o


def bam_do_icone(rampas, cor, haste):
    """BAM de item: quadro grande (na mochila) e pequeno, como os do jogo; cor 0 = fundo"""
    grande = icone(rampas, cor, haste)
    q = grande.reshape(32, 2, 32, 2, 3).swapaxes(1, 2).reshape(32, 32, 4, 3)
    ha = (q[..., 0] >= 0)
    peq = np.where((ha.sum(2) >= 2)[..., None], (np.where(ha[..., None], q, 0).sum(2) / np.maximum(ha.sum(2), 1)[..., None]).astype(int), -1)
    cores = np.unique(np.concatenate([x[x[..., 0] >= 0] for x in (grande, peq)]), axis=0)
    if len(cores) > 250:
        cores = cores[np.linspace(0, len(cores) - 1, 250).astype(int)]
    pal = np.zeros((256, 4), np.uint8)
    pal[0] = (0, 255, 0, 0)
    pal[2:2 + len(cores), :3] = cores[:, ::-1]
    quadros = []
    for x in (peq, grande):
        m = np.zeros(x.shape[:2], np.uint8)
        ys, xs = np.nonzero(x[..., 0] >= 0)
        m[ys, xs] = 2 + np.abs(x[ys, xs][:, None] - cores[None]).sum(2).argmin(1)
        y0, x0 = ys.min(), xs.min()
        m = m[y0:ys.max() + 1, x0:xs.max() + 1]
        quadros.append((m, int(m.shape[1] // 2) if x is grande else int(-x0), int(m.shape[0] // 2) if x is grande else int(-y0)))
    return aperta(gc.grava_bam(quadros, [[1], [0]], pal.tobytes()))


def _um(t):
    jogo, n, letras, tam = t
    global _J
    if globals().get("_J") is None:
        _J = Jogo(jogo, str(Path(__file__).resolve().parent))
    qs, cic, pal, _ = gc.le_quadros(_J.pega(n, BAM))
    if n.endswith("INV"):
        z = recorta(martelo((gc.mesa([qs[cic[0][0]], qs[cic[0][2]]]), gc.TELA_X, gc.TELA_Y), FIGURA))
        qs, cic, feitos = gc.desmonta(z), [[0, 0, 1, 1]], 1
    else:
        novos = [martelo(q, tam) for q in qs]
        feitos = sum(a is not b for a, b in zip(novos, qs, strict=True))
        qs = novos
    return f"{n[:3]}{letras}{n[5:]}", aperta(gc.grava_bam(qs, cic, pal)), len(qs), feitos


def descricao(e):
    return "\n".join([FALA[e], "", "ESTATÍSTICAS:", "", *([f"PACA0: +{e}"] if e else []), f"Dano: 2d4{f'+{e}' if e else ''} (esmagamento)", f"Fator de Velocidade: {8 - e}",
                      "Tipo de Proficiência: Martelo de Guerra", "Tipo: Duas mãos", "Requer:", " 13 Força", "", "Peso: 10"])


def lojas_do_malho(jogo):
    """{loja: [encantamentos]}"""
    import gerar_arremesso as ga
    l = ga.Leitor(jogo)
    ls = ga.lojas(l, {i.lower() for i in ga.CODIGO.values()} | {f"uvmal{e}" for e in DEGRAUS})
    return {s: [e for e in DEGRAUS if e <= min(m, ga.ESCADA[k][0]) or e == ga.ESCADA[k][0] and m == max(x for q, x in ls.values() if q == k)] for s, (k, m) in ls.items()}, {s: k for s, (k, _) in ls.items()}


def tph(letras, prat):
    L = ["// martelo2m.tph - P312, gerado na hora por ferramentas/boneco_martelo2m.py montar; nao editar a mao", "INCLUDE ~univo_eet/lib/vender.tpa~", "COPY ~univo_eet/martelo2m~ ~override~", ""]
    for e, (preco, saber, cor, haste) in DEGRAUS.items():
        L += [f"COPY_EXISTING ~hamm01.itm~ ~override/uvmal{e}.itm~",
              "  LPF DELETE_EFFECT INT_VAR check_headers = 1 END",
              f"  WRITE_LONG 0x18 ((THIS BOR 0b{'1000010' if e else '10'}) BAND (BNOT 0x1))",
              f"  WRITE_ASCII 0x22 ~{letras}~ #2", "  WRITE_BYTE 0x26 13", f"  WRITE_LONG 0x34 {preco}", f"  WRITE_ASCIIE 0x3a ~uvmal{e}~ #8",
              f"  WRITE_SHORT 0x42 {saber}", "  WRITE_LONG 0x4c 10", f"  WRITE_LONG 0x60 {e}",
              "  READ_LONG 0x64 uv_h", "  PATCH_IF SHORT_AT 0x68 != 1 BEGIN PATCH_FAIL ~hamm01: esperava um ataque so~ END",
              f"  WRITE_ASCIIE (uv_h + 4) ~uvmal{e}~ #8", f"  WRITE_BYTE (uv_h + 0x12) {8 - e}", f"  WRITE_SHORT (uv_h + 0x14) {e}",
              "  WRITE_BYTE (uv_h + 0x16) 4", "  WRITE_BYTE (uv_h + 0x18) 2", f"  WRITE_SHORT (uv_h + 0x1a) {e}",
              "  WRITE_SHORT (uv_h + 0x2c) 52  WRITE_SHORT (uv_h + 0x2e) 28  WRITE_SHORT (uv_h + 0x30) 20  // os golpes do martelo de Essembra, que tambem e de duas maos",
              *(f"  LPF ADD_ITEM_EQEFFECT INT_VAR opcode = 7 target = 1 timing = 2 parameter1 = {c} parameter2 = {p} END" for c, p in ((cor, 21), (haste, 20), (cor, 16))),
              "  SAY NAME1 ~Martelo de Duas Mãos~", f"  SAY NAME2 ~Martelo de Duas Mãos{f' +{e}' if e else ''}~", f"  SAY UNIDENTIFIED_DESC ~{descricao(0)}~", f"  SAY DESC ~{descricao(e)}~", ""]
    grupos = {}
    for s, es in prat.items():
        grupos.setdefault(tuple(es), []).append(s)
    for es, ss in sorted(grupos.items()):
        L += [f"ACTION_FOR_EACH uv_s IN {' '.join(sorted(ss))} BEGIN", "  COPY_EXISTING ~%uv_s%.sto~ ~override~", *(f"    LPF uv_vender INT_VAR lote = 1 {'estoque = 1' if e else 'infinito = 1'} STR_VAR item = ~uvmal{e}~ END" for e in es), "  BUT_ONLY", "END"]
    return "\n".join(L) + "\n"


def montar(jogo, pasta, arq, processos):
    j = Jogo(jogo, str(Path(__file__).resolve().parent))
    nomes = set(j.nomes(BAM))
    usadas = {n[3:5] for n in nomes if re.match(r"W[A-Z]{2}", n)} | {j.pega(n, ITM)[0x22:0x24].decode("latin1").upper() for n in j.nomes(ITM)}
    letras = next(x for x in LIVRES if x not in usadas)
    pasta.mkdir(parents=True)
    fontes = sorted(n for n in nomes if re.match(r"W[A-Z]{2}HB", n) and n[5:] != "OIN")
    com = {n[:3] for n in fontes if n[5:] == "A2"}
    tams = {h: tamanho_de(j, h) for h in com}
    quadros = feitos = 0
    with concurrent.futures.ProcessPoolExecutor(processos) as fila:
        for nome, b, n, f in fila.map(_um, [(jogo, n, letras, tams.get(n[:3], TAMANHO)) for n in fontes], chunksize=4):
            (pasta / f"{nome}.BAM").write_bytes(b)
            quadros, feitos = quadros + n, feitos + f
    r = tintas(j)
    for e, (_, _, cor, haste) in DEGRAUS.items():
        (pasta / f"UVMAL{e}.BAM").write_bytes(bam_do_icone(r, cor, haste))
    prat, _ = lojas_do_malho(jogo)
    arq.write_text(tph(letras, prat), encoding="utf-8")
    print(f"letras {letras}: {len(fontes)} arquivos, {quadros} quadros, {feitos} com cabeca nova ({quadros - feitos} sem lamina a vista); {len(prat)} lojas")
    return 0


def conferir(jogo):
    import gerar_arremesso as ga
    j, ruins = Jogo(jogo, str(Path(__file__).resolve().parent)), []
    l = ga.Leitor(jogo)
    nomes = set(j.nomes(BAM))
    for e, (preco, _, _, _) in DEGRAUS.items():
        n = f"UVMAL{e}"
        if n not in j.nomes(ITM):
            ruins.append(f"{n}: nao existe")
            continue
        b = j.pega(n, ITM)
        h = struct.unpack_from("<I", b, 0x64)[0]
        tem = (struct.unpack_from("<I", b, 0x18)[0] & 2, b[0x31], struct.unpack_from("<I", b, 0x34)[0], struct.unpack_from("<I", b, 0x4C)[0], b[h + 0x16], b[h + 0x18], struct.unpack_from("<h", b, h + 0x1A)[0], b[h + 0x12], b[h + 0x1C])
        quer = (2, 97, preco, 10, 4, 2, e, 8 - e, 2)
        if tem != quer:
            ruins.append(f"{n}: (duas maos, pericia, preco, peso, faces, dados, bonus, velocidade, tipo) {tem}, o certo e {quer}")
        letras = b[0x22:0x24].decode("latin1")
        falta = [x for x in nomes if re.match(r"W[A-Z]{2}HB", x) and x[5:] != "OIN" and f"{x[:3]}{letras}{x[5:]}" not in nomes]
        if letras == "HB" or falta:
            ruins.append(f"{n}: boneco {letras}, faltam {len(falta)} arquivos {falta[:3]}")
        if n not in nomes:
            ruins.append(f"{n}: sem icone")
    prat, de = lojas_do_malho(jogo)
    vende = {}
    for s, es in prat.items():
        tem = {i.lower() for i, *_ in ga.ler_sto(l.ler(s, "sto"))[2]}
        ruins += [f"loja {s}: falta o +{e}" for e in es if f"uvmal{e}" not in tem]
        vende.setdefault(de[s], set()).update(e for e in DEGRAUS if f"uvmal{e}" in tem)
    ruins += [f"{k}: nenhum magico a venda" for k, v in vende.items() if not any(v)] + [f"{k}: sem loja" for k in ga.FRACO if k not in vende]
    print(*(f"{k}: +{max(v)}" for k, v in vende.items()), *ruins, sep="\n")
    print(len(ruins), "erro(s)")
    return bool(ruins)


def recorta(q):
    """de volta a tela da figura do inventario"""
    m, cx, cy = q
    y, x = cy - gc.TELA_Y, cx - gc.TELA_X
    return m[y:m.shape[0] - y, x:m.shape[1] - x]


def folha(jogo, saida, nomes):
    from PIL import Image
    j, linhas = Jogo(jogo, str(Path(__file__).resolve().parent)), []
    for n in nomes:
        if n == "ICONES":
            r = tintas(j)
            ic = np.concatenate([icone(r, c, h) for _, _, c, h in DEGRAUS.values()], 1)
            linhas.append(np.repeat(np.repeat(np.where(ic < 0, 60, ic).astype(np.uint8), 3, 0), 3, 1))
            continue
        q, c, _, _ = gc.le_quadros(j.pega(n, BAM))
        if n.endswith("INV"):
            t = (gc.mesa([q[c[0][0]], q[c[0][2]]]), gc.TELA_X, gc.TELA_Y)
            linhas.append(np.concatenate([np.repeat(np.repeat(_pinta(x[:320, :320]), 2, 0), 2, 1) for x in (t[0], recorta(martelo(t, FIGURA)))], 1))
            continue
        for i in range(0, min(9, len(c)), 2):
            for novo in (False, True):
                tira = np.full((110, 1300, 3), 40, np.uint8)
                for s, k in enumerate(np.linspace(0, len(c[i]) - 1, 10).astype(int)):
                    m, x, y = martelo(q[c[i][k]], tamanho_de(j, n[:3])) if novo else q[c[i][k]]
                    im = _pinta(m)
                    for a in range(m.shape[0]):
                        for b in range(m.shape[1]):
                            u, v = a - y + 85, b - x + 65 + 130 * s
                            if m[a, b] > 1 and 0 <= u < 110 and 0 <= v < 1300:
                                tira[u, v] = im[a, b]
                linhas.append(tira)
    larg = max(x.shape[1] for x in linhas)
    linhas = [np.pad(x, ((0, 0), (0, larg - x.shape[1]), (0, 0)), constant_values=40) for x in linhas]
    Image.fromarray(np.concatenate(linhas)).save(saida)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=["folha", "montar", "conferir"])
    ap.add_argument("jogo", type=Path)
    ap.add_argument("saida", type=Path, nargs="?")
    ap.add_argument("arquivos", nargs="*", default=["WQLHBA2"])
    ap.add_argument("--tph", type=Path)
    ap.add_argument("--processos", type=int, default=4)
    o = ap.parse_args(argv)
    if o.acao == "montar":
        return montar(o.jogo, o.saida, o.tph, o.processos)
    return conferir(o.jogo) if o.acao == "conferir" else folha(o.jogo, o.saida, o.arquivos)


if __name__ == "__main__":
    sys.exit(main())
