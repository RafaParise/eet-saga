#!/usr/bin/env python3
"""medir_arma_vigiada.py - P342 (EET): uma arma pode dar um bonus que depende de quem a segura? Numa COPIA _prova-*. (univo-core, 29/12/2026)

A arma leva, ao vestir, um 272 que a cada volta lanca um feitico; ele pergunta pela ficha (326 com a SPLPROT) e so entao da o bonus, por pouco tempo.
  forca  dardo com a marca 0x8 (a Forca so no acerto) e, no dano, no maximo +3 (o dado do dardo), pelo 286, que entra no dano que sai do alvo (conferido no registro). Le a cada segundo o bonus de dano a distancia (MISSILE_DAMAGE_BONUS)
         e a Forca, e de cada golpe a conta que o motor escreve ("Extra Feedback"). No meio da luta um troca de arma e outro perde o cinto de Forca.
  funda  +1/2 ataque so para quem tem 2 pontos ou mais em funda, de dois jeitos: "fica em 1 1/2" (modo 1, valor 7) e soma (modo 0, valor 6).
  juntas o arco da EET (componente 2270: 2 ataques com 1 1/2 para guerreiros, 3 com 2 1/2) e a funda vigiada, com pressa, com +1 ataque e na mao de quem nao e guerreiro.
  leva8a, leva8b, arco3  so na copia com o componente 2270 (leva 8): os arcos de verdade nos niveis 1, 7 e 13, a besta com pressa, e onde o motor para.
  peso   26 pessoas (6 da equipe e 20 inimigos) com o dardo comum e com o vigiado de volta curta, revezando: quanto processador o jogo gasta por segundo, e quantos quadros faz.
Volta longa = a cada 6 s, dura 7; curta = a cada 1 s, dura 2.
Uso: ~/.cache/eet-vaga.sh python3 medir_arma_vigiada.py COPIA DESTINO [forca|funda|juntas|arco3|leva8a|leva8b|peso] [--so-comparar]      Saida 0 = tudo medido; 2 = falta medida
"""
import argparse
import bisect
import json
import os
import re
import struct
import sys
import threading
from pathlib import Path

import medir_ataques_arco as m
import provar_poderes_lancados as t
from provar_chamados import criaturas, fases as cena_de, salva

NOMES = (1079, 1080, 6309, 6627, 6629, 8765, 9410, 12837, 12839, 15977, 25153, 25173)  # nome na tela de cada um, para separar os golpes no registro
VOLTAS = {"longa": (6, 7), "curta": (1, 2)}  # (a cada, dura)
DARDO, FUNDA, BALA, VIROTE = "DART01", "SLNG01", "BULL01", "BOLT01"
CINTO = "BELT06"  # Forca 19
# (o que e, arma, Forca, Forca excepcional, o que acontece no meio da luta, dano a distancia certo antes, e depois). A marca 0x1 da a Forca toda no dano, fora do 286
FORCA = (("dardo de hoje", DARDO, 19, 0, "", 0, 0), ("so a marca 0x8", "UVDAR0", 19, 0, "", 0, 0), ("longa", "UVDARL", 10, 0, "", 0, 0), ("longa", "UVDARL", 16, 0, "", 1, 1), ("longa", "UVDARL", 18, 0, "", 2, 2),
         ("longa", "UVDARL", 18, 50, "", 3, 3), ("longa", "UVDARL", 25, 0, "", 3, 3), ("curta", "UVDARC", 19, 0, "troca", 3, 0), ("longa", "UVDARL", 19, 0, "troca", 3, 0),
         ("longa, cinto", "UVDARL", 10, 0, "cinto", 3, 0), ("curta, cinto", "UVDARC", 10, 0, "cinto", 3, 0), ("arco, longa", "UVARCL", 19, 0, "", 3, 3))
# (o que e, arma, nivel, pontos, a mais, ataques certos com a funda). A wspatck da ao guerreiro com 2 pontos +1/2, +1 no 7 e +3/2 no 13
FUNDAS = (("funda de hoje", FUNDA, 1, 1, "", 1), ("funda de hoje", FUNDA, 1, 2, "", 1.5), ("funda de hoje", FUNDA, 13, 2, "", 2.5), ("fica em 1 1/2", "UVFUNF", 1, 1, "", 1), ("fica em 1 1/2", "UVFUNF", 1, 2, "", 2),
          ("fica em 1 1/2", "UVFUNF", 7, 2, "", 2.5), ("fica em 1 1/2", "UVFUNF", 13, 2, "", 3), ("fica em 1 1/2", "UVFUNF", 13, 2, "+1 ataque", 4), ("fica em 1 1/2, longa", "UVFUNL", 1, 2, "", 2),
          ("soma 1/2", "UVFUNS", 1, 2, "", 2), ("soma 1/2", "UVFUNS", 13, 2, "", 3), ("soma 1/2", "UVFUNS", 13, 2, "+1 ataque", 4))
# (o que e, arma, nivel, pontos, a mais, classe, ataques por rodada certos, contados na municao: com pressa a ficha mostra outro numero). None = so medir
JUNTAS = (("arco de 2", "UVARCP", 13, 2, "", "", 3), ("arco de 2", "UVARCP", 13, 2, "pressa", "", 4), ("arco de 2", "UVARCP", 13, 2, "pressa maior", "", 6),
          ("arco de 3", "UVARCT", 13, 2, "", "", 4), ("arco de 3", "UVARCT", 13, 2, "pressa", "", 5), ("arco de 3", "UVARCT", 13, 2, "+1 ataque", "", 5),
          ("funda de hoje", FUNDA, 13, 2, "pressa", "", 3), ("funda vigiada", "UVFUNF", 13, 2, "pressa", "", 4), ("funda vigiada", "UVFUNF", 13, 2, "pressa maior", "", 6),
          ("funda vigiada", "UVFUNF", 13, 1, "", "ladrao", 1), ("funda vigiada", "UVFUNF", 13, 1, "", "clerigo", 1), ("funda vigiada", "UVFUNF", 13, 2, "", "clerigo", 1.5), ("funda vigiada", "UVFUNF", 13, 2, "", "guerreiro-ladrao", 3))
ARCO3 = (*(("bow14, arco de 3", "BOW14", n, k, mais, classe, certo) for n, k, mais, classe, certo in (
    (1, 1, "", "", 2.5), (13, 5, "", "", None), (13, 2, "pressa", "", 5), (13, 2, "pressa maior", "", 8), (13, 2, "+1 ataque", "", 5), (13, 2, "fica em 5", "", 5), (13, 1, "", "ladrao", 3), (13, 2, "", "patrulheiro", 4))),
    ("besta comum", "XBOW01", 13, 2, "", "", 2.5), ("besta comum", "XBOW01", 13, 2, "pressa", "", 3))
A2, A3, B2 = (2, 2.5, 3), (3, 3.5, 4), (2.5, 3, 3.5)  # niveis 1, 7 e 13 com 2 pontos: arco de 2, arco de 3 e besta de 2 (a besta nao leva o desconto do arco)
LEVA8 = {x: tuple((que, arma, n, 2, "", "", certo) for que, arma, z in armas for n, certo in zip((1, 7, 13), z)) for x, armas in {
    "leva8a": (("arco longo", "BOW01", A2), ("Arco Curto de Gesen", "BOW14", A3), ("ulbow4a", "ULBOW4A", A3)),
    "leva8b": (("Arco Longo Martelo", "ULBOW5A", A3), ("besta de repeticao", "UVJ243", B2), ("arco que atirava 1 vez", "Z0BOWCAG", A2))}.items()}
CLASSE = {**m.CLASSE, "clerigo": 3, "": 2}
GENTE, BLOCO, REVEZA = 26, 7000, ("comum", "vigiado") * 3
LEITURAS, SEGUNDO = 10, 1000  # depois da troca, uma leitura por segundo
LUTA = 3
P_FUNDA, P_DARDO = 107, 106
MEIO = -20  # o que se soma ao numero lido, para nunca ser 0 (0 = o roteiro nao leu)


def efeito(op, p1=0, p2=0, res="", modo=1, dur=0, alvo=2):
    return struct.pack("<HBBiiBBIBB8s", op, alvo, 0, p1, p2, modo, 0, dur, 100, 0, res.encode()) + bytes(20)


def ao_vestir(b, *efs, marca=None):
    """o item com estes efeitos de vestir a mais, no fim; marca = o que fica na habilidade (0x26) no lugar de 0x1, 0x4 e 0x8"""
    b = bytearray(b)
    ha, fo, fi, n = (*struct.unpack_from("<I", b, 0x64), *struct.unpack_from("<IHH", b, 0x6A))
    if fo + 48 * (fi + n) != len(b):
        raise ValueError("os efeitos de vestir nao sao os ultimos do arquivo")
    struct.pack_into("<H", b, 0x70, n + len(efs))
    if marca is not None:
        z, = struct.unpack_from("<I", b, ha + 0x26)
        struct.pack_into("<I", b, ha + 0x26, z & ~0xD | marca)
    return bytes(b) + b"".join(efs)


def condicoes(tabela):
    """(splprot com tres linhas a mais, {nome: linha}); -1 = o valor vem do 326. 4 = maior ou igual"""
    linhas = tabela.rstrip().splitlines()
    n = len(linhas) - 3
    novas = (("FORCA", 36), ("EXCEPCIONAL", 37), ("FUNDA", P_FUNDA))
    return "\n".join([*linhas, *(f"UV_{a} {s} -1 4" for a, s in novas)]) + "\n", {a: n + i for i, (a, _) in enumerate(novas)}


def arquivos(ler, eff, magia):
    """{arquivo: bytes}; eff e magia = os construtores da provar_talentos"""
    tabela, linha = condicoes(ler("splprot", "2da").decode("latin1"))
    out = {"splprot.2da": tabela.encode("latin1"), "uvdar0.itm": ao_vestir(ler(DARDO.lower(), "itm"), marca=8)}

    def feitico(nome, *efs):
        b = magia([])
        b = bytearray(b)
        struct.pack_into("<H", b, 0x72 + 0x1E, len(efs))
        out[nome.lower() + ".spl"] = bytes(b) + b"".join(efs)

    def vigia(item, base, letra, volta, *perguntas, marca=None):
        """o item, o .eff que o 272 chama (146 do feitico) e o feitico que pergunta"""
        cada, _ = VOLTAS[volta]
        out[item.lower() + ".itm"] = ao_vestir(ler(base.lower(), "itm"), efeito(272, cada, 3, "UVVIE" + letra, modo=2, alvo=1), marca=marca)
        out[f"uvvie{letra.lower()}.eff"] = eff(146, 0, 1, modo=1, alvo=2, rec="UVVIV" + letra)
        feitico("UVVIV" + letra, *perguntas)

    for letra, volta in (("L", "longa"), ("C", "curta")):
        dura = VOLTAS[volta][1]
        graus = [f"UVVI{k}{letra}" for k in (1, 2, 3)]
        for g in graus:  # cada grau tira so a si mesmo: 18/50 e 19 dao o terceiro uma vez so
            feitico(g, efeito(321, res=g), efeito(286, 1, 0, modo=0, dur=dura))
        pergunta = [efeito(321, res=g) for g in graus] + [efeito(326, 16, linha["FORCA"], graus[0]), efeito(326, 18, linha["FORCA"], graus[1]), efeito(326, 19, linha["FORCA"], graus[2]), efeito(326, 1, linha["EXCEPCIONAL"], graus[2])]
        vigia("UVDAR" + letra, DARDO, letra, volta, *pergunta, marca=8)
    out["uvarcl.itm"] = ao_vestir(ler("bow01", "itm"), efeito(272, VOLTAS["longa"][0], 3, "UVVIEL", modo=2, alvo=1))
    for item, letra, volta, (valor, modo) in (("UVFUNF", "F", "curta", (7, 1)), ("UVFUNL", "G", "longa", (7, 1)), ("UVFUNS", "S", "curta", (6, 0))):
        nome = "UVVI1" + letra
        feitico(nome, efeito(321, res=nome), efeito(1, valor, modo, modo=0, dur=VOLTAS[volta][1]))
        vigia(item, FUNDA, letra, volta, efeito(326, 2, linha["FUNDA"], nome))
    out["uvarcp.itm"], out["uvarcp.eff"] = m.so_guerreiros(ler("bow01", "itm"), 7)
    b, e = m.so_guerreiros(m.arco(ler("bow01", "itm"), 3), 8)  # o arco de 3 da EET: igual, com 2 1/2 e o .eff proprio
    out["uvarct.itm"], out["uvarct.eff"] = b.replace(b"UVARCP", b"UVARCT"), e
    return out


def roteiro():
    def le(letra, stat, valores):
        return "".join(f"""IF
  !Global("UVN{letra}XX","GLOBAL",{x - MEIO})
  CheckStat(Myself,{x},{stat})
THEN
  RESPONSE #100
    SetGlobal("UVN{letra}XX","GLOBAL",{x - MEIO})
    Continue()
END
""" for x in valores)
    return le("A", "NUMBEROFATTACKS", range(11)) + le("B", "MISSILE_DAMAGE_BONUS", range(-8, 16)) + le("F", "STR", range(3, 26))


def com_pilha(f, qual, quantos):
    b = bytearray(f)
    o, n = struct.unpack_from("<II", b, 0x2BC)
    for z in range(o, o + 20 * n, 20):
        if b[z:z + 8].split(b"\0")[0] == qual.encode():
            struct.pack_into("<H", b, z + 10, quantos)
    return bytes(b)


def fases(E, cria, casos, nome):
    n = len(casos)
    junto = lambda xs, ms=100: [(ms, " ".join(E(x) for x in xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    le = lambda k, ms=100: [(ms, "".join(f"uvLog('le{g} {k} '" + "".join(f"..Infinity_GetScriptVarInt('UVN{g}{i:02}')..' '" for i in range(n)) + "..'.') " for g in "ABF"))]  # noqa: E731
    guarda = lambda k: [(z, x or E("SaveGame(1)")) for z, x in salva(k)]  # noqa: E731
    todos = lambda acao: junto([f'ActionOverride("uvza{i:02}",{acao})' for i in range(n)])  # noqa: E731
    luta = [f'ActionOverride("uvza{i:02}",Attack("uvzc{i:02}"))' for i in range(n)]
    seguidas = lambda de: [y for k in range(LEITURAS) for y in le(de + k, SEGUNDO)]  # noqa: E731
    muda = [f'ActionOverride("uvza{i:02}",{a})' for i in range(n) for a in (("ClearActions(Myself)", "SelectWeaponAbility(SLOT_WEAPON1,0)") if nome == "funda" or casos[i][4] == "troca" else (f'DestroyItem("{CINTO}")',) if casos[i][4] == "cinto" else ())]
    volta = [f'ActionOverride("uvza{i:02}",SelectWeaponAbility(SLOT_WEAPON0,0))' for i in range(n) if nome == "funda" or casos[i][4] == "troca"]
    *antes, fim = cena_de(E, cria, [])
    return [*antes, *todos("SelectWeaponAbility(SLOT_WEAPON0,0)"), (9000, "uvLog('armados')"), *le(0), *junto(luta), (7000, "uvLog('atiram')"), *guarda(1), *((16000, f"uvLog('espera{k}.')") for k in range(LUTA)), *guarda(2), *le(1), (1000, "uvLog('ultima')"), *le(2),
            *junto(muda), (100, "uvLog('mudou')"), *seguidas(10), *junto(volta), *seguidas(30), fim]


def fases_juntas(E, cria, casos):
    """so a luta e as leituras: a troca de arma ja esta medida na cena funda"""
    fs = fases(E, cria, casos, "forca")
    fim = next(i for i, (_, x) in enumerate(fs) if "uvLog('mudou')" in x)
    return [*fs[:fim + 1], fs[-1]]


CONTA = """
uvQuadros, uvRelogio = 0, uvTick
function uvTick() uvQuadros = uvQuadros + 1 return uvRelogio() end
function uvPeso(que) uvLog('peso ' .. que .. ' ' .. Infinity_GetClockTicks() .. ' ' .. uvQuadros .. '.') end
"""


def fases_peso(E, cria):
    """todos parados, revezando a arma: so a vigia muda de um bloco para o outro"""
    junto = lambda xs, ms=100: [(ms, " ".join(E(x) for x in xs[i:i + 13])) for i in range(0, len(xs), 13)]  # noqa: E731
    *antes, fim = cena_de(E, cria, [])
    for k, que in enumerate(REVEZA):
        antes += junto([f'ActionOverride("uvza{i:02}",SelectWeaponAbility(SLOT_WEAPON{int(que == "vigiado")},0))' for i in range(GENTE)]) + [(5000, "uvLog('trocou')")]  # a sobra da volta curta some em ate 4 s
        antes += [(BLOCO, f"uvPeso('{k} {que} a')"), (100, f"uvPeso('{k} {que} z')")]
    return [*antes, *(y for k in (1, 2) for y in ((1500, E("SaveGame(1)")), (2300, f"uvLog('salvo{k}.')"))), fim]  # dois saves: a vigia pisca?


def espiar(copia, para, out):
    """anota [(segundos desde que o jogo abriu, segundos de processador)] a cada 0,2 s: o Lua do jogo nao tem os.clock (29/12)"""
    tique = os.sysconf("SC_CLK_TCK")
    while not para.wait(.2):
        for q in Path("/proc").glob("[0-9]*"):
            try:
                if (q / "comm").read_text().startswith("BaldursGate") and (q / "cwd").resolve() == copia:
                    c = (q / "stat").read_text().rsplit(")", 1)[1].split()
                    out.append((float(Path("/proc/uptime").read_text().split()[0]) - int(c[19]) / tique, (int(c[11]) + int(c[12])) / tique))
            except (OSError, IndexError):
                continue


def gasto(amostras, quando):
    """o processador gasto ate `quando` (segundos), entre as duas amostras vizinhas"""
    i = bisect.bisect(amostras, [quando])
    if not 0 < i < len(amostras):
        return None
    (a, x), (b, y) = amostras[i - 1], amostras[i]
    return x + (y - x) * (quando - a) / (b - a) if b > a else x


def pesos(linhas, amostras):
    """[(bloco, segundos de processador por segundo, quadros por segundo)]"""
    por = {}
    for x in linhas:
        if z := re.match(r"peso (\d+) (\w+) ([az]) (\d+) (\d+)\.$", x):
            seg = int(z[4]) / 1000
            if (cpu := gasto(amostras, seg)) is not None:
                por.setdefault((int(z[1]), z[2]), {})[z[3]] = (cpu, seg, int(z[5]))
    out = []
    for (_, que), v in sorted(por.items()):
        if len(v) == 2 and v["z"][1] > v["a"][1]:
            cpu, seg, qua = (b - a for a, b in zip(v["a"], v["z"]))
            out.append((que, cpu / seg, qua / seg))
    return out


def relata_peso(ps, vigiados):
    """(linhas, falta): vigiados = quantos tem o bonus na ficha do save"""
    if len(ps) != len(REVEZA) or vigiados < GENTE - 1:
        return [f"SEM MEDIDA: {len(ps)} blocos de {len(REVEZA)}, {vigiados} de {GENTE} com a vigia na ficha"], 1
    c, v = ([x for q, *x in ps if q == que] for que in ("comum", "vigiado"))
    media = lambda xs, k: sum(x[k] for x in xs) / len(xs)  # noqa: E731
    return [f"{q:8} processador {100 * a:.1f}% de um nucleo, {b:.1f} quadros por segundo" for q, a, b in ps] + [
        f"medido: {GENTE} pessoas; a vigia custa {100 * (media(v, 0) - media(c, 0)):+.1f} pontos de um nucleo ({100 * media(c, 0):.1f}% para {100 * media(v, 0):.1f}%), quadros {media(c, 1):.1f} para {media(v, 1):.1f}; "
        f"o comum sozinho variou {100 * (max(x[0] for x in c) - min(x[0] for x in c)):.1f}"], 0


def leituras(linhas, n):
    """{leitura: {letra: [valor de cada um, ou None]}}"""
    out = {}
    for x in linhas:
        if z := re.match(r"le([ABF]) (\d+) (.*?) ?\.$", x):
            v = [int(float(y)) for y in z[3].split()]
            if len(v) == n:
                out.setdefault(int(z[2]), {})[z[1]] = [y + MEIO if y else None for y in v]
    return out


def golpes(log, quem):
    """{nome: [{parte: valor} da conta do dano]} de quem esta em `quem`, ate a hora da mudanca"""
    out = {}
    for x in log.split("UVREF mudou")[0].splitlines():
        if z := re.search(r"UVREF REG (.*)", x):
            for y in re.sub(r"\^0x[0-9A-Fa-f]{8}|\^-", "", z[1]).split("//"):
                nome, _, resto = y.strip().partition(": ")
                if nome in quem and resto.startswith("Roll:") and "DamageMod" in resto:
                    out.setdefault(nome, []).append({k.strip(): int(v) for k, v in re.findall(r"([A-Z][A-Za-z ]*?) ?:?([+-]?\d+)", resto)})
    return out


def quando(por, letra, i, de, certo):
    """em quantos segundos o numero ficou no certo e nao saiu mais; None = nao ficou"""
    v = [por.get(k, {}).get(letra, {i: None})[i] for k in range(de, de + LEITURAS)]
    if v[-1] != certo:
        return None
    k = LEITURAS
    while k and v[k - 1] == certo:
        k -= 1
    return k + 1


def nome_na_tela(copia, i):
    b = (copia / "lang/pt_BR/dialog.tlk").read_bytes()
    o, = struct.unpack_from("<I", b, 14)
    a, n = struct.unpack_from("<II", b, 18 + 26 * i + 18)
    return b[o + a:o + a + n].decode("utf-8")


CASOS = {"forca": FORCA, "funda": FUNDAS, "juntas": JUNTAS, "arco3": ARCO3, **LEVA8, "peso": ()}
PRONTAS = ("juntas", "arco3", *LEVA8)  # so a luta: conta a municao


def municao(arma):
    return VIROTE if arma in ("UVJ243", "XBOW01") else m.FLECHA if "ARC" in arma or "BOW" in arma else BALA


def pessoas(d, l, nome, bcs):
    """(arquivos, [(quem, lugar)])"""
    arq, cria, molde = {}, [], d.mm.alvo(l, "a")
    if nome == "peso":
        f = d.pt.bicho(molde, "uvza00", [], ficha={**d.FICHA, 0x234: 13, 0x238: 19, 0x272: 1, 0x273: 2}, itens=[(d.pt.ARMA1, DARDO), (d.pt.ARMA2, "UVDARC")])
        for i in range(GENTE):
            x, y = m.LUGARES[i % 13]
            b = bytearray(f)
            b[0x280:0x2A0] = f"uvza{i:02}".encode().ljust(32, b"\0")
            arq[f"uvza{i:02}.cre"] = bytes(b)
            cria.append((f"uvza{i:02}", (x, y + 45 * (i // 13))))
        return arq, cria
    for i, c in enumerate(CASOS[nome]):
        x, y = m.LUGARES[i]
        ficha = {**d.FICHA, 0x234: 1, 0x235: 0, 0x236: 0, 0x271: 1, 0x272: 1, 0x273: 2, 0x275: 1}
        if nome == "forca":
            _, arma, forca, extra, meio, *_ = c
            ficha |= {0x238: forca, 0x239: extra}
            efs = [(54, 40, 0), (233, 2, P_DARDO), (233, 2, m.P_ARCO)]
            itens = [(d.pt.ARMA1, arma), (d.pt.ARMA2, m.ESPADA)] + ([(7, CINTO)] if meio == "cinto" else []) + ([(z, m.FLECHA) for z in m.ALJAVAS] if arma == "UVARCL" else [])
            tiro = m.FLECHA if arma == "UVARCL" else arma
        else:
            _, arma, nivel, pontos, mais, *resto = c
            classe = resto[0] if nome in PRONTAS else ""
            tiro = municao(arma)
            ficha |= {0x234: nivel, 0x235: nivel if CLASSE[classe] in (9, 13, 18) else 0, 0x238: 10, 0x239: 0, 0x273: CLASSE[classe]}
            efs, itens = [*((233, pontos, k) for k in (P_FUNDA, m.P_ARCO, 105, 103)), *m.MAIS[mais]], [(d.pt.ARMA1, arma), (d.pt.ARMA2, m.ESPADA), *((z, tiro) for z in m.ALJAVAS)]
        f = bytearray(com_pilha(d.pt.bicho(molde, f"uvza{i:02}", efs, ficha=ficha, itens=itens), tiro, m.PILHA))
        f[0x248:0x250] = f"UVNA{i:02}".encode().ljust(8, b"\0")
        struct.pack_into("<II", f, 8, *[NOMES[i % len(NOMES)]] * 2)
        arq |= {f"uvza{i:02}.cre": bytes(f), f"uvzc{i:02}.cre": d.pt.bicho(molde, f"uvzc{i:02}", d.pt.IMORTAL)}
        b = bcs
        for g in "ABF":
            b = b.replace(f"UVN{g}XX".encode(), f"UVN{g}{i:02}".encode())
        arq[f"uvna{i:02}.bcs"] = b
        cria += [(f"uvza{i:02}", (x, y)), (f"uvzc{i:02}", (x, y + 45))]
    return arq, cria


def relata_forca(por, log, copia):
    """(linhas, faltas, erros)"""
    out, falta, erro = [], 0, 0
    vistos = golpes(log, {nome_na_tela(copia, NOMES[i]) for i in range(len(FORCA))})
    for i, (que, _, forca, extra, meio, antes, depois) in enumerate(FORCA):
        b, f = ([por.get(k, {}).get(g, {i: None})[i] for k in (0, 1, 2)] for g in "BF")
        g = vistos.get(nome_na_tela(copia, NOMES[i]), [])
        seg = quando(por, "B", i, 10, depois) if meio else 0
        volta = quando(por, "B", i, 30, antes) if meio == "troca" else 0
        sem = None in b or len(g) < 5 or seg is None or volta is None
        certo = set(b) == {antes} and all(x.get("Missile") == antes for x in g)
        falta, erro = falta + sem, erro + (not certo and not sem)
        out.append(f"{'SEM MEDIDA' if sem else 'certo     ' if certo else 'DIFERENTE '} {que}, Forca {forca}{'/' + str(extra) if extra else ''}: bonus lido {b} (certo {antes}), Forca lida {f}; {len(g)} golpes: dado {sorted({x['Roll'] for x in g})}, "
                   f"Missile {sorted({x.get('Missile') for x in g}, key=str)}, Strength {sorted({x.get('Strength') for x in g}, key=str)}" + (f"; {meio}: fica em {depois} apos {seg} s" if meio else "") + (f", volta em {volta} s" if meio == "troca" else ""))
    return out, falta, erro


def relata_funda(por, fichas, tempo):
    out, falta, erro = [], 0, 0
    for i, (que, _, nivel, pontos, mais, certo) in enumerate(FUNDAS):
        a = [m.ATAQUES.get(por.get(k, {}).get("A", {i: None})[i]) for k in (0, 1, 2)]
        gasta = m.por_rodada(*(z.get(f"uvza{i:02}") for z in fichas), tempo, BALA) if len(fichas) == 2 else None
        espada = m.ATAQUES.get(por.get(10 + LEITURAS - 1, {}).get("A", {i: None})[i])
        cru = [por.get(10 + k, {}).get("A", {i: None})[i] for k in range(LEITURAS)]
        sem = None in a or gasta is None or espada is None
        bom = set(a) == {certo}
        falta, erro = falta + sem, erro + (not bom and not sem)
        out.append(f"{'SEM MEDIDA' if sem else 'certo     ' if bom else 'DIFERENTE '} {que}, nivel {nivel}, {pontos} pontos{', ' + mais if mais else ''}: motor {a} (certo {certo}), balas por rodada {gasta}; com a espada, segundo a segundo {[m.ATAQUES.get(z) for z in cru]}")
    return out, falta, erro


FOLGA = .16  # a municao gasta fica 7 a 14% abaixo do motor, tambem no controle (medir_ataques_arco.py)


def relata_juntas(por, fichas, tempo, casos=JUNTAS):
    out, falta, erro = [], 0, 0
    for i, (que, arma, nivel, pontos, mais, classe, certo) in enumerate(casos):
        a = [m.ATAQUES.get(por.get(k, {}).get("A", {i: None})[i]) for k in (0, 1, 2)]
        gasta = m.por_rodada(*(z.get(f"uvza{i:02}") for z in fichas), tempo, municao(arma)) if len(fichas) == 2 else None
        sem = None in a or gasta is None
        bom = not sem and (certo is None or certo * (1 - FOLGA) - .1 <= gasta <= certo * 1.04)
        falta, erro = falta + sem, erro + (not bom and not sem)
        out.append(f"{'SEM MEDIDA' if sem else 'medido    ' if certo is None else 'certo     ' if bom else 'DIFERENTE '} {que}, {classe or 'guerreiro'} {nivel}, {pontos} pontos{', ' + mais if mais else ''}: {gasta} tiros por rodada (certo {certo}); na ficha {a}")
    return out, falta, erro


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("qual", nargs="?", choices=tuple(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import medir_regras_combate as mc
    import provar_talentos_dados as d
    l, over, falta, erro = d.mm.gm.Leitor(a.copia), a.copia / "override", 0, 0
    a.destino.mkdir(parents=True, exist_ok=True)
    for nome in [a.qual] if a.qual else list(CASOS):
        aqui, casos = a.destino / nome, CASOS[nome]
        if not a.so_comparar:
            arq = arquivos(l.ler, d.pt.eff, d.pr.magia)
            gente, cria = pessoas(d, l, nome, d.compilar(a.copia, roteiro))
            arq |= gente
            cena = fases_peso(d.E, cria) if nome == "peso" else fases_juntas(d.E, cria, casos) if nome in PRONTAS else fases(d.E, cria, casos, nome)
            passos = "log:UVREF.peso.1.vigiado log:UVREF.peso.3.vigiado foto:gente log:UVREF.salvo1[.] saves:s1,0 log:UVREF.salvo2[.] saves:s2,0 log:UVREF.fim" if nome == "peso" else m.PASSOS.replace("log:UVREF.fim", "log:UVREF.mudou log:UVREF.fim")
            base = a.destino / f"base-{nome}"
            t.por_base(d, base)
            existe = {z.name.lower(): z for z in over.iterdir()}
            velho = {existe.get(n, over / n): existe[n].read_bytes() if n in existe else None for n in arq}
            para, amostras = threading.Event(), []
            espia = threading.Thread(target=espiar, args=(a.copia, para, amostras), daemon=True)
            if nome == "peso":
                espia.start()
            try:
                for n, z in arq.items():
                    existe.get(n, over / n).write_bytes(z)
                linhas = d.p.rodar(a.copia, a.destino, {nome: cena}, {nome: passos}, base=base, juntos=1, extra=CONTA if nome == "peso" else mc.OUVE)[nome]
            finally:
                para.set()
                for z, b in velho.items():
                    z.write_bytes(b) if b is not None else z.unlink(missing_ok=True)
            (aqui / "linhas.txt").write_text("\n".join(linhas), encoding="utf-8")
            if nome == "peso":
                (aqui / "processador.json").write_text(json.dumps(amostras))
            print(*(f"   {y}" for y in linhas if y.startswith(("ERRO", "nao"))), sep="\n")
        arq = aqui / "linhas.txt"
        ditas = arq.read_text(encoding="utf-8").splitlines() if arq.is_file() else []
        por = leituras(ditas, len(casos))
        saves = sorted({struct.unpack_from("<I", d.v.gam_de(s).read_bytes(), 8)[0]: s for s in aqui.glob("s*/000000001-*")}.items())
        print(f"== {nome}: {len(por)} leituras, {len(saves)} saves")
        if nome == "forca":
            log = aqui / "jogo.log"
            linhas, f, e = relata_forca(por, log.read_text(encoding="utf-8", errors="replace") if log.is_file() else "", a.copia)
        else:
            fichas, tempo = [{n: g for _, n, _, _, g in criaturas(d, s)} for _, s in saves], saves[-1][0] - saves[0][0] if len(saves) == 2 else 0
            if nome == "peso":
                for k, g in enumerate(fichas, 1):
                    print(f"   save {k}: sem a vigia na ficha:", sorted(n for n, z in g.items() if n.startswith("uvza") and not any(x[0] == 286 for x in t.efeitos(z))) or "ninguem")
                linhas, f = relata_peso(pesos(ditas, json.loads((aqui / "processador.json").read_text())), sum(any(x[0] == 286 and x[5] == "UVVI3C" for x in t.efeitos(g)) for n, g in (fichas or [{}])[-1].items() if n.startswith("uvza")))
                e = 0
            else:
                linhas, f, e = relata_juntas(por, fichas, tempo, casos) if nome in PRONTAS else relata_funda(por, fichas, tempo)
        print(*linhas, sep="\n")
        falta, erro = falta + f, erro + e
    return 2 if falta else 1 if erro else 0


if __name__ == "__main__":
    sys.exit(main())
