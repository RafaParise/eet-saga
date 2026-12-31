#!/usr/bin/env python3
"""modelos_repetidos.py - P393: 100% das animacoes do animate.ids: quem usa, se o desenho esta inteiro e se repete outra pela IMAGEM. So le.

Cada numero cai em um estado de desenho:
  inteira    todo movimento que o tipo dela pede existe, com figura em toda direcao
  pela-metade  falta movimento, ou ha direcao sem figura
  quebrada   nenhum arquivo de desenho, arquivo que nao abre, ou ciclo que cita quadro que nao existe
  do-motor   numero sem ficha (.ini): o motor desenha sozinho, por codigo
E num grupo de repeticao, quando a FORMA dos quadros (sem cor e sem sombra, valendo o espelho) e a mesma:
  gemea        mesma forma, mesma cor e a mesma ficha em tudo o que se ve, ouve ou mede: um numero sobra
  mesmo-desenho  mesma forma e mesma cor; muda passo, circulo, som ou transparencia (a lista diz o que)
  recolor      mesma forma com outra cor: e outra criatura na tela
Quem usa: ficha, item, feitico, .eff, roteiro (Polymorph), tabela, tela. Tambem lista os desenhos orfaos: arquivos de criatura que nenhum numero chama.
Os golpes quadro a quadro dos corpos de gente sao do animacoes_originais.py (P351); aqui, neles, so existencia e repeticao.
Regra de cada tipo de animacao: decodificador do Near Infinity (Argent77), pacote resource/cre/decoder, lido em 31/12/2026.
Uso: python3 ferramentas/modelos_repetidos.py JOGO [--json ARQ] [--md ARQ] [--motivos docs/modelos-motivos.json] [--processos 3]      (1 min; repetida, poucos segundos)
Decisao: docs/modelos-motivos.json, por nome ou por familia: "fica: por que" encerra; "junta:", "termina:" e "descarta:" sao tarefa, e somem quando a versao final nao tiver mais o caso.
Saida 0 = nada quebrado, pela metade, gemeo ou orfao fora do "fica"; 1 = falta; 2 = nao deu para ler
"""
import argparse
import collections
import hashlib
import inspect
import json
import os
import pickle
import re
import struct
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import TIPOS, Leitor  # noqa: E402

TIPOS.setdefault("ini", 0x802)

MOTIVOS = Path(__file__).resolve().parents[1] / "docs/modelos-motivos.json"
MEMORIA = Path.home() / ".cache/eet-modelos-medidos.pickle"
GENTE = {"character", "character_old"}
# movimento: (arquivo, primeiro ciclo). O "_" do multi_new e o numero do pedaco
UNICO = {"andar": ("G1", 0), "guarda": ("G1", 9), "parado": ("G1", 18), "dano": ("G1", 27), "cair": ("G1", 36), "morto": ("G1", 45), "golpe": ("G2", 0), "golpe2": ("G2", 9), "golpe3": ("G2", 18), "conjurar": ("G2", 45), "lancar": ("G2", 54)}
PARTIDO = {"andar": ("G11", 0), "guarda": ("G1", 9), "parado": ("G12", 18), "dano": ("G13", 27), "cair": ("G14", 36), "morto": ("G15", 45), "golpe": ("G2", 0), "golpe2": ("G21", 9), "golpe3": ("G22", 18), "conjurar": ("G25", 45), "lancar": ("G26", 54)}
VELHO = {"andar": ("G1", 0), "guarda": ("G1", 8), "parado": ("G1", 16), "dano": ("G1", 24), "cair": ("G1", 32), "morto": ("G1", 40), "golpe": ("G2", 0), "golpe2": ("G2", 8), "golpe3": ("G2", 16)}
GRANDE = {"andar": ("G1", 0), "parado": ("G2", 0), "guarda": ("G2", 16), "dano": ("G2", 32), "cair": ("G2", 48), "morto": ("G2", 64), "golpe": ("G3", 0), "golpe2": ("G3", 16), "golpe3": ("G3", 32)}
IWD = {"golpe": "A1", "golpe2": "A2", "golpe3": "A3", "golpe4": "A4", "lancar": "CA", "cair": "DE", "dano": "GH", "levantar": "GU", "guarda": "SC", "parado": "SD", "deitado": "SL", "conjurar": "SP", "morto": "TW", "andar": "WK"}
BASICOS = ("andar", "guarda", "parado", "dano", "cair", "morto", "golpe")
DRAGAO = (("andar", 1, 0, 0), ("guarda", 2, 0, 0), ("golpe", 3, 0, 0), ("dano", 4, 0, 0), ("cair", 4, 1, 9), ("morto", 4, 2, 18), ("lancar", 5, 1, 9))
SOME = {"cair", "morto", "deitado", "levantar"}  # sem figura nenhuma e o corpo que some (fantasma, elemental), e nao defeito
SOM_E_NOME = {"resref", "new_palette", "palette1", "palette2", "resref_paperdoll"}


def ler_ini(t):
    """({chave: valor}, tipo, {sons citados}) de uma ficha de animacao"""
    t = re.sub(r"//[^\n]*", "", t)
    secoes = [x.lower() for x in re.findall(r"^\s*\[(\w+)\]", t, re.M)]
    kv = {a.lower(): b.strip().lower() for a, b in re.findall(r"^[ \t]*(\w+)[ \t]*=[ \t]*([^\r\n]*)", t, re.M)}
    sons = {s.strip().lower() for s in re.split(r"[,\s]+", " ".join(re.findall(r"=([^\r\n]*)", t.lower().split("[sounds]")[-1]))) if re.search("[a-z]", s)} if "sounds" in secoes else set()
    return kv, next((s for s in secoes if s not in ("general", "sounds")), "?"), sons - {"blank", "none"}


def movimentos(tipo, kv, tem):
    """{movimento: [pedacos]}; pedaco = lista de (arquivo, ciclo, direcoes) que juntas cobrem o circulo. tem(nome) diz se o arquivo existe"""
    r = kv.get("resref", "").upper()
    if not r:
        return {}
    partes = max(1, int(kv.get("quadrants") or 1))
    leste = lambda s, c, w, e: [[(r + s, c, w), (r + s + "E", c + w, e)]]  # noqa: E731  as direcoes do leste em arquivo proprio
    if tipo == "effect":
        return {"parado": [[(r, 0, 1)]]}
    if tipo == "town_static":
        return {m: [[(r, c, 16)]] for m, c in (("guarda", 0), ("parado", 16), ("dano", 32), ("cair", 48), ("morto", 64)) if m == "guarda" or int(kv.get("can_lie_down") or 0) or m in ("parado",)}
    if tipo == "flying":
        return {"parado": [[(r, 0, 9)]], "andar": [[(r, 9, 9)]]}
    if tipo == "monster":
        return {m: [[(r + s, c, 9)]] for m, (s, c) in (PARTIDO if int(kv.get("split_bams") or 0) else UNICO).items()}
    if tipo == "multi_new" and tem(r + "1100"):  # os dragoes do BG2: grupo, pedaco, parte e direcao no nome, um arquivo por direcao
        return {m: [[(f"{r}{g}{i + 1}{s}{d}", c + d, 1) for d in range(9)] for i in range(partes)] for m, g, s, c in DRAGAO}
    if tipo == "multi_new":
        return {m: [[(r + s[:2] + str(i + 1) + s[2:], c, 9)] for i in range(partes)] for m, (s, c) in (PARTIDO if int(kv.get("split_bams") or 0) else UNICO).items()}
    if tipo == "monster_quadrant":
        est = tem(r + "G11E")
        return {m: [[(r + s + str(i + 1), c, 9), *([(r + s + str(i + 1) + "E", c + 9, 7)] if est else [])] for i in range(partes)] for m, (s, c) in GRANDE.items()}
    if tipo == "monster_large16":
        return {m: leste(s, c, 10, 6) for m, (s, c) in GRANDE.items()}
    if tipo in ("monster_old", "monster_layered", "monster_layered_spell"):
        return {m: leste(s, c, 5, 3) for m, (s, c) in VELHO.items()}
    if tipo == "ambient":
        return {m: leste(s, c, 5, 3) for m, (s, c) in VELHO.items() if s == "G1"}
    if tipo == "ambient_static":
        return {m: leste("G1", c, 4, 4) for m, c in (("guarda", 0), ("parado", 8), ("dano", 16), ("cair", 24), ("morto", 32))}
    if tipo == "monster_large":
        return {m: leste(s, c, 5, 3) for m, s, c in (("parado", "G1", 0), ("guarda", "G1", 8), ("andar", "G1", 16), ("golpe", "G2", 0), ("golpe2", "G2", 8), ("golpe3", "G3", 0), ("dano", "G3", 8), ("cair", "G3", 16), ("morto", "G3", 24))}
    if tipo == "monster_ankheg":
        w, e = (9, 7) if int(kv.get("extend_direction") or 0) else (5, 3)
        esp = int(kv.get("mirror") or 0)
        t = w if esp else w + e
        return {m: [[(r + s, k * t, w), *([] if esp else [(r + s + "E", k * t + w, e)])]] for m, s, k in (("cair", "G1", 1), ("morto", "G1", 2), ("parado", "G1", 3), ("guarda", "G2", 0), ("surgir", "G2", 1), ("sumir", "G2", 2), ("golpe", "G3", 0), ("conjurar", "G3", 1))}
    if tipo == "monster_icewind":
        return {m: [[(r + s, 0, 5), *([(r + s + "E", 5, 3)] if tem(r + s + "E") else [])]] for m, s in IWD.items()}
    return {}


def gente(tipo, kv):
    """os arquivos que um corpo de personagem tem de ter: {movimento: [arquivos, um serve]} por nivel de armadura"""
    niveis = range(1, int(kv.get("armor_max_code") or 1) + 1)
    if tipo == "character_old":
        r = kv.get("resref", "").upper()
        return {f"{m} {i}": [f"{r}{i}{s}"] for i in niveis for m, s in (("andar", "G1"), ("golpe", "A1"), ("conjurar", "CA"), ("arco", "SA"))}
    raiz, base, esp = (kv.get(c, "").upper() for c in ("resref", "resref_armor_base", "resref_armor_specific"))
    dono = lambda i, s: list(dict.fromkeys(f"{raiz[:-1]}{x}{i}{s}" for x in (esp, base) if x))  # noqa: E731  CHMB, B e C: niveis 1 a 3 no CHMB, o 4 no CHMC
    pe = "G11" if int(kv.get("split_bams") or 0) else "G1"
    return {f"{m} {i}": dono(i, s) for i in niveis for m, s in (("andar", pe), ("golpe", "A1"), ("conjurar", "CA"), ("arco", "SA"))}


def abrir(b):
    """(quadros, ciclos, tabela, paleta, cor que repete, bytes) ou None"""
    try:
        b = zlib.decompress(b[12:]) if b[:4] == b"BAMC" else b
        if b[:8] != b"BAM V1  ":
            return None
        nf, nc, rle, of, op, ol = struct.unpack_from("<HBBIII", b, 8)
        qs = [struct.unpack_from("<HHhhI", b, of + 12 * i) for i in range(nf)]
        cs = []
        for i in range(nc):
            n, p = struct.unpack_from("<HH", b, of + 12 * nf + 4 * i)
            cs.append(struct.unpack_from(f"<{n}H", b, ol + 2 * p) if n else ())  # ciclo vazio aponta para fora do arquivo, e esta certo
        return qs, cs, np.frombuffer(b, "u1", 1024, op).reshape(256, 4)[:, :3], rle, b
    except (struct.error, zlib.error, ValueError):
        return None


def soltar(x, rle, n):
    """desfaz a compressao de um quadro: a cor `rle` vem seguida de quantas vezes MAIS ela repete"""
    x = np.frombuffer(x, "u1")
    z = np.concatenate(([False], x == rle, [False]))
    liga = np.flatnonzero(z[1:] != z[:-1])
    comeco, fim = liga[::2], liga[1::2]  # sequencias da cor rle: nelas, uma sim, uma nao, e marca; a que vem depois da marca e a conta
    onde = np.repeat(comeco, fim - comeco)
    i = np.flatnonzero(z[1:-1])
    m = i[(i - onde) % 2 == 0]
    m = m[m + 1 < len(x)]
    vezes = np.ones(len(x), "i4")
    vezes[m] = x[m + 1].astype("i4") + 1
    vezes[m + 1] = 0
    return np.repeat(x, vezes)[:n]


def pontos(a, i):
    """a matriz de cores do quadro i, cortada na figura (sem fundo e sem sombra), ou None se nao ha figura"""
    w, h, _, _, d = a[0][i]
    p, n, b, rle = d & 0x7FFFFFFF, w * h, a[4], a[3]
    if not n:
        return None
    x = np.frombuffer(b, "u1", min(n, len(b) - p), p) if d >> 31 else soltar(b[p:p + 2 * n + 2], rle, n)
    if len(x) < n:
        return None
    m = x.reshape(h, w)
    f = m > 1
    ys, xs = np.flatnonzero(f.any(1)), np.flatnonzero(f.any(0))
    return m[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1] if len(ys) and f.sum() > 3 else None


def marca(m, pals):
    """(marca da forma, [marca da forma com cada paleta]), a mesma para a figura e para o espelho dela"""
    md = lambda x: hashlib.md5(repr(x.shape).encode() + x.tobytes()).digest()[:8]  # noqa: E731
    f = m > 1
    forma = min(md(np.packbits(x, 1)) + bytes([x.shape[1] % 251]) for x in (f, f[:, ::-1]))
    return forma, [min(md(c), md(c[:, ::-1])) for c in (np.where(f, p[m], 0) for p in pals)]


_l = None


def _abre(jogo):
    global _l
    _l = Leitor(jogo)


def medir(pedido):
    """um desenho em todas as cores dele: ({movimento: defeito}, quebras, formas, [cores com cada paleta], {movimentos em que o corpo some})"""
    movs, bmps = pedido
    lidas = {}

    def paleta(nome, arq):
        """a cor trocada; nome com * no fim: uma por grupo de movimento (dragoes: MDR1_GR1 a MDR1_GR5)"""
        nome = nome.replace("*", arq[4:5])
        if nome not in lidas:
            lidas[nome] = paleta_bmp(_l.ler(nome, "bmp")) if nome else None
        return lidas[nome]

    abertos, quebra, falta, some = {}, [], {}, set()
    formas, cores = set(), [set() for _ in bmps]
    for m, pedacos in movs.items():
        vazias = total = 0
        for ped in pedacos:
            for arq, c0, n in ped:
                if arq not in abertos:
                    cru = _l.ler(arq, "bam")
                    a = abertos[arq] = abrir(cru) if cru else None
                    if cru and a is None:
                        quebra.append(f"{arq} nao abre")
                    if a:
                        cor = a[2].astype("u4") @ np.array([1, 256, 65536], "u4")
                        abertos[arq, "cor"] = [cor if (p := paleta(x, arq)) is None else p for x in bmps]
                a = abertos[arq]
                if a is None or not a[1] or 1 < len(a[1]) < c0 + n:
                    falta[m] = f"falta {arq}" if a is None else f"{arq} so tem {len(a[1])} ciclos"
                    continue
                for ciclo in a[1] if len(a[1]) == 1 else a[1][c0:c0 + n]:  # um ciclo so: o motor usa o mesmo em toda direcao (nuvem, gelatina)
                    tem = False
                    for q in set(ciclo) - {0xFFFF}:
                        if q >= len(a[0]):
                            quebra.append(f"{arq} cita o quadro {q} de {len(a[0])}")
                            continue
                        if (arq, q) not in abertos:
                            p = pontos(a, q)
                            abertos[arq, q] = marca(p, abertos[arq, "cor"]) if p is not None else None
                        if x := abertos[arq, q]:
                            tem = True
                            formas.add(x[0])
                            for conj, c in zip(cores, x[1]):
                                conj.add(c)
                    total += 1
                    vazias += not tem
        if m not in falta and vazias == total and m in SOME:
            some.add(m)
        elif m not in falta and vazias and (len(pedacos) == 1 or vazias == total):  # bicho em pedacos: um pedaco vazio e so o canto sem corpo
            falta[m] = f"{vazias} de {total} direcoes sem figura"
    for m, troca in (("cair", "deitado"), ("deitado", "cair")):  # o motor usa um pelo outro
        if m in falta and troca in movs and troca not in falta:
            del falta[m]
            break
    return falta, sorted(set(quebra)), frozenset(formas), [frozenset(c) for c in cores], some


def paleta_bmp(b):
    """a paleta de um BMP de 256 cores, na ordem dos numeros"""
    if b[:2] != b"BM" or len(b) < 54 + 1024:
        return None
    return np.frombuffer(b, "u1", 1024, 14 + struct.unpack_from("<I", b, 14)[0]).reshape(256, 4)[:, :3].astype("u4") @ np.array([1, 256, 65536], "u4")


def quem_usa(l, por_nome):
    """{numero: {(tipo, dono)}}"""
    usa = collections.defaultdict(set)
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if len(d) < 0x2D4:
            continue
        usa[struct.unpack_from("<I", d, 0x28)[0]].add(("ficha", n))
        o, q = struct.unpack_from("<II", d, 0x2C4)
        passo, op, par = (264, 8, 0x14) if d[0x33] else (48, 0, 4)
        for p in range(o, min(o + passo * q, len(d) - passo + 1), passo):
            if struct.unpack_from("<H", d, p + op)[0] == 53:
                usa[struct.unpack_from("<I", d, p + par)[0]].add(("ficha", n))
    for ext, tipo in (("itm", "item"), ("spl", "feitico")):
        for n in l.nomes(ext):
            d = l.ler(n, ext)
            if len(d) >= 0x72:
                for p in range(struct.unpack_from("<I", d, 0x6A)[0], len(d) - 47, 48):
                    if struct.unpack_from("<H", d, p)[0] == 53:
                        usa[struct.unpack_from("<I", d, p + 4)[0]].add((tipo, n))
    for n in l.nomes("eff"):
        d = l.ler(n, "eff")
        if len(d) >= 0x110 and struct.unpack_from("<I", d, 0x10)[0] == 53:
            usa[struct.unpack_from("<I", d, 0x1C)[0]].add(("eff", n))
    for n in l.nomes("bcs"):
        for x in re.findall(rb"\n146OB\n.*?OB\n.*?OB\n.*?OB\n(-?\d+) ", l.ler(n, "bcs"), re.S):
            usa[int(x) & 0xFFFFFFFF].add(("roteiro", n))
    for n in l.nomes("dlg"):
        for x in re.findall(rb"(?i)polymorph\(\s*(\w+)", l.ler(n, "dlg")):
            x = x.decode()
            if (k := por_nome.get(x.upper(), int(x) if x.isdigit() else None)) is not None:
                usa[k].add(("conversa", n))
    textos = [(n, "tabela", l.ler(n, "2da").decode("latin1")) for n in l.nomes("2da")]
    textos += [(n, "tela", p.read_text(encoding="latin1")) for n, p in l.over.items() if n.endswith((".lua", ".menu"))]
    for n, tipo, t in textos:
        for x in set(re.findall(r"\b0[xX][0-9a-fA-F]{4}\b", t)):
            usa[int(x, 16)].add((tipo, n))
        for x in set(re.findall(r"[A-Z][A-Z0-9_#-]{3,}", t.upper())):
            if x in por_nome and "_" in x:
                usa[por_nome[x]].add((tipo, n))
    return usa


def sobreposicao(a, b):
    """quanto da menor esta na maior, por quadros"""
    return len(a & b) / min(len(a), len(b)) if a and b else 0.0


def ids(l):
    out = {}
    for x in l.ler("animate", "ids").decode("latin1").splitlines()[1:]:
        w = x.split()
        if len(w) > 1:
            out.setdefault(int(w[0], 0), w[1].upper())
    return out


def visivel(kv, tipo):
    """o que da ficha muda a tela, o som ou o jogo, sem o nome do desenho (ja comparado pela imagem)"""
    out = {k: v for k, v in kv.items() if k not in SOM_E_NOME and v not in ("", "0")} | {"tipo": tipo}
    return out | {"animation_type": "gente"} if tipo in GENTE and out.get("animation_type") in ("5000", "6000") else out  # os _LOW: a ficha e a mesma, so muda este numero


def assinatura(l, jogo, movs, cores):
    """o que identifica uma medida: a regra deste arquivo, os movimentos e cada desenho e cor (tamanho e hora na override; senao, o .bif do jogo)"""
    global _regra
    _regra = _regra or hashlib.md5("".join(map(inspect.getsource, (abrir, soltar, pontos, marca, medir, paleta_bmp))).encode() + (Path(jogo) / "chitin.key").read_bytes()).hexdigest()
    arqs = sorted({x[0].lower() + ".bam" for ped in movs.values() for y in ped for x in y}) + [c.replace("*", x) + ".bmp" for c in cores for x in ("12345" if "*" in c else " ")]
    st = [(a, l.over[a].stat().st_size, l.over[a].stat().st_mtime_ns) if a in l.over else a for a in arqs]
    return hashlib.md5(repr((_regra, sorted(movs.items()), cores, st)).encode()).hexdigest()


_regra = None


def levantar(jogo, processos=3, memoria=None):
    l = Leitor(jogo)
    nomes = ids(l)
    existe = set(l.nomes("bam"))
    maiusculas = {n.upper() for n in existe}
    tem = lambda n: n.lower() in existe  # noqa: E731
    fichas = {int(n, 16): ler_ini(l.ler(n, "ini").decode("latin1")) for n in l.nomes("ini") if re.fullmatch(r"[0-9a-f]{4}", n)}
    usa = quem_usa(l, {v: k for k, v in nomes.items()})
    wav, bmps = set(l.nomes("wav")), set(l.nomes("bmp"))
    pedidos = {}
    for n, (kv, tipo, _) in fichas.items():
        if tipo not in GENTE:
            bmp = kv.get("new_palette") or kv.get("palette1") or ""
            movs = movimentos(tipo, kv, tem)
            pedidos.setdefault(json.dumps(movs, sort_keys=True), (movs, {}))[1].setdefault(bmp if bmp in bmps else bmp + "*" if bmp and bmp + "1" in bmps else "", []).append(n)
    # os maiores primeiro, um a um: nenhum processo fica com todos os dragoes
    fila = sorted(pedidos.values(), key=lambda p: -len({x[0] for ped in p[0].values() for y in ped for x in y} & maiusculas))
    bichos = {}
    guardado = pickle.loads(memoria.read_bytes()) if memoria and memoria.exists() else {}
    marcas = [assinatura(l, jogo, m, list(c)) for m, c in fila]
    falta_medir = [i for i, x in enumerate(marcas) if x not in guardado]
    if falta_medir:
        with ProcessPoolExecutor(processos, initializer=_abre, initargs=(jogo,)) as e:
            guardado.update(zip([marcas[i] for i in falta_medir], e.map(medir, [(fila[i][0], list(fila[i][1])) for i in falta_medir])))
        if memoria:
            memoria.parent.mkdir(parents=True, exist_ok=True)
            novo = memoria.with_suffix(f".{os.getpid()}")
            novo.write_bytes(pickle.dumps(guardado))
            novo.replace(memoria)
    for (_, por_cor), x in zip(fila, marcas):
        falta, quebra, formas, cores, some = guardado[x]
        for cor, quem in zip(cores, por_cor.values()):
            bichos.update(dict.fromkeys(quem, (falta, quebra, formas, cor, some)))
    out = {}
    for n in sorted(set(nomes) | set(fichas) | set(usa)):
        kv, tipo, sons = fichas.get(n, ({}, "do-motor", set()))
        r = {"nome": nomes.get(n, "SEM NOME"), "tipo": tipo, "resref": (kv.get("resref") or kv.get("resref_armor_base") or "").upper(), "usa": usa.get(n, set()), "falta": {}, "quebra": [], "formas": frozenset(), "cores": frozenset(), "ver": visivel(kv, tipo)}
        r["sons_sem_arquivo"] = sorted(sons - wav)
        r["paleta_sem_arquivo"] = [kv[c] for c in ("new_palette", "palette1", "palette2") if kv.get(c) and not {kv[c], kv[c] + "1"} & bmps]
        if n in bichos:
            r["falta"], r["quebra"], r["formas"], r["cores"], some = bichos[n]
            r["some"] = sorted(some)
        elif tipo in GENTE:
            arqs = gente(tipo, kv)
            r["falta"] = {m: "falta " + xs[0] for m, xs in arqs.items() if not any(map(tem, xs))}
            achados = [next((x for x in xs if tem(x)), "") for xs in arqs.values()]
            r["formas"] = r["cores"] = frozenset(zlib.crc32(l.ler(x, "bam")).to_bytes(4, "big") for x in achados if x)
        r["estado"] = estado(r)
        out[n] = r
    return l, out, fichas, existe


def estado(r):
    if r["tipo"] == "do-motor":
        return "do-motor"
    if r["quebra"] or not r["formas"] or r["paleta_sem_arquivo"]:
        return "quebrada"
    return "pela-metade" if any(m.split()[0] in BASICOS for m in r["falta"]) else "inteira"


def repetidas(a):
    """[(tipo, [numeros], o que muda)]: junta por forma igual; dentro, separa a gemea, o mesmo desenho e a de outra cor"""
    por = collections.defaultdict(list)
    for n, r in a.items():
        if r["formas"]:
            por[r["formas"]].append(n)
    out = []
    for ns in por.values():
        if len(ns) < 2:
            continue
        por_cor = collections.defaultdict(list)
        for n in ns:
            por_cor[a[n]["cores"]].append(n)
        for g in por_cor.values():
            if len(g) > 1:
                por_ficha = collections.defaultdict(list)
                for n in g:
                    por_ficha[json.dumps(a[n]["ver"], sort_keys=True)].append(n)
                out += [("gemea", v, []) for v in por_ficha.values() if len(v) > 1]
                if len(por_ficha) > 1:
                    chaves = set().union(*(a[n]["ver"] for n in g))
                    out.append(("mesmo-desenho", [v[0] for v in por_ficha.values()], sorted(k for k in chaves if len({a[n]["ver"].get(k) for n in g}) > 1)))
        if len(por_cor) > 1:
            out.append(("recolor", [v[0] for v in por_cor.values()], []))
    return sorted(out, key=lambda x: (x[0], x[1]))


def parecidas(a, corte=0.5):
    """pares de criaturas de desenho diferente que dividem boa parte dos quadros (o mesmo bicho trazido de outro jogo em outro formato)"""
    dono = collections.defaultdict(set)
    vistos = {}
    for n, r in a.items():
        if r["tipo"] not in GENTE and len(r["formas"]) >= 8 and r["formas"] not in vistos:
            vistos[r["formas"]] = n
            for f in r["formas"]:
                dono[f].add(n)
    juntos = collections.Counter()
    for ns in dono.values():
        if 1 < len(ns) < 40:
            ns = sorted(ns)
            juntos.update((x, y) for i, x in enumerate(ns) for y in ns[i + 1:])
    return sorted(((x, y, round(s, 2)) for (x, y) in juntos if (s := sobreposicao(a[x]["formas"], a[y]["formas"])) >= corte), key=lambda t: -t[2])


def orfaos(existe, fichas):
    """corpos de criatura (arquivo que comeca por M ou N com o movimento de andar) que nenhuma ficha chama"""
    citados = {kv.get(c, "") for kv, _, _ in fichas.values() for c in ("resref", "resref_armor_base", "resref_armor_specific", "glow_layer", "shadow")} - {""}
    achados = {re.sub(r"(g11?|wk)$", "", n) for n in existe if re.fullmatch(r"[mn]\w{2,5}(g1|g11|wk)", n)}
    return sorted(x for x in achados if x not in citados and not any(x.startswith(c) and len(x) - len(c) <= 2 for c in citados if len(c) >= 3))


def donos(r):
    return ", ".join(f"{t} {k}" for t, k in sorted(collections.Counter(t for t, _ in r["usa"]).items())) or "ninguem"


def decisao(n, a, m):
    """'fica: por que' encerra; 'junta:', 'termina:' e 'descarta:' dizem o que fazer e continuam pendentes ate a versao final nao ter mais o caso"""
    nome = a[n]["nome"]
    if nome == "SEM NOME":  # sem nome se decide pelo numero; com alguem usando fica pendente: o 2760 tirou o nome e a pessoa ficou para tras
        return m.get(f"{n:04X}") or (None if a[n]["usa"] else "fica: saiu da lista de nomes e ninguém usa; a ficha continua só para gravação antiga abrir")
    return m.get(nome) or next((x["decisao"] for x in m.get("familias", []) if re.search(x["padrao"], nome)), None)


def encerrada(d):
    return bool(d) and d.startswith("fica:")


def pendencias(a, rep, orf, m):
    """[(caso, nome, decisao ja escrita ou None)] do que ainda nao se encerrou"""
    p = [(a[n]["estado"], a[n]["nome"], decisao(n, a, m)) for n in a if a[n]["estado"] in ("quebrada", "pela-metade") or n and a[n]["tipo"] == "do-motor"]
    for t, ns, _ in rep:
        if t == "gemea":  # uma do grupo, a que fica, nao precisa de explicacao
            ds = [(a[n]["nome"], decisao(n, a, m)) for n in ns]
            p += [("gemea", *x) for x in [x for x in ds if not x[1]][1:] + [x for x in ds if x[1]]]
    p += [("orfao", x.upper(), m.get(x.upper())) for x in orf]
    return [x for x in p if not encerrada(x[2])]


def relatorio(jogo, a, rep, par, orf, m):
    out = ["# Modelos de bonecos (P393)", "", f"Gerado por `modelos_repetidos.py` sobre `{Path(jogo).name}`; não editar à mão. {len(a)} números de animação.", "", "## Estado de cada uma", "",
           "| Número | Nome | Tipo | Desenho | Quem usa | Estado | O que falta | Decisão |", "|---|---|---|---|---|---|---|---|"]
    for n, r in a.items():
        defeito = "; ".join([*r["quebra"][:2], *(f"{k}: {v}" for k, v in r["falta"].items()), *(f"cor {x} não existe" for x in r["paleta_sem_arquivo"])])
        out.append(f"| {n:04X} | {r['nome']} | {r['tipo']} | {r['resref']} | {donos(r)} | {r['estado']} | {defeito[:200]} | {decisao(n, a, m) or ''} |")
    for t, titulo in (("gemea", "Gêmeas: um número sobra"), ("mesmo-desenho", "Mesmo desenho, muda passo, porte ou som"), ("recolor", "Mesma forma, outra cor")):
        out += ["", f"## {titulo}", "", "| Nomes | O que muda |", "|---|---|"] + [f"| {', '.join(a[n]['nome'] for n in ns)} | {', '.join(c)} |" for x, ns, c in rep if x == t]
    out += ["", "## Desenhos diferentes que dividem metade dos quadros ou mais", "", "| Uma | Outra | Parte igual |", "|---|---|---|"] + [f"| {a[x]['nome']} | {a[y]['nome']} | {s:.0%} |" for x, y, s in par]
    out += ["", "## Desenhos que nenhum número chama", "", "| Arquivo | Decisão |", "|---|---|"] + [f"| {x.upper()} | {m.get(x.upper(), '')} |" for x in orf]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--motivos", type=Path, default=MOTIVOS)
    ap.add_argument("--processos", type=int, default=3)
    ap.add_argument("--do-zero", action="store_true", help="ignora o que ja foi medido (a prova da versao final roda assim)")
    o = ap.parse_args(argv)
    if not (o.jogo / "chitin.key").exists():
        print(f"nao e pasta de jogo: {o.jogo}", file=sys.stderr)
        return 2
    _, a, fichas, existe = levantar(o.jogo, o.processos, None if o.do_zero else MEMORIA)
    rep, par, orf = repetidas(a), parecidas(a), orfaos(existe, fichas)
    m = json.loads(o.motivos.read_text()) if o.motivos.exists() else {}
    print(f"{len(a)} animacoes: {dict(collections.Counter(r['estado'] for r in a.values()))}; sem ninguem que use: {sum(not r['usa'] for r in a.values())}")
    print("repeticao:", {t: (sum(x[0] == t for x in rep), sum(len(x[1]) for x in rep if x[0] == t)) for t in ("gemea", "mesmo-desenho", "recolor")}, f"(grupos, numeros); parecidas {len(par)}; orfaos {len(orf)}")
    print(f"som citado que nao existe: {sum(bool(r['sons_sem_arquivo']) for r in a.values())} animacoes")
    if o.json:
        o.json.write_text(json.dumps({"animacoes": {f"{n:04X}": {k: sorted(map(list, v)) if k == "usa" else len(v) if k in ("formas", "cores") else v for k, v in r.items()} for n, r in a.items()}, "repetidas": [[t, [a[n]["nome"] for n in ns], c] for t, ns, c in rep],
                                      "parecidas": [[a[x]["nome"], a[y]["nome"], s] for x, y, s in par], "orfaos": orf}, ensure_ascii=False, indent=0))
    if o.md:
        o.md.write_text(relatorio(o.jogo, a, rep, par, orf, m))
    p = pendencias(a, rep, orf, m)
    sem = [x for x in p if not x[2]]
    print(f"decididas e por fazer: {len(p) - len(sem)} {dict(collections.Counter(x[2].split(':')[0] for x in p if x[2]))}")
    print(f"sem decisao: {len(sem)} {dict(collections.Counter(x[0] for x in sem))} {[x[1] for x in sem[:12]]}")
    return int(bool(p))


if __name__ == "__main__":
    sys.exit(main())
