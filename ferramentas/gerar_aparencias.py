#!/usr/bin/env python3
"""gerar_aparencias.py - monta e instala o mod univo_aparencia: modelos e as sete cores a escolha na criacao (P98, P101, P102, P103).

gerar_aparencias.py montar JOGO                gera ~/Jogos/_mod-univo_aparencia (ou EET_GERADOS) dos arquivos do proprio jogo (e do NostalgiaPack que ja mora nele)
gerar_aparencias.py instalar JOGO [--aplicar]  monta e instala; reinstala se ja houver. Sem --aplicar so diz o que faria
gerar_aparencias.py tirar JOGO [--aplicar]
gerar_aparencias.py conferir JOGO              0 = instalado e todo modelo e cor da lista existe no jogo

Modelos: os novos (com o que o motor ja tem), os do BG1 (numeros 0x56xx do NostalgiaPack, com nome de arquivo proprio Q* para nao trocar os novos)
e, para magos, a forma do manto a escolha (V* e W*): nivel 1 = roupa comum, niveis 2 a 4 = todo manto vestido (acima do armor_max_code o motor volta ao 1, entao os tres niveis existem). A versao final e recusada sem --final.
"""
import argparse
import colorsys
import io
import os
import re
import shutil
import struct
import subprocess
import sys
import unicodedata
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bam_foto  # noqa: E402
import iwd2_ui  # noqa: E402
from chave_jogo import K  # noqa: E402

FONTE = Path(__file__).resolve().parent.parent / "mods" / "univo_aparencia"
# o montar APAGA e refaz _corpos e _mod-univo_aparencia: com duas sessoes ao mesmo tempo, cada uma roda com EET_GERADOS=OUTRA_PASTA
GERADOS = Path(os.environ.get("EET_GERADOS") or Path.home() / "Jogos")
MOD = GERADOS / "_mod-univo_aparencia" / "univo_aparencia"
TP2 = "univo_aparencia/univo_aparencia.tp2"
CORPOS = GERADOS / "_corpos"
GUARDA_INTEIROS = Path.home() / "Jogos" / "_bam-inteiros"  # escrita uma vez, serve a todas as sessoes
BAM, INI, SPL = 1000, 0x802, 0x3EE
RACAS = (("humano", "humana"), ("elfo", "elfa"), ("anão", "anã"), ("halfling", "halfling"), ("gnomo", "gnoma"), ("meio-orc", "meia-orc"),
         ("orc", "orquisa"), ("goblin", "goblina"), ("ogro", "ogra"), ("hobgoblin", "hobgoblina"), ("kobold", "kobolda"), ("gnoll", "gnolla"),
         ("bugbear", "bugbeara"), ("meio-ogro", "meia-ogra"), ("ogro mago", "ogra maga"),
         ("pixie", "pixie fêmea"), ("homem-lagarto", "mulher-lagarto"), ("minotauro", "minotaura"))  # da setima em diante so com os corpos de gerar_corpos.py
CLASSES = (("Clérigo", "Clériga"), ("Guerreiro", "Guerreira"), ("Mago", "Maga"), ("Ladrão", "Ladra"), ("Monge", "Monja"))
MANTOS = {2: "manto simples", 3: "manto com capa", 4: "manto com touca"}
ESPECIAIS = {0x6400: "Drizzt", 0x6401: "Elminster", 0x6404: "Sarevok"}  # corpo unico: a armadura vestida nao aparece
MONGE_BG1 = 0x6402
DONOS = dict(zip("CHM CHF CEM CEF CDM CDF ZGM ZGF ZHM ZHF ZMM ZMF ZTM ZTF".split(), "ABCDEFIJKLSTUX"))  # letra do manto fixo de cada corpo
# do np_spritess.tph do NostalgiaPack: numero novo -> numero do BG1
BG1 = {0x6000: 0x5622, 0x6010: 0x5626, 0x6100: 0x5600, 0x6110: 0x5604, 0x6200: 0x5608, 0x6210: 0x5611, 0x6300: 0x5614, 0x6310: 0x5618,
       0x6001: 0x5623, 0x6011: 0x5627, 0x6101: 0x5601, 0x6111: 0x5605, 0x6201: 0x5609, 0x6211: 0x5612, 0x6301: 0x5615, 0x6311: 0x5619,
       0x6002: 0x5624, 0x6012: 0x5628, 0x6102: 0x5602, 0x6112: 0x5606, 0x6202: 0x5610, 0x6212: 0x5613, 0x6302: 0x5616, 0x6312: 0x5620,
       0x6003: 0x5625, 0x6013: 0x5629, 0x6103: 0x5603, 0x6113: 0x5607, 0x6303: 0x5617, 0x6313: 0x5621,
       0x6004: 0x5642, 0x6014: 0x5644, 0x6104: 0x5630, 0x6114: 0x5632, 0x6204: 0x5634, 0x6214: 0x5636, 0x6304: 0x5638, 0x6314: 0x5640,
       0x6005: 0x5643, 0x6015: 0x5645, 0x6105: 0x5631, 0x6115: 0x5633, 0x6205: 0x5635, 0x6215: 0x5637, 0x6305: 0x5639, 0x6315: 0x5641}
MANTO_NOVO = {14: ("ST", 0x62E0), 17: ("UX", 0x62E8)}  # das racas novas so o ogro mago e o minotauro tem mago: letras e primeiro numero dos mantos
CORES = (30, 47, 57, 12, 23, 28, 2)  # metal, menor, maior, pele, couro, armadura, cabelo da amostra
OITO = (1, 2, 1, 0, 4, 4, 1)  # as faixas misturadas de 8 tons, de 0x58 a 0x8F


PARTES = (("M", 0), ("N", 1), ("P", 2), ("S", 3), ("L", 4), ("A", 5), ("H", 6))  # letra da magia e lugar da cor no motor
TELA = (128, 160)     # o boneco da janela
COLUNAS, LADO, ALTO = 25, 26, 23  # a grade de cores


def valor(ini, chave):
    m = re.search(rf"^{chave}=(\S*)", ini, re.M)
    return m[1].upper() if m else ""


def troca(ini, **k):
    for c, v in k.items():
        ini, n = re.subn(rf"^{c}=\S*", f"{c}={v}", ini, flags=re.M)
        assert n == 1, c
    return ini


def aperta(b):
    return b if b[:4] == b"BAMC" else b"BAMCV1  " + struct.pack("<I", len(b)) + zlib.compress(b, 9)


def magia(local, cor):
    """tira a tinta anterior da mesma parte (efeito 337) e poe a nova (efeito 7), para sempre: modo 9, porque o 1 acaba na morte e a cor sumia ao ressuscitar (visto em jogo, 25/12)"""
    def ef(op, p1, p2):
        return struct.pack("<HBBIIBBIBB8sIIiII", op, 1, 0, p1, p2, 9, 0, 0, 100, 0, b"", 0, 0, 0, 0, 0)
    efeitos = [ef(337, local, 7), ef(7, cor, local)]
    cab = bytearray(0x72)
    cab[:8] = b"SPL V1  "
    struct.pack_into("<II", cab, 8, 0xFFFFFFFF, 0xFFFFFFFF)
    cab[0x1C] = 4
    struct.pack_into("<I", cab, 0x34, 1)
    struct.pack_into("<II", cab, 0x50, 0xFFFFFFFF, 0xFFFFFFFF)
    struct.pack_into("<IHI", cab, 0x64, 0x72, 1, 0x9A)
    hab = bytearray(0x28)
    hab[0], hab[2], hab[0xC] = 1, 4, 5
    struct.pack_into("<HHHHHHHHHHHH", hab, 0xE, 0, 1, 1, 0, 0, 0, 0, 0, len(efeitos), 0, 1, 0)
    return bytes(cab + hab + b"".join(efeitos))


# o mago humano de nivel 4 sumia no meio do reves de duas maos: 3 das 9 direcoes vazias no BG2:EE. O BG1:EE comprado tem o arquivo inteiro, com as mesmas cores.
# Tem de valer ANTES dos corpos das racas e dos mantos, que copiam dele
INTEIROS, BG1_COMPRADO = ("CHMW4A6",), Path(__file__).resolve().parent.parent / "Baldur's Gate Enhanced Edition"


def inteiro(n):
    """o arquivo do BG1:EE, fora do jogo"""
    p = GUARDA_INTEIROS / f"{n}.BAM"
    if not p.is_file():
        p.parent.mkdir(exist_ok=True)
        novo = p.with_suffix(f".{os.getpid()}")
        novo.write_bytes(K(BG1_COMPRADO).ler(n, BAM))
        novo.replace(p)  # os processos de gerar_corpos.py chegam aqui juntos
    return p


def flechas(f, bams={}):  # noqa: B006
    """{arquivo: bytes}: os arcos com a flecha na corda ao mirar (P105, P117), dos quatro conjuntos do jogo e dos das racas. bams: o que esta montagem ainda vai por no jogo (WHM24, WEM24, WDM24 so existem depois dela)"""
    import flecha_na_corda as fl
    import gerar_corpos as gc
    fl.elmos_de_fabrica(f.k, f.jogo)
    alvos = {**{c: (c, 1.0, 1.0) for c in fl.CORPO}, **{r[4]: (r[3], r[5], r[6]) for r in gc.RACAS.values() if f.tem(r[4] + "BWSA", BAM)}}
    base = {de: [gc.le_quadros(f.pega(n)) for n in (de + "BWSA", de + "H0SA", fl.CORPO[de] + "SA")] for de in fl.CORPO}
    out = {}
    for alt, (de, sx, sy) in alvos.items():
        for arma in ("BW", "BS"):
            a = gc.le_quadros(f.pega(f"{alt}{arma}SA"))
            novos, conta = fl.conjunto(a, *base[de], sx, sy)
            assert not conta["perdido"], f"{alt}{arma}SA: mao nao achada"
            out[f"{alt}{arma}SA.BAM"] = gc.grava_bam(novos, a[1], a[2])
    for nome, novos, a, conta in fl.antigos(lambda n: gc.le_quadros(le(f, bams[n]) if n in bams else f.pega(n)), lambda n: f.tem(n, BAM)):  # corpos antigos do BG1
        assert not conta["perdido"], f"{nome}: mao nao achada"
        out[f"{nome}.BAM"] = gc.grava_bam(novos, a[1], a[2])
    return out


class Fonte:
    def __init__(self, jogo, corpos=True):
        self.k, self.jogo = K(jogo), Path(jogo)
        # os corpos proprios das racas (gerar_corpos.py montar): entram como se ja fossem do jogo
        self.corpos = {p.stem.upper(): p for p in (CORPOS / "bam").iterdir()} if corpos and (CORPOS / "bam").is_dir() else {}
        self.np = Path(jogo) / "NostalgiaPack"
        self.dolls = {p.stem.upper(): p for p in (self.np / "bg1_paperdolls").iterdir()}
        self.bg1 = {}
        for p in (self.np / "bg1_bam").iterdir():
            self.bg1.setdefault(p.stem.upper()[:4], {})[p.stem.upper()[4:]] = p
        self.k.pega("ANIMATE", 0x3F0)  # le a lista do override uma vez
        for n in INTEIROS:
            self.k.ov[f"{n}.BAM"] = inteiro(n)

    def pega(self, n):
        """uma animacao pelo nome: corpo novo ou arquivo do jogo"""
        return self.corpos[n].read_bytes() if n in self.corpos else self.k.pega(n, BAM)

    def nomes(self):
        return {n for n, t in self.k.r if t == BAM} | set(self.corpos)

    def tem(self, n, t):
        if t == BAM and n in self.corpos:
            return True
        return (n, t) in self.k.r or f"{n}.{K.EXT[t]}".upper() in self.k.ov

    def ini(self, n):
        n = f"{n:04X}"
        if self.corpos and (CORPOS / "ini" / f"{n}.INI").is_file():
            return (CORPOS / "ini" / f"{n}.INI").read_text(encoding="latin1")
        return self.k.pega(n, INI).decode("latin1").replace("\r\n", "\n") if self.tem(n, INI) else None

    def figura(self, n):
        return self.dolls[n].read_bytes() if n in self.dolls else self.pega(n)


def numero(r, s, c):
    """o numero do corpo: raca, sexo (0 homem, 1 mulher) e classe pela ordem de RACAS e CLASSES"""
    return (0x6500 if c == 4 else 0x6000 + 0x100 * c) + (0x10 * s + r if r < 6 else 0xC0 + 2 * (r - 6) + s)


def modelos(f):
    """(lista de modelos {id, nome, raca, sexo, figura, corpo}, inis novos, bams novos {nome: fonte})"""
    lista, inis, bams = [], {}, {n: ("k", n) for n in f.corpos}
    if f.corpos:
        inis = {int(p.stem, 16): p.read_text(encoding="latin1") for p in (CORPOS / "ini").iterdir()}
    todos = f.nomes()
    for r, nomes in enumerate(RACAS):
        for s in (0, 1):
            for c, classe in enumerate(CLASSES):
                num, quem = numero(r, s, c), f"{classe[s]} {nomes[s]}"
                ini = f.ini(num)
                if ini is None:
                    continue
                mago = c == 2 and valor(ini, "resref_armor_specific") == "W"
                rr, fig = valor(ini, "resref"), valor(ini, "resref_paperdoll")
                lista.append(dict(id=num, nome=quem, raca=r, sexo=s + 1, figura=("k", f"{fig}1INV"), corpo=("k", rr + "1G1")))
                if c == 2:  # o halfling nao tem corpo de mago: usa o do anao, com a figura dele mesmo
                    if not mago:
                        ini, rr, fig = f.ini(0x6202 + 0x10 * s), f"CD{'MF'[s]}W", f"CD{'MF'[s]}W"
                    assert r < 6 or r in MANTO_NOVO
                    for nivel, manto in MANTOS.items():
                        novo, rn = f"V{'ABCDEFGHIJKL'[2 * r + s] if r < 6 else MANTO_NOVO[r][0][s]}{nivel}W", (0x6220 + 0x10 * r if r < 6 else MANTO_NOVO[r][1]) + 4 * s + nivel - 2
                        dono = f"V{DONOS[rr[:3]]}{nivel}W"  # quem divide o corpo divide o arquivo
                        inis[rn] = troca(ini, armor_max_code=4, resref=dono, resref_paperdoll=novo)
                        for n in todos:
                            for vira, era in ((1, 1), (2, nivel), (3, nivel), (4, nivel)):
                                if n.startswith(f"{rr}{era}") and not n.endswith("INV"):
                                    bams[f"{dono}{vira}{n[5:]}"] = ("k", n)
                        bams.update({f"{novo}{v}INV": ("k", f"{fig}{nivel if v > 1 else 1}INV") for v in range(1, 5)})
                        lista.append(dict(id=rn, nome=f"{quem}, {manto}", raca=r, sexo=s + 1, figura=("k", f"{fig}{nivel}INV"), corpo=("k", f"{rr}{nivel}G1")))
                velho = BG1.get(num) if r < 6 else None
                if velho:
                    ini = (f.np / "bg1_ini" / f"{velho:04x}.ini").read_text(encoding="latin1")
                    ini = re.sub(r"^height_code_shield=WPH", "height_code_shield=WPS", ini, flags=re.M | re.I)  # a altura WPH nao tem escudo em jogo nenhum (P126); o 1060 e o bonecos_certos.tph so consertam se vierem depois
                    rr = valor(ini, "resref")
                    if rr not in f.bg1:
                        rr = rr[:3] + "S"  # o 5635 do pacote pede COMW, que ele nao traz: e o COMS
                    novo = "Q" + rr[1:]
                    quadro_mago = rr[3] == "S"
                    inis[velho] = troca(ini, resref=novo, armor_max_code=4 if quadro_mago else valor(ini, "armor_max_code"))
                    for n in f.bg1[rr]:
                        if quadro_mago and n[0] in "234":
                            continue  # iguais ao nivel 1; os mantos sao os niveis 5 a 7 e o item pede 2 a 4
                        bams[novo + (str(int(n[0]) - 3) if quadro_mago and n[0] in "567" else n[0]) + n[1:]] = ("b", rr + n)
                    for n in "1234":
                        o = f"{rr}{int(n) + 3 if quadro_mago and n != '1' else n}INV"
                        if o in f.dolls or f.tem(o, BAM):
                            bams[f"{novo}{n}INV"] = ("d", o)
                    lista.append(dict(id=velho, nome=f"{quem}, clássico do BG1", raca=r, sexo=s + 1, figura=("d", f"{rr}1INV"), corpo=("b", f"{rr}1G1")))
                    for nivel, manto in MANTOS.items() if quadro_mago else ():
                        wn, wi = f"W{rr[1:3]}{nivel}", 0x5650 + 8 * r + 4 * s + nivel - 2
                        inis[wi] = troca(ini, resref=wn, armor_max_code=4)
                        for n in f.bg1[rr]:
                            for vira, era in (("1", "1"), *((v, str(nivel + 3)) for v in "234")):
                                if n[0] == era:
                                    bams[wn + vira + n[1:]] = ("b", rr + n)
                        bams.update({f"{wn}{v}INV": ("d", f"{rr}{nivel + 3 if v > 1 else 1}INV") for v in range(1, 5)})
                        lista.append(dict(id=wi, nome=f"{quem} do BG1, {manto}", raca=r, sexo=s + 1, figura=("d", f"{rr}{nivel + 3}INV"), corpo=("b", f"{rr}{nivel + 3}G1")))
    if (ini := f.ini(MONGE_BG1)) is not None:  # a unica animacao de personagem que faltava na janela (P98); nao muda com a armadura, como o monge novo
        rr = valor(ini, "resref")
        lista.append(dict(id=MONGE_BG1, nome="Monge humano, clássico do BG1", raca=0, sexo=1, figura=("k", f"{rr}1INV"), corpo=("k", rr + "1G1")))
    for num, nome in ESPECIAIS.items():
        rr = valor(f.ini(num), "resref")
        lista.append(dict(tinge=valor(f.ini(num), "false_color") == "1", id=num, nome=f"{nome}, sem armadura à vista", raca=-1, sexo=1, figura=None, corpo=("k", rr + "1G1") if f.tem(rr + "1G1", BAM) else None))
    novos = {n for n in bams if (n, BAM) in f.k.r or f"{n}.BAM" in f.k.ov} - nossos(f.k.j) if not instalado(f.k.j) else set()  # instalado, os nomes sao os nossos
    assert not novos, f"nome ja usado pelo jogo: {sorted(novos)[:5]}"
    return lista, inis, bams


def le(f, onde):
    tipo, n = onde
    return f.bg1[n[:4]][n[4:]].read_bytes() if tipo == "b" else f.figura(n) if tipo == "d" else f.pega(n)


def degrades(f):
    im = Image.open(io.BytesIO(f.k.pega("RANGES12", 1))).convert("RGB")
    return [[im.getpixel((x, y)) for x in range(12)] for y in range(256)]


def tinge(pal, graus):
    """a paleta com as faixas de cor falsa trocadas pelas cores da amostra"""
    pal = list(pal)
    for parte, cor in enumerate(CORES):
        for i in range(12):
            pal[4 + 12 * parte + i] = graus[cor][i]
    for i in range(0x58, 0x100):
        parte = OITO[(i - 0x58) // 8] if i < 0x90 else 3 if 0xB0 <= i < 0xB8 else 4
        pal[i] = graus[CORES[parte]][2 + i % 8]
    return pal


def quadro(b, n, graus):
    """o quadro n ja colorido, e o ponto de apoio dele"""
    b = bam_foto.abre(b)
    of = struct.unpack_from("<I", b, 12)[0]
    cx, cy = struct.unpack_from("<hh", b, of + 12 * n + 4)
    tam, px, pal = bam_foto.cru(b, n)
    cores = tinge(pal, graus) if graus else pal
    im = Image.new("RGBA", tam)
    im.putdata([(0, 0, 0, 0) if x in (0, 1) else (*cores[x][:3], 255) for x in px])
    return im, cx, cy


def bonecos(f, lista, inis, bams):
    """poe em cada modelo figs = numero da figura de cada armadura (1 a 4) e devolve as figuras, cada uma com sete mascaras de tons (1 a 12; 13 = sombra)"""
    figuras, lugar = [], {}
    for m in lista:
        ini = inis.get(m["id"]) or f.ini(m["id"])
        fig, m["figs"] = valor(ini, "resref_paperdoll") or valor(ini, "resref"), [0] * 4
        for a in range(2 if tipo(m) == 2 else 4) if m["figura"] else ():
            n = f"{fig}{a + 1}INV"
            if n not in bams and not f.tem(n, BAM):
                continue
            b = bam_foto.abre(le(f, bams[n]) if n in bams else f.pega(n))
            if b not in lugar:
                figuras.append(mascaras(b))
                lugar[b] = len(figuras)
            m["figs"][a] = lugar[b]
    return figuras


def mascaras(b):
    tela = [[bytearray(TELA[0]) for _ in range(TELA[1])] for _ in PARTES]
    of = struct.unpack_from("<I", b, 12)[0]
    for i, n in enumerate(dict.fromkeys(bam_foto.ciclos(b)[0])):
        cx, cy = struct.unpack_from("<hh", b, of + 12 * n + 4)
        (w, h), px, _ = bam_foto.cru(b, n)
        for p, v in enumerate(px):
            x, y = p % w + max(0, -cx), p // w + 80 * i + max(0, -cy)
            if v == 0 or x >= TELA[0] or y >= TELA[1]:
                continue
            if v < 4:
                parte, tom = 0, 13
            elif v < 0x58:
                parte, tom = (v - 4) // 12, 1 + (v - 4) % 12
            else:  # o mesmo repartir de tinge()
                parte, tom = OITO[(v - 0x58) // 8] if v < 0x90 else 3 if 0xB0 <= v < 0xB8 else 4, 3 + v % 8
            if tom != 13 or not any(t[y][x] for t in tela):
                tela[parte][y][x] = tom
    return [b"".join(t) for t in tela]


def rle(px):
    out, i = bytearray(), 0
    while i < len(px):
        if px[i]:
            out.append(px[i])
            i += 1
        else:
            n = 1
            while i + n < len(px) and n < 256 and px[i + n] == 0:
                n += 1
            out += bytes((0, n - 1))
            i += n
    return bytes(out)


def bam_da_cor(quadros, graus):
    """um BAM por cor, com as sete mascaras de toda figura (quadro = 7 x figura + parte): so a paleta muda de um para outro"""
    pal = bytearray(1024)
    pal[:4] = b"\0\xff\0\0"
    for i, (r, g, b) in enumerate(graus):
        pal[4 * (i + 1):4 * (i + 2)] = bytes((b, g, r, 0))
    pal[52:56] = b"\0\0\0\x80"
    n = len(quadros)
    of, op, ol = 24, 24 + 12 * n + 4, 24 + 12 * n + 4 + 1024
    pos, ent = ol + 2 * n, b""
    for q in quadros:
        ent += struct.pack("<HHhhI", *TELA, 0, 0, pos)  # sem o bit 31: comprimido
        pos += len(q)
    return b"BAM V1  " + struct.pack("<HBB3I", n, 1, 0, of, op, ol) + ent + struct.pack("<HH", n, 0) + bytes(pal) + struct.pack(f"<{n}H", *range(n)) + b"".join(quadros)


def grade(graus, ordem):
    """a grade das 256 cores, um quadrado cada: do tom claro ao escuro"""
    im = Image.new("RGBA", (COLUNAS * LADO, 11 * ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, c in enumerate(ordem):
        x, y = i % COLUNAS * LADO, i // COLUNAS * ALTO
        for k in range(ALTO - 2):  # do claro ao escuro, como o tecido no boneco
            d.line((x + 1, y + 1 + k, x + LADO - 2, y + 1 + k), fill=(*graus[c][2 + k * 8 // (ALTO - 2)], 255))
    return im


def moldura():
    """quadro 0 vazio, quadro 1 o quadrado da cor escolhida"""
    qs = [Image.new("RGBA", (LADO, ALTO), (0, 0, 0, 0)) for _ in range(2)]
    ImageDraw.Draw(qs[1]).rectangle((0, 0, LADO - 1, ALTO - 1), outline=(0, 0, 0, 255), width=4)
    ImageDraw.Draw(qs[1]).rectangle((0, 0, LADO - 1, ALTO - 1), outline=(255, 236, 150, 255), width=3)
    return qs


def amostra(f, m, graus):
    """200x230: a figura do inventario a esquerda e o boneco do jogo, em dobro, a direita"""
    o = Image.new("RGBA", (300, 230))
    if m["figura"]:
        b = le(f, m["figura"])
        fig = Image.new("RGBA", (130, 160))
        for i, n in enumerate(dict.fromkeys(bam_foto.ciclos(b)[0])):
            im, cx, cy = quadro(b, n, graus)
            fig.alpha_composite(im, (max(0, -cx), 80 * i + max(0, -cy)))
        o.alpha_composite(fig.resize((182, 224), Image.Resampling.LANCZOS), (0, 3))
    if m["corpo"]:
        b = le(f, m["corpo"])
        n = next(q for c in bam_foto.ciclos(b) for q in c if q != 0xFFFF and bam_foto.cru(b, q)[0][0] > 8)
        im, _, _ = quadro(b, n, graus if m.get("tinge", True) else None)
        im = im.resize((im.width * 2, im.height * 2), Image.Resampling.LANCZOS)
        o.alpha_composite(im.crop((0, 0, min(im.width, 120), min(im.height, 230))), (max(180, 240 - im.width // 2), max(0, 200 - im.height)))
    return o


def paleta(graus):
    """as 256 cores do motor, cinzas antes, depois pelo matiz"""
    def chave(n):
        h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in graus[n][7]))
        return (s > 0.18, round(h * 24) if s > 0.18 else 0, v)
    return sorted(range(256), key=chave)


def bola(graus):
    im = Image.new("RGBA", (42, 42), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, c in enumerate(graus):
        d.ellipse((1 + i * 1.6, 1 + i * 1.6, 40 - i * 1.6, 40 - i * 1.6), fill=(*c, 255))
    return im


def grava(x):
    destino, b = x
    destino.write_bytes(aperta(b))


def tipo(m):
    """0 = roupa comum, couro, corrente, placas; 1 = roupa comum e os tres mantos; 2 = roupa comum e um manto so"""
    return 0 if "Mag" not in m["nome"] else 2 if "manto" in m["nome"] else 1


def lobas(f):
    """(arquivos soltos, texto do WeiDU): quem e femea pela ficha usa a lobisomem femea, na criatura e na transformacao de jogadora"""
    pares, soltos, txt = {0x7E00: 0x7E10, 0x7E01: 0x7E20}, {}, "// gerado por ferramentas/gerar_aparencias.py\n"
    for de, para in pares.items():
        eff = bytearray(0x110)
        eff[:16] = b"EFF V2.0EFF V2.0"
        # troca o boneco (53) de quem usa a garra, enquanto usa
        struct.pack_into("<IIIIIIIHH", eff, 0x10, 53, 1, 0, para, 2, 2, 0, 100, 0)
        soltos[f"UVLOBA{para >> 4 & 15}.EFF"] = bytes(eff)
    for n in sorted({n for n, t in f.k.r if t == 0x3F1} | {n[:-4] for n in f.k.ov if n.endswith(".CRE")}):
        b = f.k.pega(n, 0x3F1)
        corpo = struct.unpack_from("<I", b, 0x28)[0] if len(b) > 0x2D3 else 0
        if corpo in pares and b[0x237] == 2:
            txt += f"COPY_EXISTING ~{n}.cre~ ~override~\n  WRITE_LONG 0x28 {pares[corpo]:#x}\n"
    itens = {n for n, t in f.k.r if t == 0x3ED} | {n[:-4] for n in f.k.ov if n.endswith(".ITM")}
    for n in sorted(itens):
        b = f.k.pega(n, 0x3ED)
        for q in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48) if b[:4] == b"ITM " else ():
            cria = b[q + 0x14:q + 0x1C].split(b"\0")[0].decode("latin1").upper()
            if struct.unpack_from("<H", b, q)[0] == 135 and f.tem(cria, 0x3F1):
                corpo = struct.unpack_from("<I", f.k.pega(cria, 0x3F1), 0x28)[0]
                if corpo in pares:  # 177 com IDS 7 (sexo) e valor 2 (femea)
                    txt += (f"COPY_EXISTING ~{n}.itm~ ~override~\n  LPF ADD_ITEM_EQEFFECT INT_VAR insert_point = {struct.unpack_from('<H', b, 0x70)[0]} opcode = 177 target = 1 timing = 2 parameter1 = 2 parameter2 = 7 "  # depois do 135: antes dele, ele apaga o nosso
                            f"STR_VAR resource = ~UVLOBA{pares[corpo] >> 4 & 15}~ END\n")
    return soltos, txt


PACOTES = 5  # um BIF do jogo guarda no maximo 16383 arquivos (14 bits), e o WeiDU fica lento muito antes disso; o tp2 conta os mesmos cinco


def montar(jogo):
    f = Fonte(jogo)
    lista, inis, bams = modelos(f)
    graus = degrades(f)
    shutil.rmtree(MOD, ignore_errors=True)
    partes = [f"bam{i}" for i in range(PACOTES)]
    for p in (*partes, "spl", "solto"):
        (MOD / "dados" / p).mkdir(parents=True)
    for p in FONTE.iterdir():
        shutil.copy2(p, MOD)
    for n, t in inis.items():
        (MOD / "dados/solto" / f"{n:04X}.INI").write_text(t, encoding="latin1", newline="\r\n")
    with ProcessPoolExecutor(6) as fila:
        list(fila.map(grava, ((MOD / "dados" / partes[i % PACOTES] / f"{n}.bam", le(f, o)) for i, (n, o) in enumerate(sorted(bams.items()))), chunksize=32))
    for letra, local in PARTES:
        for c in range(256):
            (MOD / "dados/spl" / f"UVK{letra}{c:02X}.spl").write_bytes(magia(local, c))
    assert all(sum(1 for _ in (MOD / "dados" / p).iterdir()) < 16000 for p in partes)
    ordem, solto = paleta(graus), MOD / "dados/solto"
    vazio = Image.new("RGBA", (42, 42), (0, 0, 0, 0))
    ImageDraw.Draw(vazio).rectangle((1, 1, 40, 40), outline=(150, 140, 110, 255))
    (solto / "UVACOR.BAM").write_bytes(iwd2_ui.gravar_bam([[vazio] + [bola(graus[c]) for c in ordem]]))
    (solto / "UVAGRAD.MOS").write_bytes(iwd2_ui.gravar_mos(grade(graus, ordem)))
    (solto / "UVAMARC.BAM").write_bytes(iwd2_ui.gravar_bam([moldura()]))
    for n in INTEIROS:
        shutil.copyfile(inteiro(n), solto / f"{n}.BAM")
    for n, b in flechas(f, bams).items():
        (solto / n).write_bytes(b)
    quadros = [rle(p) for fig in bonecos(f, lista, inis, bams) for p in fig]
    with ProcessPoolExecutor(6) as fila:
        list(fila.map(grava, ((MOD / "dados/bam0" / f"UVF{c:02X}.bam", bam_da_cor(quadros, graus[c])) for c in range(256)), chunksize=8))
    for i, m in enumerate(lista):
        (solto / f"UVAM{i + 1:03d}.BAM").write_bytes(iwd2_ui.gravar_bam([[amostra(f, m, graus)]]))
    dados = "-- gerado por ferramentas/gerar_aparencias.py\nuvModelos = {\n" + "".join(
        f"  {{ id = {m['id']}, raca = {m['raca']}, sexo = {m['sexo']}, tipo = {tipo(m)}, figs = {{ {', '.join(map(str, m['figs']))} }}, nome = '{m['nome']}' }},\n" for m in lista) + "}\nuvPaleta = { " + ", ".join(map(str, ordem)) + " }\n"
    (solto / "M_UVAPAD.LUA").write_text(dados, encoding="utf-8")
    ja = {int(l.split()[0], 0) for l in f.k.pega("ANIMATE", 0x3F0).decode("latin1").splitlines() if re.match(r"0x[0-9A-Fa-f]+\s", l)} if not instalado(jogo) else {n for n in inis if n & 0xFF in (4, 5, 0x14, 0x15) and n >= 0x6000}
    soltos, txt = lobas(f) if f.corpos else ({}, "")
    for n, b in soltos.items():
        (solto / n).write_bytes(b)
    (MOD / "dados/lobas.tpa").write_text(txt, encoding="latin1")
    (MOD / "dados/ids.txt").write_text("".join(f"0x{n:04X} {s}\n" for n, s in simbolos(lista, inis).items() if n not in ja))
    return lista, inis, bams


def simbolos(lista, inis):
    """{numero: simbolo do ANIMATE.IDS}: e o nome que o EEKeeper e o Near Infinity mostram; sem acento e sem repetir"""
    nomes = {**dict.fromkeys(inis, ""), **{m["id"]: m["nome"] for m in lista}, 0x7E10: "Lobisomem femea", 0x7E20: "Lobisomem maior femea"}
    out, vistos = {}, set()
    for n in sorted(inis):
        limpo = unicodedata.normalize("NFD", nomes[n]).encode("ascii", "ignore").decode().upper()
        s = "UV_" + (re.sub(r"[^A-Z0-9]+", "_", limpo).strip("_") or f"APARENCIA_{n:04X}")
        out[n] = f"{s}_{n:04X}" if s in vistos else s
        vistos.add(s)
    return out


def conferir(jogo):
    k = K(jogo)
    k.pega("ANIMATE", 0x3F0)
    falhas = [] if instalado(jogo) else ["univo_aparencia fora do WeiDU.log"]
    dados = next((p.read_text(encoding="utf-8") for n, p in k.ov.items() if n == "M_UVAPAD.LUA"), "")
    ids = [int(x) for x in re.findall(r"id = (\d+)", dados)]
    for i, n in enumerate(ids, 1):
        if f"{n:04X}.INI" not in k.ov and (f"{n:04X}", INI) not in k.r:
            falhas.append(f"modelo 0x{n:04X} sem INI")
        elif f"{n:04X}.INI" in k.ov:
            ini = k.ov[f"{n:04X}.INI"].read_text(encoding="latin1")
            rr = valor(ini, "resref")
            if rr[0] in "QVWZ":
                for x in (f"{rr}1G1", f"{valor(ini, 'resref_paperdoll') or rr}1INV"):
                    if (x, BAM) not in k.r:
                        falhas.append(f"modelo 0x{n:04X} sem {x}")
        if f"UVAM{i:03d}.BAM" not in k.ov:
            falhas.append(f"modelo 0x{n:04X} sem amostra")
    falhas += [f"{n}.BAM nao e o inteiro do BG1:EE" for n in INTEIROS if f"{n}.BAM" not in k.ov or k.ov[f"{n}.BAM"].read_bytes() != inteiro(n).read_bytes()]
    faltam = [f"UVK{p}{c:02X}" for p, _ in PARTES for c in range(256) if (f"UVK{p}{c:02X}", SPL) not in k.r]
    faltam += [f"UVF{c:02X}" for c in range(256) if (f"UVF{c:02X}", BAM) not in k.r]
    return falhas + ([f"{len(faltam)} magias ou bonecos de cor faltando"] if faltam else []) + ([] if ids else ["sem a lista de modelos"]), len(ids)


def nossos(jogo):
    """os desenhos que o pacote ja posto na pasta diz que sao nossos: tirado o mod, a municao (que vem por cima) ainda guarda na override os corpos que copiou dele (30/12).
    E os arcos do 1070 (univo_eet/flecha): do zero ele vem antes e ja poe os das racas novas, com o mesmo desenho daqui (01/01/2027)"""
    return {p.stem.upper() for d in ("univo_aparencia/dados/bam*/*", "univo_eet/flecha/*") for p in Path(jogo).glob(d)} if jogo else set()


def da_casa(jogo, ext):
    """nomes que algum mod nosso (univo_*) leva prontos: copias que ele tirou dos feiticos das racas numa montagem anterior (30/12). As racas por cima os regravam, da magia ja consertada"""
    return {p.stem.upper() for d in Path(jogo).glob("univo_*") for p in d.rglob(f"*.{ext}", case_sensitive=False)} if jogo else set()


def instalado(jogo):
    return bool(re.search(r"^~UNIVO_APARENCIA/", (Path(jogo) / "WeiDU.log").read_text(errors="replace"), re.M | re.I))


def weidu(jogo, *args):
    p = subprocess.run(["./weidu", TP2, "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", *args],
                       cwd=jogo, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
    return p.stdout + p.stderr


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("montar", "instalar", "tirar", "conferir", "lua"))
    p.add_argument("jogo", type=Path)
    p.add_argument("--aplicar", action="store_true")
    p.add_argument("--final", action="store_true")
    a = p.parse_args(argv)
    jogo = a.jogo.resolve()
    if a.acao == "montar":
        lista, inis, bams = montar(jogo)
        print(f"{MOD}: {len(lista)} modelos, {len(inis)} numeros novos, {len(bams)} animacoes")
        return 0
    if a.acao == "conferir":
        falhas, n = conferir(jogo)
        print("\n".join(falhas) or f"univo_aparencia: {n} modelos e 1792 cores no lugar")
        return int(bool(falhas))
    if jogo == iwd2_ui.FINAL.resolve() and not a.final:
        print("RECUSADO: a versao final so muda com o Rafael (--final)")
        return 2
    if a.acao == "lua":  # so as telas (m_uv*.lua) mudaram: troca o que ja esta instalado, sem refazer os corpos nem o que veio depois
        for f in sorted(FONTE.glob("m_uv*.lua")):
            for alvo in [q for q in (jogo / "override").iterdir() if q.name.lower() == f.name] + [q for q in (jogo / "univo_aparencia").glob("*") if q.name.lower() == f.name]:
                if alvo.read_bytes() != f.read_bytes():
                    print(("trocado: " if a.aplicar else "mudaria: ") + str(alvo.relative_to(jogo)))
                    if a.aplicar:
                        shutil.copyfile(f, alvo)
        return 0
    tem = instalado(jogo)
    if not a.aplicar:
        print(f"simulacao: {a.acao} em {jogo} (instalado agora: {'sim' if tem else 'nao'})")
        return 0
    if tem:
        weidu(jogo, "--force-uninstall", "0")
        if instalado(jogo):
            print("nao desinstalou")
            return 1
    if a.acao == "tirar":
        return 0
    montar(jogo)
    if (jogo / "univo_aparencia").exists():
        shutil.rmtree(jogo / "univo_aparencia")  # ja desinstalado: o backup nao tem mais nada a devolver
    shutil.copytree(MOD, jogo / "univo_aparencia")
    saida = weidu(jogo, "--force-install", "0")
    falhas, n = conferir(jogo)
    print("\n".join(falhas + saida.splitlines()[-25:]) if falhas else f"univo_aparencia instalado e conferido: {n} modelos")
    return int(bool(falhas))


if __name__ == "__main__":
    sys.exit(main())
