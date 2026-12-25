#!/usr/bin/env python3
"""gerar_magias_iwd2.py - P93: monta as 48 magias do IWD2 (magias_novas.py) para UMA instalacao, em JOGO/univo_eet/magias_iwd2/ (fora do git: tem arte e texto comprados).

Roda na hora de instalar o componente 975 do univo_eet, com ele e o 980 ja tirados: os numeros livres de magia, projetil e estado mudam de uma instalacao para outra.
Faz: criaturas da ficha original (o iwd2_eet infla as dele), armas simples, efeitos, projeteis, magias, icones, pergaminhos, e o magias_dados.tpa com os textos.
Uso: python3 ferramentas/gerar_magias_iwd2.py JOGO [--iwd2 PASTA] | JOGO --conferir (depois de instalado: 0 = tudo no lugar)
"""
import argparse
import collections
import json
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cre_iwd2 as c2  # noqa: E402
import magias_iwd2 as m2  # noqa: E402
import magias_novas as mn  # noqa: E402
from lojas_itens import Leitor, ler_sto, res  # noqa: E402
from origem_override import TIPOS  # noqa: E402

ESCOLA = {1: "Abjuração", 2: "Conjuração", 3: "Adivinhação", 4: "Encantamento", 5: "Ilusão", 6: "Evocação", 7: "Necromancia", 8: "Alteração"}
PRECO = {1: 100, 2: 200, 3: 300, 4: 500, 5: 1000, 6: 2000, 7: 3000, 8: 4000, 9: 5000}
# icone de estado cujo texto na saga e de outra coisa: linha nova na STATDESC
ESTADO = {"spwi419": "Fúria", "spwi712": "Barreira Elemental", "sppr210": "Barreira Elemental Menor", "spwi107": "Esplendor da Águia", "spwi228": "Armadura da Morte",
          "spwi909": "Égide", "sppr801": "Aura Sagrada"}
ARTE = {"sppr801": "sppr408"}  # a Aura Sagrada nao tem icone nem no IWD2: usa o do Circulo Magico contra o Mal
# molde na saga: nome, sons, raca, classe, corpo. Escolhidos entre as que existem nos dois jogos com o mesmo nome e corpo
MOLDE = dict(x.split(":") for x in """dog:00dog beetl:41sbeetl gobln:00worgra spidr:41sspidr wolf:00swlf orc:30orcru elzds:icliz01 enoro:41senoro lmr:41lemure wwlf:41sdgwlf
hkh:51hhr min:minfle mum:41sgmum rmyc:53redmyc fsal:61salfro sal:41sdsal yeti:41sdyet oty:41soty uhk:51umb gmum:41sgmum scg:41sscg bsc:41sbsc cyc:41scyc dnd:41sdnd raba:41sraba
frgnt:41sfrgnt gfyr:41sgfyr gwwlf:41sgwwlf rem:41srem cat:10catf drat:rat wlf:00swlf snk:41ssnk bber:41sbber abor:20borarc pnt:41spnt dwlf:41sdwlf cber:41scber wrg:41swrg
gvpr:41sgvpr dber:41scber slon:41sslon wtwlf:30wwlf ear16:41sear16 wat16:41swat16 pber:41bearpo ear20:41sear20 wat20:41swat16 ear24:41sear24 wat24:41swat24
ear16L:41sear16 wat16L:41swat16 fir16L:41sfir16 air16L:41sair16 shm:41sshm vpr:00svprg""".split())
LEGIAO = {"ear16L": "lear", "wat16L": "lwat", "fir16L": "lfir", "air16L": "lair"}
BONUS_BASE = {5: 1, 6: .75, 7: 1, 8: 1, 1: 1, 2: .75, 3: .75, 4: .75, 9: .75, 10: .5, 11: .5}
ITEM = {"11veira1": "z1veira1", "62cifey1": "z6cifey1"}


def nome_cre(x):
    return "uvm" + LEGIAO.get(x, x)


def mod3(v):
    """o ajuste de atributo da 3a edicao"""
    return v // 2 - 5


def tab2da(texto):
    ls = [x.split() for x in texto.splitlines() if x.strip()][2:]
    return {x[0].upper(): dict(zip(ls[0], x[1:])) for x in ls[1:]}


def ficha2(o, strmod, dexmod, savewar):
    """ficha da 3a edicao -> numeros da 2a, com o ajuste de atributo da 2a descontado: o motor soma sozinho"""
    f, d = str(min(25, o["for"])), str(min(25, o["des"]))
    nivel = max(1, o["nivel"])
    bba = o["bba"] or int(nivel * BONUS_BASE.get(o["classe"], 1))
    s = lambda k: int(savewar[k][str(min(50, nivel))])  # noqa: E731
    r = {k: max(-100, min(100, 5 * o["r_" + k])) for k in ("fogo", "frio", "elet", "acid", "corte", "esmaga", "perfura", "missil")}
    return {"ca": 20 - (o["ca"] + mod3(o["des"])) - int(dexmod[d]["AC"]), "tac0": 20 - (bba + mod3(o["for"])) + int(strmod[f]["TO_HIT"]),
            "dano": mod3(o["for"]) - int(strmod[f]["DAMAGE"]), "ataques": max(o["ataques"], 1 + (bba - 1) // 5, 1), "nivel": nivel,
            "salva": [s(k) for k in ("DEATH", "WANDS", "POLY", "BREATH", "SPELL")], "r": r,
            "r_magia": max(0, min(100, 5 * (o["r_magia"] - nivel - 1))) if o["r_magia"] else 0}


def efeito(x, nivel, eu, troca=None):
    """48 bytes. troca: {recurso antigo: novo}"""
    r = {"@": eu, **(troca or {})}.get(x["res"], x["res"])
    t = 0 if x["op"] in (206, 318, 324) and not x["dur"] else x["t"]  # "nao vale para este alvo" e pergunta feita na hora, nao estado permanente
    return struct.pack("<HBBiiBBiBB8siiiiI", x["op"], x["alvo"], 0 if x["alvo"] == mn.EU else nivel, x["p1"], x["p2"], t, x["resiste"], x["dur"], x["prob"][1], x["prob"][0],
                       r.encode("latin-1"), *x["dado"], x["salva"], x["bonus"], x["esp"])


def spl(tipo, escola, nivel, icone, formas, marcas=0, anim=0, proibe=0, seg=13):
    """formas: [(nivel minimo, alvo, alcance, velocidade, projetil, [efeito em bytes])]"""
    cab = bytearray(0x72)
    cab[0:8] = b"SPL V1  "
    struct.pack_into("<ii", cab, 8, -1, -1)
    struct.pack_into("<IHIHBBB", cab, 0x18, marcas, tipo, proibe, anim, 0, escola, 0)
    cab[0x27] = seg
    struct.pack_into("<I", cab, 0x34, nivel)
    struct.pack_into("<H8s", cab, 0x38, 1, icone.encode())
    struct.pack_into("<ii", cab, 0x50, -1, -1)
    struct.pack_into("<IHIHH", cab, 0x64, 0x72, len(formas), 0x72 + 40 * len(formas), 0, 0)
    hs, es, n = b"", b"", 0
    for minimo, alvo, alc, vel, proj, efs in formas:
        hs += struct.pack("<BBH8sBBHHHHHHHHHHHHH", 1, 0, 4 if tipo == 4 else 2, icone.encode(), alvo, 0, alc, minimo, vel, 0, 0, 0, 0, 0, len(efs), n, 0, 0, proj)
        es += b"".join(efs)
        n += len(efs)
    return bytes(cab) + hs + es


def arma(molde, d):
    """arma simples do IWD2 (ITM V2.0) no formato da saga, com os dados exatos"""
    if struct.unpack_from("<H", d, 0x68)[0] != 1:
        raise ValueError("arma simples com mais de uma forma")
    b, a = bytearray(molde[:0x72 + 0x38]), struct.unpack_from("<I", d, 0x64)[0]
    struct.pack_into("<I", b, 0x18, struct.unpack_from("<I", d, 0x18)[0])
    for o in (0x10, 0x3A, 0x44, 0x58, 0x76):
        b[o:o + 8] = bytes(8)
    struct.pack_into("<I", b, 0x60, struct.unpack_from("<I", d, 0x60)[0])
    b[0x72], b[0x72 + 0x12] = d[a], d[a + 0x12]
    b[0x72 + 0x0E:0x72 + 0x10] = d[a + 0x0E:a + 0x10]
    b[0x72 + 0x14:0x72 + 0x1E] = d[a + 0x14:a + 0x1E]  # acerto, dado, dano, tipo
    b[0x72 + 0x26:0x72 + 0x32] = d[a + 0x26:a + 0x32]
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 1, 0x72 + 0x38, 0, 0)
    struct.pack_into("<HH", b, 0x72 + 0x1E, 0, 0)
    return bytes(b)


def criatura(molde, o, f, itens, scripts, legiao=False):
    b = bytearray(molde[:0x2D4])
    struct.pack_into("<I", b, 0x10, 0)
    struct.pack_into("<III", b, 0x14, 0, 0, 0)  # XP que da, XP propria, ouro
    struct.pack_into("<IHH", b, 0x20, 0, o["vida"], o["vida"])
    b[0x33] = 0
    struct.pack_into("<hh4hbB5B", b, 0x46, f["ca"], f["ca"], 0, 0, 0, 0, f["tac0"], f["ataques"], *f["salva"])
    r = f["r"]
    struct.pack_into("<11b", b, 0x59, r["fogo"], r["frio"], r["elet"], r["acid"], f["r_magia"], r["fogo"], r["frio"], r["corte"], r["esmaga"], r["perfura"], r["missil"])
    b[0x234:0x237] = bytes((f["nivel"], 0, 0))
    b[0x238:0x23F] = bytes((min(25, o["for"]), 0, min(25, o["int"]), min(25, o["sab"]), min(25, o["des"]), min(25, o["con"]), min(25, o["car"])))
    b[0x244:0x248] = bytes(4)
    for k, x in enumerate((scripts + [""] * 5)[:5]):
        b[0x248 + 8 * k:0x250 + 8 * k] = x.encode().ljust(8, b"\0")
    b[0x270] = 255 if legiao else 128
    b[0x275] = 6  # convocada: some com o tempo, conta no limite e e o que o Dispensar procura
    b[0x27B] = o["tend"] if o["tend"] else 0x22
    b[0x280:0x2A0] = bytes(32)
    vagas = [-1] * 38
    lista = b""
    for k, (vaga, item) in enumerate(itens.items()):
        vagas[2 if vaga == 10 else vaga] = k
        lista += struct.pack("<8sHHHHI", item.encode(), 0, 0, 0, 0, 1)
    mem = b"".join(struct.pack("<HHHHII", n, 0, 0, t, 0, 0) for t, q in ((0, 7), (1, 9), (2, 1)) for n in range(q))
    efs = [struct.pack("<HBBiiBBiBB8siiiiI", op, 1, 0, p1, p2, 9, 0, 0, 100, 0, b"", 0, 0, 0, 0, 0) for op, p1, p2 in
           ([(73, f["dano"], 0)] if f["dano"] else []) + ([(233, 3, 114)] if 10 in itens else []) + ([(233, 1, 99)] if "z0cwhala" in itens.values() else [])]
    pm = 0x2D4
    pi = pm + len(mem)
    pe = pi + len(lista)
    pv = pe + 48 * len(efs)
    struct.pack_into("<11I", b, 0x2A0, pm, 0, pm, 17, pi, 0, pv, pi, len(itens), pe, len(efs))
    b[0x2CC:0x2D4] = bytes(8)
    return bytes(b) + mem + lista + b"".join(efs) + struct.pack("<38hHH", *vagas, 0, 0)


def descricao(m, escola, nivel, vel):
    return (f"{m['pt']}\n({ESCOLA[escola]})\n\nNível: {nivel}\nAlcance: {m['alcance']}\nDuração: {m['dur']}\nTempo de Lançamento: {'1 rodada' if vel >= 10 else vel}\n"
            f"Área de Efeito: {m['area']}\nJogada de Salvamento: {m['salva']}\n\n{m['texto']}")


def segundo_tipo(m, efs):
    """MSECTYPE: 6 convocar, 10 dano, 11 incapacitar, 7 proteger em combate, 13 fora de combate"""
    ops = {x["op"] for x in efs}
    if 67 in ops or "uvmvibo" in {x["res"] for x in efs}:
        return 6
    if m["hostil"]:
        return 10 if 12 in ops else 11
    return 7 if ops & {0, 27, 28, 120, 177, 272} else 13


def livres(usados, texto_ids, tipo, nivel, faixa):
    """numeros sem arquivo e sem linha na SPELL.IDS"""
    pre, base = ("spwi", 2000) if tipo == 1 else ("sppr", 1000)
    ids = {int(x.split()[0]) for x in texto_ids.splitlines()[1:] if x.split() and x.split()[0].isdigit()}
    return [k for k in faixa if f"{pre}{nivel}{k:02d}" not in usados and base + 100 * nivel + k not in ids]


def imunidade_no_fim(efs):
    """os 102 por ultimo: a imunidade a feiticos de nivel N barra os efeitos de poder N que a propria magia aplica depois dela (visto em jogo, 25/12)"""
    return sorted(efs, key=lambda e: struct.unpack_from("<H", e)[0] == 102)


def consertada(b, no_alvo, mais):
    """a mesma magia (nome, texto, icone) com a imunidade no fim; so para arquivo de uma forma, com os efeitos no fim do arquivo"""
    ho, hn, eo = struct.unpack_from("<IHI", b, 0x64)
    n, j = struct.unpack_from("<HH", b, ho + 0x1E)
    ini = eo + 48 * j
    if hn != 1 or ini + 48 * n != len(b):
        raise ValueError("magia com mais de uma forma, ou com dados depois dos efeitos")
    efs = [bytes(b[ini + 48 * k:ini + 48 * k + 48]) for k in range(n)]
    if no_alvo:
        efs = [e[:2] + b"\2" + e[3:] for e in efs]
    d = bytearray(b[:ini] + b"".join(imunidade_no_fim(efs + mais)))
    struct.pack_into("<H", d, ho + 0x1E, n + len(mais))
    return bytes(d)


class Gerador:
    def __init__(self, jogo, iwd2):
        self.jogo, self.l, self.j = jogo, Leitor(jogo), m2.JogoIwd2(iwd2)
        self.over2 = {p.name.lower(): p for d in Path(iwd2).iterdir() if d.name.lower() == "override" for p in d.iterdir()}
        self.saida = jogo / "univo_eet" / "magias_iwd2"
        self.txt = lambda n: self.l.ler(n, "2da").decode("latin-1")
        self.arq, self.dados, self.feitas = {}, ["// Gerado por gerar_magias_iwd2.py; vale so para a instalacao lida. Nao editar."], []

    def ler2(self, n, ext):
        p = self.over2.get(f"{n}.{ext}")
        d = p.read_bytes() if p else self.j.conteudo(n, TIPOS[ext])
        if not d:
            raise ValueError(f"o Icewind Dale 2 nao tem {n}.{ext}")
        return d

    def ler1(self, n, ext):
        d = self.l.ler(n, ext)
        if not d:
            raise ValueError(f"a instalacao nao tem {n}.{ext}")
        return d

    def por(self, nome, d):
        base = nome.split(".")[0]
        if len(base) > 8 or nome in self.arq:
            raise ValueError(f"nome longo ou repetido: {nome}")
        self.arq[nome] = d

    def fala(self, nome, pares):
        """textos do arquivo: {campo: texto}"""
        self.dados.append(f"COPY_EXISTING ~{nome}~ ~override~")
        self.dados += [f"  SAY {k} ~{v}~" for k, v in pares]

    # ---- criaturas
    def item(self, n):
        novo = "uvm" + n[2:]
        if not re.fullmatch(r"00\dd\d+[spc]", n):
            novo = ITEM.get(n, "z0" + n[2:])
            self.ler1(novo, "itm")
            return novo
        if novo + ".itm" not in self.arq:
            self.por(novo + ".itm", arma(self.ler1("p1-4", "itm"), self.ler2(n, "itm")))
        return novo

    def criaturas(self, quais):
        tabs = [tab2da(self.txt(x)) for x in ("strmod", "dexmod", "savewar")]
        for x in quais:
            orig = "00s" + (x[:-1] if x in LEGIAO else x)
            o = c2.ler(self.ler2(orig, "cre"))
            f = ficha2(o, *tabs)
            itens = {}
            for vaga, i in o["lugares"].items():
                itens[vaga] = self.item(i)
            sc = ["uvmlegi"] if x in LEGIAO else [s for s in o["scripts"] if s not in ("", "none") and self.l.ler(s, "bcs")]
            if not sc:
                sc = ["00aatgn"]  # o gato e o rato do IWD2 nao tem script: parados nao ajudam ninguem
            if o["scripts"][:1] == ["00selem0"] and x not in LEGIAO:
                sc = ["00aatgn"]
            self.por(nome_cre(x) + ".cre", criatura(self.ler1(MOLDE[x], "cre"), o, f, itens, sc, x in LEGIAO))
            if x in mn.NOMES_CRE:
                self.fala(nome_cre(x) + ".cre", [("NAME1", mn.NOMES_CRE[x]), ("NAME2", mn.NOMES_CRE[x])])

    # ---- efeitos avulsos
    def pecas(self):
        def eff(op, alvo, p1=0, p2=0, t=0, dur=0, prob=(100, 0), r="", dado=(0, 0), salva=0, bonus=0, resiste=2):
            b = bytearray(0x110)
            b[0:16] = b"EFF V2.0EFF V2.0"
            struct.pack_into("<IIIiiIIHH8siiii", b, 0x10, op, alvo, 0, p1, p2, t, dur, *prob, r.encode(), *dado, salva, bonus)
            struct.pack_into("<I", b, 0x5C, resiste)
            return bytes(b)

        def de(base, **k):
            b = bytearray(self.ler1(base, "eff"))
            for campo, v in k.items():
                o, f = {"r": (0x30, "8s"), "dur": (0x28, "I")}[campo]
                struct.pack_into("<" + f, b, o, v.encode() if f == "8s" else v)
            return bytes(b)
        self.por("uvmblnk.eff", eff(120, 1, p1=20, p2=0, dur=1, prob=(49, 0)))
        so_de = lambda *ks: [mn.e(324, 0, k, res="@", resiste=2) for k in ks]  # noqa: E731
        curta = lambda n, efs: self.por(n + ".spl", spl(4, 0, 1, "", [(1, 1, 300, 0, 1, [efeito(x, 0, n) for x in efs])]))  # noqa: E731
        for k in range(1, 6):
            curta(f"uvmdad{k}", [*so_de(1, 27), mn.e(12, k, mn.MAGICO << 16, dado=(1, 4), resiste=1)])
            self.por(f"uvmdar{k}.eff", de("spwi403d", r=f"uvmdad{k}"))
        curta("uvmcega", [mn.e(324, 3, 118, res="@", resiste=2), mn.e(74, dur=18, salva=mn.MORTE, resiste=1), mn.e(142, 0, 8, dur=18, salva=mn.MORTE, resiste=1), mn.e(215, res="illush", salva=mn.MORTE, resiste=1)])
        self.por("uvmholy.eff", de("spwi403d", r="uvmcega"))
        self.por("uvmvibo.eff", de("effv1", r="uvmvpr"))
        self.projetil = {}
        ids = {int(x.split()[0], 0) for x in self.l.ler("projectl", "ids").decode("latin-1").splitlines() if re.match(r"(0x)?[0-9a-f]+\s", x, re.I)}
        n = max(ids) + 1
        for nome, (base, raio) in mn.PROJETEIS.items():
            b = bytearray(self.ler1(base, "pro"))
            struct.pack_into("<HH", b, 0x204, raio, raio)
            self.por(nome + ".pro", bytes(b))
            self.projetil[nome] = n + 1  # na magia vale o numero da PROJECTL mais 1
            self.dados += [f"APPEND ~projectl.ids~ ~{n:#x} {nome.upper()}~ UNLESS ~{nome.upper()}~", f"APPEND ~missile.ids~ ~{n + 1} {nome}~ UNLESS ~{nome}~"]
            n += 1
        for nome, (base, raio) in mn.REFEITOS.items():
            b = bytearray(self.ler1(base, "pro"))
            struct.pack_into("<HH", b, 0x204, raio, raio)
            self.por(nome + ".pro", bytes(b))

    # ---- arte
    def icones(self, iwd):
        """(da magia, do livro, do pergaminho)"""
        import bam_foto  # noqa: PLC0415
        import iwd2_ui  # noqa: PLC0415
        import zlib  # noqa: PLC0415
        k = "uvm" + iwd[2] + iwd[4:]
        if k + "c.bam" in self.arq:
            return k + "c", k + "b", k + "a"
        d = self.ler2(ARTE.get(iwd, iwd), "spl")
        ic = res(d[0x3A:0x42])
        for letra in "cba":
            b = self.ler2(ic[:-1] + letra, "bam")
            im = bam_foto.quadro(zlib.decompress(b[12:]) if b[:4] == b"BAMC" else b, 0)
            self.por(f"{k}{letra}.bam", iwd2_ui.gravar_bam([[im]] if letra == "a" else [[im], [im]]))
        return k + "c", k + "b", k + "a"

    def estado(self, iwd):
        """linha nova na STATDESC, com o icone da magia em 13 x 13"""
        import bam_foto  # noqa: PLC0415
        import iwd2_ui  # noqa: PLC0415
        from PIL import Image  # noqa: PLC0415
        if iwd not in self.estados:
            n = len([x for x in self.txt("statdesc").splitlines()[3:] if x.split()]) + len(self.estados)
            ic = self.icones(iwd)[0]
            im = bam_foto.quadro(self.arq[ic + ".bam"], 0).resize((13, 13), Image.LANCZOS)
            im.putalpha(im.getchannel("A").point(lambda v: 255 if v > 127 else 0))
            nome = "uvme" + iwd[2] + iwd[4:]
            self.por(nome + ".bam", iwd2_ui.gravar_bam([[(im, 0, 13)]]))
            self.dados.append(f"LAF uvm_estado INT_VAR espera = {n} STR_VAR texto = ~{ESTADO[iwd]}~ bam = ~{nome.upper()}~ END")
            self.estados[iwd] = n
        return self.estados[iwd]

    # ---- magias
    def magias(self):
        ids, usados = self.l.ler("spell", "ids").decode("latin-1"), set(self.l.nomes("spl"))
        if "UVM_" in ids or (self.jogo / "override/uvmdog.cre").exists():
            raise ValueError("o componente 975 ja esta instalado: tirar antes de gerar")
        self.estados, prox, recebe = {}, {}, []
        anim = collections.defaultdict(collections.Counter)
        for n in usados:
            if re.fullmatch(r"sp(wi[1-9]|pr[1-7])[0-4]\d", n):
                d = self.l.ler(n, "spl")
                if d[:4] == b"SPL ":
                    anim[(d[0x1C], d[0x25])][(struct.unpack_from("<I", d, 0x1E)[0], struct.unpack_from("<H", d, 0x22)[0])] += 1
        for m in mn.M:
            o = self.ler2(m["iwd"], "spl")
            h = struct.unpack_from("<I", o, 0x64)[0]
            escola, alc, vel = o[0x25], struct.unpack_from("<H", o, h + 0xE)[0], struct.unpack_from("<H", o, h + 0x12)[0]
            livro = self.icones(m["iwd"])
            for tipo, nivel, quem in m["onde"]:
                faixa = range(60, 100) if quem in ("-", "+") else range(1, 51)
                chave = (tipo, nivel, faixa.start)
                if chave not in prox:
                    prox[chave] = iter(livres(usados, ids, tipo, nivel, faixa))
                num = next(prox[chave], None)
                if num is None:
                    raise ValueError(f"sem numero livre para {m['pt']} ({'mago' if tipo == 1 else 'divina'} {nivel})")
                eu = f"{'spwi' if tipo == 1 else 'sppr'}{nivel}{num:02d}"
                proibe, an = anim[(tipo, escola)].most_common(1)[0][0]
                if tipo == 2:
                    proibe = {"C": 1 << 31, "D": 1 << 30}.get(quem, 0)
                proj = self.projetil.get(m["proj"], m["proj"])
                if m["clona"]:
                    b = self.clone(m, eu, proj, nivel, livro[0], tipo, proibe)
                    vel = struct.unpack_from("<H", b, 0x72 + 0x12)[0]
                else:
                    formas, exemplo = [], []
                    for n in m["niveis"]:
                        exemplo = [dict(x, p2=self.estado(m["iwd"])) if x["op"] == 142 and m["iwd"] in ESTADO else
                                   dict(x, res=nome_cre(x["res"]), p2=5 if x["res"] in LEGIAO else 0) if x["op"] == 67 else x for x in m["f"](n)]
                        formas.append((n, m["alvo"], alc, min(vel, 9), proj, [efeito(x, nivel, eu) for x in exemplo]))
                    b = spl(tipo, escola, nivel, livro[0], formas, 0x600 if m["hostil"] else 0, an, proibe, segundo_tipo(m, exemplo))
                self.por(eu + ".spl", b)
                self.fala(eu + ".spl", [("NAME1", m["pt"]), ("UNIDENTIFIED_DESC", descricao(m, escola, nivel, vel))])
                marca = f"UVM_{m['iwd'].upper()}_{'A' if tipo == 1 else 'D'}{nivel}"
                self.dados.append(f"APPEND ~spell.ids~ ~{(2000 if tipo == 1 else 1000) + 100 * nivel + num} {marca}~ UNLESS ~{marca}~")
                self.feitas.append({"iwd": m["iwd"], "pt": m["pt"], "spl": eu, "tipo": tipo, "nivel": nivel, "quem": quem})
                if quem == "+":
                    recebe.append(eu)
                if tipo == 1:
                    self.feitas[-1]["perg"] = self.pergaminho(m, eu, escola, nivel, livro[2], b, descricao(m, escola, nivel, vel))
        self.consertadas()
        self.por("uvmmon7.spl", spl(4, 2, 1, "", [(1, 5, 1, 0, 1, [efeito(mn.e(171, res=x, alvo=mn.EU, resiste=2), 0, "uvmmon7") for x in recebe])]))
        tabs = {"clabpr01"} | {x.split()[5].lower() for x in self.txt("kitlist").splitlines()[3:] if len(x.split()) > 8 and x.split()[8] == "3"}
        self.dados.append("ACTION_FOR_EACH tabela IN " + " ".join(f"~{x}~" for x in sorted(tabs) if self.l.ler(x, "2da")) + " BEGIN LAF uvm_clab STR_VAR tabela poder = ~AP_UVMMON7~ END END")

    def consertadas(self):
        for nome, (no_alvo, mais) in mn.CONSERTADAS.items():
            self.por(nome + ".spl", consertada(self.ler1(nome, "spl"), no_alvo, [efeito(x, 3, nome) for x in mais]))

    def clone(self, m, eu, proj, nivel, icone, tipo, proibe):
        de, tira, *mais = m["clona"]
        d = bytearray(self.ler1(de, "spl"))
        ho, hn, eo, gi, gn = struct.unpack_from("<IHIHH", d, 0x64)
        formas = []
        for h in range(hn):
            b = ho + 40 * h
            alc, minimo, vel = struct.unpack_from("<HHH", d, b + 0xE)
            q, i = struct.unpack_from("<HH", d, b + 0x1E)
            efs = []
            for k in range(i, i + q):
                e = bytearray(d[eo + 48 * k:eo + 48 * k + 48])
                if struct.unpack_from("<H", e)[0] in tira:
                    continue
                if res(e[0x14:0x1C]) == de:
                    e[0x14:0x1C] = eu.encode().ljust(8, b"\0")
                if m["alvo"] == 1:  # o Casco do iwd2_eet blindava quem lanca e so prendia o aliado
                    e[2] = 2
                efs.append(bytes(e))
            efs += [efeito(x, nivel, eu) for y in mais for x in y]
            formas.append((minimo, m["alvo"], alc, vel, proj, imunidade_no_fim(efs)))
        return spl(tipo, d[0x25], nivel, icone, formas, 0, struct.unpack_from("<H", d, 0x22)[0], proibe, d[0x27])

    # ---- pergaminhos
    def _levantar_pergaminhos(self):
        self.perg, self.vende = [], collections.defaultdict(set)
        nivel_de = {}
        for n in self.l.nomes("itm"):
            d = self.l.ler(n, "itm")
            if len(d) < 0x72 or struct.unpack_from("<H", d, 0x1C)[0] != 11:
                continue
            o, q, fx = struct.unpack_from("<IHI", d, 0x64)
            ens = [res(d[p + 0x14:p + 0x1C]) for p in range(fx, len(d) - 47, 48) if struct.unpack_from("<H", d, p)[0] == 147]
            if q != 2 or len(d) != fx + 96 or len(ens) != 1 or not re.fullmatch(r"spwi[1-9]\d\d", ens[0]):
                continue
            s = self.l.ler(ens[0], "spl")
            nivel_de[n] = int(ens[0][4])
            if len(s) > 0x9A:
                self.perg.append((n, d, s[0x25], int(ens[0][4]), s[0x72 + 0xC]))
        for n in self.l.nomes("sto"):
            d = self.l.ler(n, "sto")
            if d[:8] == b"STORV1.0":
                tipo, _, itens = ler_sto(d)
                if tipo != 5:
                    for i, _, _ in itens:
                        if i in nivel_de:
                            self.vende[nivel_de[i]].add(n)

    def pergaminho(self, m, eu, escola, nivel, icone, s, texto):
        if not hasattr(self, "perg"):
            self._levantar_pergaminhos()
        alvo, alc = s[0x72 + 0xC], struct.unpack_from("<H", s, 0x72 + 0xE)[0]
        proj = struct.unpack_from("<H", s, 0x72 + 0x26)[0]
        ordem = lambda x: (not x[0].startswith("scrl"), abs(x[3] - nivel), x[0])  # noqa: E731
        d = bytearray(min((x for x in self.perg if x[4] == alvo and x[0].startswith("scrl")), key=ordem)[1])
        uso = min((x for x in self.perg if x[2] == escola), key=ordem)[1]
        d[0x1E:0x22] = uso[0x1E:0x22]
        for o in (0x29, 0x2B, 0x2D, 0x2F):
            d[o] = uso[o]
        struct.pack_into("<I", d, 0x34, PRECO[nivel])
        d[0x3A:0x42] = icone.encode().ljust(8, b"\0")
        o, q, fx = struct.unpack_from("<IHI", d, 0x64)
        for k in range(q):
            d[o + 56 * k + 4:o + 56 * k + 12] = icone.encode().ljust(8, b"\0")
        d[o + 0xC] = alvo
        struct.pack_into("<H", d, o + 0xE, alc)
        for p in range(fx, len(d), 48):
            op = struct.unpack_from("<H", d, p)[0]
            if op not in (146, 147, 148):
                raise ValueError(f"molde de pergaminho com efeito {op}")
            d[p + 0x14:p + 0x1C] = eu.encode().ljust(8, b"\0")
        nome = "uvm" + "s" + eu[4:]
        self.por(nome + ".itm", bytes(d))
        self.fala(nome + ".itm", [("NAME2", m["pt"]), ("UNIDENTIFIED_DESC", texto), ("DESC", texto)])
        return nome

    def lojas(self):
        por = collections.defaultdict(list)
        for f in self.feitas:
            if "perg" in f:
                for s in self.vende[f["nivel"]]:
                    por[s].append(f["perg"])
        for s, ps in sorted(por.items()):
            self.dados.append(f"COPY_EXISTING ~{s}.sto~ ~override~\n  PATCH_FOR_EACH item IN " + " ".join(f"~{x}~" for x in sorted(ps))
                              + " BEGIN LPF uv_vender INT_VAR lote = 1 estoque = 1 STR_VAR item END END")
        return len(por)

    def gravar(self):
        if self.saida.exists():
            shutil.rmtree(self.saida)
        (self.saida / "copiar").mkdir(parents=True)
        for n, d in self.arq.items():
            (self.saida / "copiar" / n).write_bytes(d)
        (self.saida / "magias_dados.tpa").write_text("\n".join(self.dados) + "\n", encoding="utf-8")
        (self.saida / "feitas.json").write_text(json.dumps(self.feitas, ensure_ascii=False, indent=0), encoding="utf-8")


def usadas():
    out = ["vpr"]
    for m in mn.M:
        for n in m["niveis"] if m["f"] else ():
            out += [x["res"] for x in m["f"](n) if x["op"] == 67 and x["res"] not in out]
    return list(dict.fromkeys(out))


def conferir(jogo):
    """[erro] do que o 975 devia ter deixado na instalacao: todo recurso citado existe, todo texto esta la, cada pergaminho ensina e tem loja"""
    l, erros = Leitor(jogo), []
    fs = json.loads((jogo / "univo_eet/magias_iwd2/feitas.json").read_text(encoding="utf-8"))
    tem = {(n, t) for n, t in l.jogo.recursos}
    ext = {67: "cre", 111: "itm", 177: "eff", 272: "eff", 171: "spl", 326: "spl", 333: "spl", 147: "spl", 148: "spl", 146: "spl", 232: "spl"}
    existe = lambda n, x: f"{n}.{x}" in l.over or (n, TIPOS.get(x)) in tem  # noqa: E731
    vendido = {i for n in l.nomes("sto") if (d := l.ler(n, "sto"))[:8] == b"STORV1.0" for i, _, _ in ler_sto(d)[2]}
    alvos = [f["spl"] + ".spl" for f in fs] + [p.name for p in (jogo / "univo_eet/magias_iwd2/copiar").iterdir()]
    for a in dict.fromkeys(alvos):
        n, x = a.rsplit(".", 1)
        d = l.ler(n, x)
        if not d:
            erros.append(f"{a}: nao instalado")
            continue
        if x in ("spl", "itm"):
            ho, hn, eo = struct.unpack_from("<IHI", d, 0x64)
            for p in range(eo, len(d) - 47, 48):
                op, r = struct.unpack_from("<H", d, p)[0], res(d[p + 0x14:p + 0x1C])
                if op in ext and not existe(r, ext[op]):
                    erros.append(f"{a}: efeito {op} cita {r}.{ext[op]}, que nao existe")
                if op == 215 and not (existe(r, "vvc") or existe(r, "bam")):
                    erros.append(f"{a}: brilho {r} nao existe")
        if x == "cre":
            c = c2.ler(d)
            erros += [f"{a}: item {i} nao existe" for i in c["itens"] if not existe(i, "itm")] + [f"{a}: script {s} nao existe" for s in c["scripts"] if s and not existe(s, "bcs")]
            if not l.txt(c["nome"]):
                erros.append(f"{a}: sem nome")
        if x == "eff" and struct.unpack_from("<I", d, 0x10)[0] in (232, 67):
            op = struct.unpack_from("<I", d, 0x10)[0]
            if not existe(res(d[0x30:0x38]), ext[op]):
                erros.append(f"{a}: cita {res(d[0x30:0x38])}, que nao existe")
    for f in fs:
        d = l.ler(f["spl"], "spl")
        if d and (l.txt(struct.unpack_from("<i", d, 8)[0]) != f["pt"] or f["pt"] not in l.txt(struct.unpack_from("<i", d, 0x50)[0])):
            erros.append(f"{f['spl']}: nome ou descricao errados")
        if f["tipo"] == 1 and f["perg"] not in vendido:
            erros.append(f"{f['perg']} ({f['pt']}): sem loja")
    return fs, erros


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--iwd2", type=Path, default=m2.PROJETO / "Icewind Dale 2")
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    if a.conferir:
        fs, erros = conferir(a.jogo)
        print(f"{len(fs)} arquivos de {len({f['iwd'] for f in fs})} magias; erros: {len(erros)}", *erros[:40], sep="\n  ")
        return int(bool(erros))
    try:
        g = Gerador(a.jogo, a.iwd2)
        g.criaturas(usadas())
        g.pecas()
        g.magias()
        lojas = g.lojas()
    except ValueError as e:
        print("nada gravado:", e)
        return 2
    g.gravar()
    print(f"{len(g.feitas)} arquivos de {len({f['iwd'] for f in g.feitas})} magias, {sum(n.endswith('.cre') for n in g.arq)} criaturas, {sum(n.endswith('.itm') for n in g.arq)} itens, "
          f"{len(g.estados)} estados, {lojas} lojas, em {g.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
