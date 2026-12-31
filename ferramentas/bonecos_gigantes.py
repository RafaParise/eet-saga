#!/usr/bin/env python3
"""bonecos_gigantes.py - P122: o boneco do mapa dos itens gigantes, a arma do proprio jogo ampliada em volta do CABO (a mao nao sai do lugar).

Quem cresce, e quanto, sai de docs/itens-gigantes.json (itens_gigantes.py). Cada par (boneco do jogo, escala) ganha duas letras novas; cor e poses sao as do jogo.
O cabo de cada quadro e o que mao_e_arma.py mede no corpo de referencia; quadro sem cabo visivel usa o do quadro vizinho do mesmo movimento.
Escudo e elmo crescem em volta do meio deles. A figura do inventario (WP?..INV) cresce em volta da mao, que e a ponta de baixo da clava comum,
mas so ate a borda dos 128 por 160 pontos que o motor pinta: dali em diante engorda sem alongar, para a ponta nao sair cortada.
O icone nao muda: o de 64 por 64 ja enche a casa da mochila.
Uso: python3 bonecos_gigantes.py montar JOGO PASTA [--processos 4]     grava os BAM novos em PASTA, a lista item -> letras em PASTA-letras.json e, com --tph ARQ, o que o componente 1200 inclui
     python3 bonecos_gigantes.py conferir JOGO     depois de instalar: letras novas com todo desenho que a comum tem, e so elas mudaram no item (penalidade igual)
     python3 bonecos_gigantes.py folha JOGO SAIDA.png [--letras WH] [--escala 1.4] [--altura WQL] [--mov A1,G1]     so desenha, nada instalado
"""
import argparse
import concurrent.futures
import json
import re
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_corpos as gc  # noqa: E402
import mao_e_arma as mao  # noqa: E402
from cobertura_bonecos import BAM, ITM, Jogo  # noqa: E402


DECISOES = Path(__file__).resolve().parent.parent / "docs/itens-gigantes.json"
VAO = 0.6  # ate onde, do cabo a ponta, a arma antiga pode aparecer por baixo: a cabeca do martelo e a lamina ficam depois disso


# os corpos antigos do BG1 em que a mao mais aparece (medido em 25/12: 61% a 84% dos quadros do golpe A1; o resto usa o vizinho)
mao.REFERENCIA = {**mao.REFERENCIA, "WPL": "QOMC1", "WPM": "QOFR1", "WPS": "QIFF1"}
LIVRES = [f"V{x}" for x in "0123456789ABCDEFGH"]  # letras de boneco que nenhum item nem arquivo do jogo usa (conferido ao montar)
TELA_DO_BONECO = (128, 160)  # o motor pinta a figura do inventario nesta tela e corta o resto; a area do menu nao muda isso (foto de 25/12 com 160 e 176 de altura)
RETAS = ("WH", "HB", "S2", "CL", "AX")  # so arma de haste ou lamina reta: no arco, a antiga por baixo aparece como um arco dobrado


def _blocos(n, n0, centro, e, lim):
    """de onde a onde, no desenho quadruplicado, vai cada linha (ou coluna) nova"""
    d = np.arange(n + 1) + n0 - centro
    d = np.clip(d / np.where(d < 0, *(e if isinstance(e, tuple) else (e, e))) + centro, 0, lim) * 4
    a, b = d[:-1], d[1:]
    a, b = np.rint(a).astype(int), np.rint(b).astype(int)
    return a, np.minimum(np.maximum(b, a + 1), lim * 4)


def _tinta_do_bloco(g, linhas, colunas):
    """em cada bloco com metade ou mais de desenho: a tinta que mais aparece (empate, a de numero menor), no tom do meio"""
    (a, b), (c, d) = linhas, colunas
    soma = np.pad((g > 0).cumsum(0, dtype=np.int32).cumsum(1), ((1, 0), (1, 0)))
    cheios = soma[b][:, d] - soma[a][:, d] - soma[b][:, c] + soma[a][:, c]
    area = np.maximum(b - a, 0)[:, None] * np.maximum(d - c, 0)[None]
    o = np.zeros(area.shape, np.uint8)
    ys, xs = np.nonzero((area > 0) & (cheios * 2 >= area))
    kl, kc = max(1, int((b - a).max())), max(1, int((d - c).max()))
    for i in range(0, len(ys), 20000):
        y, x = ys[i:i + 20000], xs[i:i + 20000]
        l, k = a[y, None] + np.arange(kl), c[x, None] + np.arange(kc)
        dentro = (l < b[y, None])[:, :, None] & (k < d[x, None])[:, None]
        v = np.where(dentro, g[np.minimum(l, g.shape[0] - 1)[:, :, None], np.minimum(k, g.shape[1] - 1)[:, None]], 0).reshape(len(y), -1)
        v = np.sort(v, 1)
        n = v.astype(int)
        tinta = np.where(n < 4, 0, np.where(n < 88, 1 + (n - 4) // 12, 100 + n // 16))
        tinta[n == 0] = -1
        vezes = (tinta[:, :, None] == tinta[:, None]).sum(2)
        vezes[n == 0] = 0
        ganha = np.where(vezes == vezes.max(1, keepdims=True), tinta, 999).min(1, keepdims=True)
        da = tinta == ganha
        meio = da.argmax(1) + da.sum(1) // 2  # em ordem de cor, a mesma tinta fica junta
        o[y, x] = v[np.arange(len(y)), meio]
    return o


def amplia(q, onde, e, vao=VAO):
    """o quadro (matriz, cx, cy) ampliado e vezes; o ponto `onde`, medido do pe, fica parado. Cada ponto novo leva a tinta que mais aparece debaixo dele, no tom do meio.
    e = um numero, ou ((esquerda, direita), (cima, baixo))"""
    ex, ey = e if isinstance(e, tuple) else ((e, e), (e, e))
    m, cx, cy = q
    if m.size <= 1 or not (m > 0).any():
        return q
    h, w = m.shape
    hx, hy = onde[0] + cx, onde[1] + cy
    g4 = gc._dobra(gc._dobra(m))
    x0, y0 = int(np.floor(hx - hx * ex[0])), int(np.floor(hy - hy * ey[0]))
    x1, y1 = int(np.ceil(hx + (w - hx) * ex[1])), int(np.ceil(hy + (h - hy) * ey[1]))
    if vao:  # cabo fora do retangulo: a arma cresce para longe dele, e a antiga ainda tem de caber por baixo
        x0, y0, x1, y1 = min(x0, 0), min(y0, 0), max(x1, w), max(y1, h)
    o = _tinta_do_bloco(g4, *(_blocos(n1 - n0, n0, c, lado, lim) for n0, n1, c, lim, lado in ((y0, y1, hy, h, ey), (x0, x1, hx, w, ex))))
    # o que o corpo tapava ficou de fora do desenho, e o vao cresce junto: perto do cabo, a arma no tamanho antigo passa por baixo e fecha a haste
    ys, xs = np.nonzero(m > 1)
    r = np.hypot(xs - hx, ys - hy)
    if vao and len(r):
        perto = r <= vao * r.max()
        yy, xx = ys[perto] - y0, xs[perto] - x0
        vazio = o[yy, xx] == 0
        o[yy[vazio], xx[vazio]] = m[ys[perto][vazio], xs[perto][vazio]]
    return o, cx - x0, cy - y0


def cabos_do_movimento(med, altura, letras, extra, mov):
    """no parado e andando (G1) o corpo vem em varios arquivos (G1, G11 a G19) e a arma em um so: junta o cabo de todos"""
    if mov != "G1":
        return med.cabos(altura, letras, extra, mov)
    out = {}
    for m in sorted(x for x in mao.GOLPES if x.startswith("G1")):
        for k, v in med.cabos(altura, letras, extra, m).items():
            out.setdefault(k, v)
    return out


def cabos_de(quadros, ciclos, achados):
    """{quadro: cabo}; achados = {(ciclo, posicao): cabo}. Sem cabo visivel: o do vizinho mais perto no mesmo ciclo; ciclo inteiro sem: o ponto da arma mais perto do meio do corpo."""
    out, chutes = {}, 0
    for i, c in enumerate(ciclos):
        tem = [k for k in range(len(c)) if (i, k) in achados]
        for k, q in enumerate(c):
            if q in out or q >= len(quadros):
                continue
            if (i, k) in achados:
                out[q] = achados[i, k]
                continue
            chutes += 1
            p = mao.pontos(quadros[q], 2)
            alvo = achados[i, min(tem, key=lambda t: abs(t - k))] if tem else np.array([0.0, -28.0])
            out[q] = p[np.hypot(*(p - alvo).T).argmin()] if len(p) else alvo
    return out, chutes


def sem_quadro_fora(quadros, ciclos):
    """102 arquivos de fabrica apontam o quadro 65535, que nao existe: para medir, ele vira um quadro vazio"""
    n = len(quadros)
    return [*quadros, (np.zeros((1, 1), np.uint8), 0, 0)], [[k if k < n else n for k in c] for c in ciclos]


def assenta_no_corpo(letras):
    """escudo (C?, D?) e elmo (H?); clava CL, besta CB e alabarda HB comecam com as mesmas letras, mas vao na mao"""
    return letras[0] in "CDH" and letras not in ("CL", "CB", "HB")


def meio_da_peca(q):
    """escudo e elmo nao tem cabo: crescem em volta do meio"""
    p = mao.pontos(q, 2)
    return (p.min(0) + p.max(0)) / 2 if len(p) else np.zeros(2)


def pares_de(jogo, decisoes):
    """{(letras do jogo, escala): [itens]}"""
    out = {}
    for n, (_, e, _) in sorted(decisoes["sim"].items()):
        out.setdefault((jogo.pega(n, ITM)[0x22:0x24].decode("latin1"), e), []).append(n)
    return out


def alturas(jogo):
    """{altura: (altura onde o cabo se mede, sx, sy)}: as de referencia e as das racas novas"""
    racas = {r[4]: (r[3], r[5], r[6]) for r in gc.RACAS.values()}
    return {**{h: (h, 1.0, 1.0) for h in mao.REFERENCIA}, **racas}


def cabe(p, onde, e, piso):
    """a escala de cada lado, ((esquerda, direita), (cima, baixo)), para a figura acabar dentro da tela do boneco: a lamina engorda e a ponta aparece.
    piso = o menor encolhimento aceito onde a arma comum ja passa da tela (racas grandes); com 1, ali fica como a comum"""
    out = []
    for i, tela in enumerate(TELA_DO_BONECO):
        antes, depois = onde[i] - p[:, i].min(), p[:, i].max() + 1 - onde[i]
        out.append(tuple(e if tem <= 0 else float(np.clip(vaga / tem, piso, e)) for vaga, tem in ((onde[i] - 1, antes), (tela - 1 - onde[i], depois))))
    return tuple(out)


def figura_do_inventario(quadros, cic, onde, e, piso=0.65):
    """as duas metades da figura viram uma tela so, crescem juntas ate a borda da tela do boneco e voltam a ser duas"""
    t = gc.mesa([quadros[cic[0][0]], quadros[cic[0][2]]])
    p = mao.pontos((t, gc.TELA_X, gc.TELA_Y), 1)
    m, cx, cy = amplia((t, gc.TELA_X, gc.TELA_Y), onde, cabe(p, onde, e, piso) if len(p) else e, 0)
    o = np.zeros_like(t)
    y0, x0 = gc.TELA_Y - cy, gc.TELA_X - cx
    a, b, c, d = max(0, y0), min(o.shape[0], y0 + m.shape[0]), max(0, x0), min(o.shape[1], x0 + m.shape[1])
    o[a:b, c:d] = m[a - y0:b - y0, c - x0:d - x0]
    return gc.desmonta(o), [[0, 0, 1, 1]]


def mao_da_figura(quadros, cic):
    """a clava comum acaba dentro da mao: a ponta de baixo dela e o cabo de todas as armas daquela altura"""
    p = mao.pontos((gc.mesa([quadros[cic[0][0]], quadros[cic[0][2]]]), gc.TELA_X, gc.TELA_Y), 2)
    return p[p[:, 1] >= p[:, 1].max() - 4].mean(0)


def _figura(j, n, novas, e):
    """(nome novo, bytes) da figura do inventario n, WP?..INV"""
    qs, cic, pal, _ = gc.le_quadros(j.pega(n, BAM))
    letras, piso = n[3:5], 0.65
    if assenta_no_corpo(letras):
        onde = meio_da_peca((gc.mesa([qs[cic[0][0]], qs[cic[0][2]]]), gc.TELA_X, gc.TELA_Y))
        piso = 1  # escudo e elmo assentam no corpo: nunca menores que os comuns
    else:
        onde = mao_da_figura(*gc.le_quadros(j.pega(f"{n[:3]}CLINV", BAM))[:2])
    return f"{n[:3]}{novas}{n[5:]}", gc.grava_bam(*figura_do_inventario(qs, cic, onde, e, piso), pal)


def _uma(t):
    """(nome novo, bytes, quadros, sem cabo medido) de um arquivo"""
    jogo, h, de, sx, sy, letras, novas, e, resto = t
    global _J
    if globals().get("_J") is None:
        _J = Jogo(jogo, str(Path(__file__).resolve().parent))
    memo = {}

    def le(n):
        if n not in memo:
            try:
                memo[n] = gc.le_quadros(_J.pega(n, BAM))
            except KeyError:
                memo[n] = None
        return memo[n]
    qs, cic, pal, _ = le(f"{h}{letras}{resto}")
    if assenta_no_corpo(letras):
        onde, chutes = {i: meio_da_peca(q) for i, q in enumerate(qs)}, 0
    else:
        extra, mov = ("O", resto[1:]) if resto[0] == "O" else ("", resto)
        med = mao.Medidor(lambda n: (b := le(n)) and sem_quadro_fora(*b[:2]), {})
        achados = {k: v * (sx, sy) for k, v in cabos_do_movimento(med, de, letras, extra, mov).items()}
        onde, chutes = cabos_de(qs, cic, achados)
    novos = [amplia(q, onde[i], e, VAO if letras in RETAS else 0) if i in onde else q for i, q in enumerate(qs)]
    b = gc.grava_bam(novos, cic, pal)
    return f"{h}{novas}{resto}", b"BAMCV1  " + len(b).to_bytes(4, "little") + zlib.compress(b, 9), len(qs), chutes


def lista_de(pasta):
    """ao lado da pasta, e nao dentro: a pasta inteira vai para o override"""
    return pasta.with_name(pasta.name + "-letras.json")


def montar(jogo, pasta, processos):
    j = Jogo(jogo, str(Path(__file__).resolve().parent))
    nomes = set(j.nomes(BAM))
    pares = pares_de(j, json.loads(DECISOES.read_text(encoding="utf-8")))
    usadas = {n[3:5] for n in nomes if re.match(r"W[A-Z]{2}", n)} | {j.pega(n, ITM)[0x22:0x24].decode("latin1").upper() for n in j.nomes(ITM)}
    livres = [x for x in LIVRES if x not in usadas]
    letras, tarefas = {}, []
    for ((velhas, e), itens), novas in zip(sorted(pares.items()), livres, strict=False):
        letras.update(dict.fromkeys(itens, [novas, velhas, e]))
        for h, (de, sx, sy) in alturas(j).items():
            tarefas += [(jogo, h, de, sx, sy, velhas, novas, e, n[5:]) for n in sorted(nomes) if n.startswith(h + velhas) and not n.endswith("INV") and n[5:] not in ("OIN",)]
    assert len({v[0] for v in letras.values()}) == len(pares), "faltaram letras livres"
    pasta.mkdir(parents=True, exist_ok=True)
    letras_antes = lista_de(pasta)
    if letras_antes.exists() and json.loads(letras_antes.read_text(encoding="utf-8")) != letras:
        raise SystemExit("esta pasta foi feita com outras letras ou escalas: use uma nova")
    letras_antes.write_text(json.dumps(letras, indent=1), encoding="utf-8")
    todas = len(tarefas)
    tarefas = [t for t in tarefas if not (pasta / f"{t[1]}{t[6]}{t[8]}.BAM").exists()]  # parou no meio: continua. Mudou o jogo ou o programa: pasta nova
    quadros = chutes = peso = 0
    with concurrent.futures.ProcessPoolExecutor(processos) as fila:
        for nome, b, n, c in fila.map(_uma, tarefas, chunksize=4):
            (pasta / "meio.tmp").write_bytes(b)
            (pasta / "meio.tmp").rename(pasta / f"{nome}.BAM")
            quadros, chutes, peso = quadros + n, chutes + c, peso + len(b)
    for (velhas, e), novas in zip(sorted(pares), livres, strict=False):
        for n in sorted(x for x in nomes if x.startswith("WP") and x[3:] == f"{velhas}INV"):
            nome, b = _figura(j, n, novas, e)
            (pasta / f"{nome}.BAM").write_bytes(b"BAMCV1  " + len(b).to_bytes(4, "little") + zlib.compress(b, 9))
    print(f"{len(letras)} itens, {len(pares)} desenhos, {todas} arquivos ({len(tarefas)} feitos agora), {peso / 1e6:.1f} MB; {quadros} quadros, {chutes} com o cabo do vizinho")
    print(*(f"  {n}: {a} (era {b}, x{e})" for n, (a, b, e) in sorted(letras.items())), sep="\n")
    return 0


def tph(letras):
    """o que o componente inclui: os desenhos e as duas letras de cada item, mais nada"""
    out = ["// gigantes.tph - P122, gerado por bonecos_gigantes.py montar; nao editar a mao", "COPY ~%MOD_FOLDER%/gigantes~ ~override~"]
    for n, (novas, velhas, _) in sorted(letras.items()):
        out += [f"COPY_EXISTING ~{n.lower()}.itm~ ~override~", "  READ_ASCII 0x22 uv_l (2)", f"  PATCH_IF ~%uv_l%~ STRING_EQUAL_CASE ~{velhas}~ BEGIN", f"    WRITE_ASCII 0x22 ~{novas}~ #2", "  END", "BUT_ONLY"]
    return "\n".join(out) + "\n"


def sem_cor(b):
    """o item sem as letras do boneco e sem os efeitos de cor (7), que o 1160 acrescenta, nem o que os componentes das armas mudam depois (dano contra grandes, 179; tipo de dano; texto; o treino do arco do 2270, conferido em cadencia_de_longe.py; a Forca de longe do 2280, conferida em forca_de_longe.py; a das duas maos e a do arremesso, 2580 e 2600): cabecalho, ataques e efeitos em ordem"""
    ph, nh, pf, ig, ng = struct.unpack_from("<IHIHH", b, 0x64)
    ef = lambda i, k: [bytes(b[o:o + 48]) for o in range(pf + 48 * i, pf + 48 * (i + k), 48) if (op := struct.unpack_from("<H", b, o)[0]) not in (7, 179) and not (op == 177 and bytes(b[o + 20:o + 28]).rstrip(b"\0").upper() in (b"UVARCP", b"UVARCT")) and not (op == 272 and bytes(b[o + 20:o + 28]).rstrip(b"\0").upper() in (b"UVFLVD", b"UVFLVQ", b"UVFLVF", b"UVF2V", b"UVF3V", b"UVF3W"))]  # noqa: E731
    vigiada = any(x in bytes(b[pf + 48 * ig:pf + 48 * (ig + ng)]).upper() for x in (b"UVFLVD", b"UVFLVQ", b"UVFLVF"))
    b = bytearray(b)
    for o in range(ph, ph + 56 * nh, 56):  # arma de longe que se larga: as marcas da Forca (1, 4 e 8) sao do 2280
        if b[o] in (2, 4) and (vigiada or struct.unpack_from("<H", b, 0x1C)[0] in (0x0F, 0x12, 0x18, 0x10) and b[0x18] & 4):
            b[o + 0x26] &= 0xF2
    cab = [bytes(b[o:o + 0x1C]) + bytes(b[o + 0x22:o + 0x38]) for o in range(ph, ph + 56 * nh, 56)]
    seus = [ef(*struct.unpack_from("<HH", b, o + 0x20)[::-1]) for o in range(ph, ph + 56 * nh, 56)]
    return bytes(b[:0x22]) + bytes(b[0x24:0x54]) + bytes(b[0x58:0x64]), cab, seus, ef(ig, ng)


def decidido(n, b):
    """o item de antes do 1200 com os efeitos de vestir que o 2420 mudou depois, por decisao nossa (docs/ITENS-EM-EQUILIBRIO.md); o proprio 2420 se confere em equilibrio_de_itens.py"""
    from equilibrio_de_itens import MUDA
    quer, b = {**MUDA.get(n.lower(), ({}, ""))[0], **({(op, 0): 5 for op in (86, 87, 88)} if n.lower() == "ushld3b" else {})}, bytearray(b)  # o 2670 pos o escudo em 5%
    pf, i, k = struct.unpack_from("<IHH", b, 0x6A)
    for o in range(pf + 48 * i, pf + 48 * (i + k), 48):
        c = struct.unpack_from("<H", b, o)[0], struct.unpack_from("<i", b, o + 8)[0]
        if c in quer:
            struct.pack_into("<i", b, o + 4, quer[c])
    return bytes(b)


def conferir(jogo):
    j = Jogo(jogo, str(Path(__file__).resolve().parent))
    nomes, ruins = set(j.nomes(BAM)), []
    antes = {f.name.upper()[:-4]: f.read_bytes() for f in (jogo / "univo_eet/backup/1200").glob("*.[iI][tT][mM]")}
    for n in json.loads(DECISOES.read_text(encoding="utf-8"))["sim"]:
        if n not in antes:
            ruins.append(f"{n}: o 1200 nao mexeu nele (sem copia de antes)")
            continue
        a, d = antes[n], j.pega(n, ITM)
        velhas, novas = (x[0x22:0x24].decode("latin1") for x in (a, d))
        if velhas == novas:
            ruins.append(f"{n}: continua com o boneco comum ({velhas})")
        if sem_cor(decidido(n, a)) != sem_cor(d):
            ruins.append(f"{n}: mudou mais do que o boneco")
        falta = [x for x in nomes if x[3:5] == velhas and (x[:3] in alturas(j) or x.startswith("WP") and x.endswith("INV")) and x[5:] != "OIN" and x[:3] + novas + x[5:] not in nomes]
        ruins += [f"{n}: faltam {len(falta)} desenhos, ex. {falta[0]}"] if falta else []
    print(*ruins or ["itens gigantes: 0 problema"], sep="\n")
    return int(bool(ruins))


def folha(jogo, saida, letras, e, altura, movs):
    from PIL import Image
    j = Jogo(jogo, str(Path(__file__).resolve().parent))

    def le(n):
        try:
            return gc.le_quadros(j.pega(n, BAM))
        except KeyError:
            return None
    med = mao.Medidor(lambda n: (b := le(n)) and b[:2], {})
    linhas = []
    for mov in movs:
        corpo, arma = le(f"{mao.REFERENCIA[altura]}{mov}"), le(f"{altura}{letras}{mov}")
        if not corpo or not arma:
            print("sem", mov)
            continue
        ac = cabos_do_movimento(med, altura, letras, "", mov)
        onde, chutes = cabos_de(arma[0], arma[1], ac)
        print(mov, "quadros", len(arma[0]), "cabo medido", len(ac), "vizinho", chutes)
        for c in range(0, min(len(arma[1]), 9), 2):
            for grande in (False, True):
                tira = Image.new("RGB", (110 * 8, 110), (96, 110, 96))
                t = np.array(tira)
                n = min(len(corpo[1][c]), len(arma[1][c]))
                for s, k in enumerate(np.linspace(0, n - 1, 8).astype(int)):
                    qa = arma[1][c][k]
                    a = amplia(arma[0][qa], onde[qa], e, VAO if letras in RETAS else 0) if grande else arma[0][qa]
                    for (m, cx, cy), pal in ((corpo[0][corpo[1][c][k]], corpo[2]), (a, arma[2])):
                        p = np.frombuffer(pal, np.uint8).reshape(256, 4)[:, 2::-1]
                        ys, xs = np.nonzero(m > 1)
                        yy, xx = ys - cy + 82, xs - cx + 55 + 110 * s
                        ok = (yy >= 0) & (yy < 110) & (xx >= 110 * s) & (xx < 110 * (s + 1))
                        t[yy[ok], xx[ok]] = p[m[ys[ok], xs[ok]]]
                linhas.append(Image.fromarray(t))
    im = Image.new("RGB", (880 * 2, 110 * ((len(linhas) + 1) // 2)))
    for i, x in enumerate(linhas):
        im.paste(x, (880 * (i % 2), 110 * (i // 2)))
    im.save(saida)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=["folha", "montar", "conferir"])
    ap.add_argument("jogo", type=Path)
    ap.add_argument("saida", type=Path, nargs="?")
    ap.add_argument("--tph", type=Path)
    ap.add_argument("--letras", default="WH")
    ap.add_argument("--escala", type=float, default=1.4)
    ap.add_argument("--altura", default="WQL")
    ap.add_argument("--mov", type=lambda s: s.split(","), default=["A1", "G1"])
    ap.add_argument("--processos", type=int, default=4)
    o = ap.parse_args(argv)
    if o.acao == "montar":
        r = montar(o.jogo, o.saida, o.processos)
        if o.tph:
            o.tph.write_text(tph(json.loads(lista_de(o.saida).read_text(encoding="utf-8"))), encoding="utf-8")
        return r
    if o.acao == "conferir":
        return conferir(o.jogo)
    return folha(o.jogo, o.saida, o.letras, o.escala, o.altura, o.mov)


if __name__ == "__main__":
    sys.exit(main())
