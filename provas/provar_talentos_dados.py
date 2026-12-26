#!/usr/bin/env python3
"""provar_talentos_dados.py - P89, numa COPIA: as magias de verdade do gerar_talentos.py (EET) fazem na pessoa o que o texto do talento promete? (univo-core, 25/12/2026)

  ficha    uma pessoa por talento; um roteiro le o numero que o MOTOR da (CheckStat) e o escreve em globais. O controle, sem talento, tem de dar o numero de base
  golpes   punhalada e critico contra um alvo comum e um morto-vivo: a marca do golpe esta na ficha do alvo?
  poderes  o que vira botao: quais poderes a pessoa ganhou (e quantos usos), os modos ligados e desligados, veneno na arma, golpe atordoante, a segunda chance contra encanto, o silencio
  cancao   dois bardos escolhem a mesma cancao, cantam 8 s e param; 9 s depois, so o que tem o talento ainda tem o efeito, e uma vez so
Em todas: a escolha (variavel do talento) tem de estar na ficha do save. Todo talento e dado DUAS vezes: nao pode somar. Dureza vai de grau em grau (1, 2, 3).
  Os do roteiro (Inspiracao, Tiro Rapido, Tiro Preciso, duas armas, Acuidade) rodam com os mesmos blocos que vao para a campanha, com o nome da pessoa no lugar do Player.
Uso: python3 provar_talentos_dados.py COPIA DESTINO [--casos ficha,golpes,poderes,cancao] [--so-comparar]      ~1 min por caso
Saida 0 = como o texto; 1 = o motor deu outro numero; 2 = falta prova.
"""
import argparse
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import provar_contrafeiticos as c
import provar_talentos as pt
import provar_escolha as pe

p, v, mm, r, E, pr = pt.p, pt.v, pt.mm, pt.r, pt.E, pt.pr
sys.path.insert(0, os.environ.get("EET_FERRAMENTAS") or str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))  # EET_FERRAMENTAS: a copia de trabalho, enquanto a EET monta
import gerar_talentos as g  # noqa: E402

FICHA = {0x46: 5, 0x47: 0, 0x48: 5, 0x49: 0, **dict.fromkeys(range(0x4A, 0x52), 0), 0x52: 10, 0x53: 1, **dict.fromkeys(range(0x54, 0x59), 10), **dict.fromkeys(range(0x59, 0x64), 0)}
SALVA = ("SAVEVSDEATH", "SAVEVSWANDS", "SAVEVSPOLY", "SAVEVSBREATH", "SAVEVSSPELL")
BASE = {"MAXHITPOINTS": 400, "ARMORCLASS": 5, "ACMISSILEMOD": 0, "THAC0": 10, "NUMBEROFATTACKS": 1, "RESISTPOISON": 0, "TURNUNDEADLEVEL": 0, "MISSILETHAC0BONUS": 0, "THAC0BONUSRIGHT": 0, "THAC0BONUSLEFT": 0, "CRITICALHITBONUS": 0,
        **dict.fromkeys(SALVA, 10), **dict.fromkeys(("RESISTFIRE", "RESISTCOLD", "RESISTELECTRICITY", "RESISTACID", "RESISTMAGICFIRE", "RESISTMAGICCOLD"), 0)}
# talento: {numero da ficha: quanto muda}. Salvamento e TAC0 menores sao melhores
MUDA = {0: {"RESISTCOLD": 25, "RESISTMAGICCOLD": 25}, 2: {"RESISTACID": 25}, 7: {"SAVEVSSPELL": -1}, 13: {"ACMISSILEMOD": -1}, 15: {"SAVEVSSPELL": -1}, 16: {"ARMORCLASS": -1}, 26: {"SAVEVSDEATH": -2},
        29: {"THAC0": -1, **dict.fromkeys(SALVA, -1)}, 30: {"CRITICALHITBONUS": 1}, 33: {"TURNUNDEADLEVEL": 2}, 34: {"SAVEVSSPELL": -2}, 35: {"SAVEVSBREATH": -2}, 37: dict.fromkeys(SALVA, -1),
        1: {"THAC0BONUSLEFT": 4}, 48: {"MISSILETHAC0BONUS": 4}, 70: {"THAC0BONUSRIGHT": 2, "THAC0BONUSLEFT": 2}, 71: {"THAC0": -3}, 49: {"NUMBEROFATTACKS": 1, "MISSILETHAC0BONUS": -2}, 50: {"RESISTPOISON": 20}, 51: {"RESISTELECTRICITY": 25}, 59: {"SAVEVSBREATH": -1, "RESISTPOISON": 10}, 65: {"RESISTFIRE": 25, "RESISTMAGICFIRE": 25},
        69: {"MAXHITPOINTS": 9}}
GRAUS = {69: (1, 2, 3)}  # magias dadas em seguida; os outros, duas vezes o grau 1
FERIDO = {29: (150, 400)}
ARCO = [(pt.ARMA1, "BOW01"), (13, "AROW01")]  # 13 = primeira aljava
NA_MAO = {48: ARCO, 49: ARCO, 1: [(pt.ARMA1, pt.ESPADA), (2, pt.ESPADA)], 70: [(pt.ARMA1, pt.ESPADA), (2, pt.ESPADA)], 71: [(pt.ARMA1, pt.ADAGA)]}  # lugar 2 = mao do escudo
ATRIBUTO = {71: {0x238: 10, 0x239: 0, 0x23C: 19}}  # Forca 10 (0), Destreza 19 (+3)
CONTROLE = {"uvqa99": (), "uvqa98": NA_MAO[1], "uvqa97": ARCO}  # sem talento: maos vazias, duas armas, arco
QUAL = {1: "uvqa98", 70: "uvqa98", 48: "uvqa97", 49: "uvqa97"}  # com que controle cada talento se compara; os outros, com o de maos vazias
DO_ROTEIRO = sorted({n for n, *_ in g.ROTEIRO.values()})
# (rotulo, talento ou None, marca no alvo, espera, efeitos do autor, ficha do alvo)
PUNHAL, CRITICO = (303, 0, 1), (301, 20, 0)
GOLPES = [("Golpe Arterial", 5, "UVQ05X", True, PUNHAL, {}), ("Golpe Arterial em morto-vivo", 5, "UVQ05X", False, PUNHAL, {0x271: 4}), ("Golpe Incapacitante", 11, "UVQ11X", True, PUNHAL, {}),
          ("Cortar Tendao", 27, "UVQ27X", True, PUNHAL, {}), ("Golpe Sujo", 14, "UVQ14X", True, CRITICO, {}), ("Golpe Sujo em morto-vivo", 14, "UVQ14X", False, CRITICO, {0x271: 4}),
          ("controle: ladrao sem talento", None, "UVQ05X", False, PUNHAL, {})]
VEZES = 3
# caso poderes. nome: (talento, magias dadas depois, ficha, {atributo: valor}, {poder: usos}, {efeito: esta na ficha?})
NIVEL12, SEMPRE, NUNCA = {0x234: 12}, dict.fromkeys(range(0x54, 0x59), 1), dict.fromkeys(range(0x54, 0x59), 40)
SOLOS = {
    "uvqb00": (19, ["UVQ19M4"], {}, {"ARMORCLASS": 1, "THAC0": 14}, {"UVQ19P5": 1}, {}),
    "uvqb01": (19, ["UVQ19M4", "UVQ19M2"], {}, {"ARMORCLASS": 3, "THAC0": 12}, {"UVQ19P5": 1}, {}),
    "uvqb02": (19, ["UVQ19M4", "UVQ19M0"], {}, {"ARMORCLASS": 5, "THAC0": 10}, {"UVQ19P5": 1}, {}),
    "uvqb03": (47, ["UVQ47M3"], {}, {"MELEE_THACO_BONUS": -3, "MELEE_DAMAGE_BONUS": 3, "ARMORCLASS": 5}, {"UVQ47P5": 1}, {}),
    "uvqb04": (47, [], {0x52: 18}, {"MELEE_DAMAGE_BONUS": 0}, {"UVQ47P2": 1}, {}),  # TAC0 18 = bonus de ataque 2
    "uvqb05": (67, [], NIVEL12, {}, {"UVQ67P": 3}, {}),
    "uvqb06": (45, [], {}, {}, {"UVQ45P": 1}, {}),
    "uvqb07": (17, [], {}, {}, {"UVQ17P": 1}, {}),
    "uvqb08": (20, [], {}, {}, {"SPCL152": 1}, {}),
    "uvqb09": (58, ["UVQENC"], SEMPRE, {}, {}, {5: False}),
    "uvqb10": (58, ["UVQENC"], NUNCA, {}, {}, {5: True}),
    "uvqb11": (None, ["UVQENC"], SEMPRE, {}, {}, {5: True}),
    "uvqb12": (68, ["UVQSIL"], {}, {}, {}, {38: False}),
    "uvqb13": (None, ["UVQSIL"], {}, {"ARMORCLASS": 5, "THAC0": 10, "MELEE_THACO_BONUS": 0, "MELEE_DAMAGE_BONUS": 0}, {}, {38: True}),
    "uvqb14": (73, ["UVQ73P"], {0x52: 18}, {"ARMORCLASS": 6, "THAC0": 18}, {}, {}),
    "uvqb19": (73, ["UVQ73P"], {}, {"THAC0": 10}, {}, {}),  # o TAC0 e sempre o do druida
    "uvqb15": (74, ["UVQ74P"], {0x52: 18}, {"ARMORCLASS": 0, "THAC0": 18, "RESISTFIRE": 100}, {}, {}),
    "uvqb16": (22, [], {}, {}, {"CDIPLSE": 1}, {}),
    "uvqb17": (21, [], {}, {}, {"UVQ21P": 1}, {}),
    "uvqb18": (72, [], {}, {}, {"CDIDRBB": 1}, {}),
}
DE_PROVA = {"UVQENC.spl": pt.pr.magia([(5, 0, 0, 0, 300, 0)]), "UVQSIL.spl": pt.pr.magia([(38, 0, 0, 0, 300, 0)])}
# (rotulo, talento, poder usado, efeito no alvo, espera, ficha do alvo, desarmado?)
USOS = [("veneno, quem nunca se salva", 17, "UVQ17P", 10, True, NUNCA, False), ("veneno, quem sempre se salva", 17, "UVQ17P", 10, False, {}, False),
        ("atordoante, quem nunca se salva", 67, "UVQ67P", 45, True, NUNCA, True), ("atordoante com adaga na mao", 67, "UVQ67P", 45, False, NUNCA, False)]


def pessoas():
    """[(nome, talento ou None)] do caso ficha: os talentos todos e o controle"""
    return [(f"uvqa{n:02d}", n) for n in g.TALENTOS] + [(c, None) for c in CONTROLE]


def medidas():
    """[(global, pessoa, atributo, valor esperado)]"""
    out = []
    for nome, n in pessoas():
        for s, d in ({s: 0 for s in BASE if nome == "uvqa99" or any(s in MUDA[z] for z, c in QUAL.items() if c == nome)} if n is None else MUDA.get(n, {})).items():
            out.append((f"UVQM{len(out):03d}", nome, s, BASE[s] + d))
    return out


def roteiro():
    """um bloco por valor possivel: o global recebe o valor lido + 1000 (0 = nenhum bloco serviu)"""
    return "".join(f"""IF
  Global("{gl}","GLOBAL",0)
  GlobalGT("UVQPRON","GLOBAL",0)
  CheckStat("{nome}",{x},{s})
THEN
  RESPONSE #100
    SetGlobal("{gl}","GLOBAL",{x + 1000})
    Continue()
END
""" for gl, nome, s, quer in medidas() for x in range(min(quer, BASE[s]) - (14 if s in ("MAXHITPOINTS", "THAC0BONUSLEFT", "THAC0BONUSRIGHT") else 5), max(quer, BASE[s]) + (15 if s in ("MAXHITPOINTS", "TURNUNDEADLEVEL") else 6))) + g.roteiro([f"uvqa{n:02d}" for n in DO_ROTEIRO], na_equipe=False)


def lutas2():
    return [(f"uvqh{i:02d}a", f"uvqh{i:02d}b", z) for i, z in enumerate(z for z in USOS for _ in range(2))]


def medidas2():
    return [(f"UVQN{i:03d}", n, s, q) for i, (n, s, q) in enumerate((n, s, q) for n, z in SOLOS.items() for s, q in z[3].items())]


def roteiro2():
    ler = "".join(f"""IF
  Global("{gl}","GLOBAL",0)
  GlobalGT("UVQPRON","GLOBAL",0)
  CheckStat("{nome}",{x},{s})
THEN
  RESPONSE #100
    SetGlobal("{gl}","GLOBAL",{x + 1000})
    Continue()
END
""" for gl, nome, s, quer in medidas2() for x in range(quer - 9, quer + 10))
    return ler + g.roteiro([n for n, z in SOLOS.items() if z[0] in (19, 47, 58, 67)], na_equipe=False) + g.roteiro_cancoes(g.abrir(COPIA[0])[0], list(BARDOS), na_equipe=False)


BARDOS = {"uvqs00": True, "uvqs01": False}  # tem o talento?
CANCAO = "SPCL101"


def da_cancao(saga):
    """(numero dela na lista, a magia que a escolhe com o remendo que o tp2 poe nas do jogo)"""
    lista, remendo = g.cancoes(saga), g.das_cancoes(saga)[1]
    return list(lista).index(CANCAO) + 1, g.magia([g.ef(251, rec=CANCAO), *remendo[lista[CANCAO][0]]])


def fontes(f):
    """[(operacao, magia de onde veio)] dos efeitos da ficha"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return [(struct.unpack_from("<I", f, z + 8)[0], v.c.txt(f[z + 0x8C:z + 0x94]).upper()) for z in range(o, o + 264 * n, 264)]


def julgar_cancao(pasta, copia):
    ss, longa = pr.dos_saves(pasta), f"UVQCL{da_cancao(g.abrir(copia)[0])[0]}"
    if len(ss) != 1:
        yield None, f"cancao: {len(ss)} saves de 1"
        return
    for n, tem in BARDOS.items():
        f = ss[0].get(n)
        if f is None:
            yield None, f"cancao: {n} fora do save"
            continue
        fs = fontes(f)
        ficou = [z for z in fs if z[1] in (CANCAO, longa) and z[0] not in (318, 321, 324)]
        diz = f"cancao, bardo {'com' if tem else 'sem'} o talento, 9 s depois de parar: {len(ficou)} efeitos de {sorted({z[1] for z in ficou})}"
        yield bool(ficou) == tem and len(ficou) == len(set(ficou)) and all(z[1] == longa for z in ficou), diz


def poderes_de(f):
    """{magia: usos} das prontas na ficha"""
    o, n = struct.unpack_from("<II", f, 0x2B0)
    out = {}
    for z in range(o, o + 12 * n, 12):
        s = v.c.txt(f[z:z + 8]).upper()
        out[s] = out.get(s, 0) + 1
    return out


COPIA = []


def compilar(copia, qual=None):
    COPIA[:] = [copia]
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as pasta:
        (Path(pasta) / "uvqler.baf").write_text((qual or roteiro)())
        s = subprocess.run(["weidu", "--no-exit-pause", "--log", f"{pasta}/w.log", "--out", pasta, f"{pasta}/uvqler.baf"], cwd=copia, capture_output=True, text=True, timeout=110)
        feito = Path(pasta) / "uvqler.bcs"
        if not feito.is_file():
            sys.exit("o leitor nao compilou:\n" + s.stdout[-600:])
        return feito.read_bytes()


def lutas():
    return [(f"uvqg{i:02d}a", f"uvqg{i:02d}b", z) for i, z in enumerate(z for z in GOLPES for _ in range(VEZES))]


def gente(caso, molde):
    """({arquivo: bytes}, [criar])"""
    cria = lambda n, x, y: E(f'ActionOverride(Player1,CreateCreature("{n}",[{x}.{y}],0))')  # noqa: E731
    if caso == "ficha":
        arq = {f"{n}.cre": pt.bicho(molde, n, ficha=FICHA | ATRIBUTO.get(t, {}), itens=NA_MAO.get(t, ()) if t is not None else CONTROLE[n], lado=28 if t == 48 else 128, vida=FERIDO.get(t, (400, 400))) for n, t in pessoas()}
        arq["uvqinim.cre"] = pt.bicho(molde, "uvqinim", pt.IMORTAL, lado=255)  # o inimigo encostado do Tiro Preciso
        arq["uvqleit.cre"] = pt.bicho(molde, "uvqleit", ficha=dict(zip(range(0x248, 0x24E), b"UVQLER")))
        lugar = {n[:-4]: (700 + 50 * (i % 12), 420 + 60 * (i // 12)) for i, n in enumerate(arq)}
        lugar["uvqa48"], lugar["uvqinim"] = (1000, 760), (1040, 760)
        return arq, [cria(n, *z) for n, z in lugar.items()]
    if caso == "cancao":
        arq = {f"{n}.cre": pt.bicho(molde, n, ficha=FICHA | pt.BARDO) for n in BARDOS}
        arq["uvqleit.cre"] = pt.bicho(molde, "uvqleit", ficha=dict(zip(range(0x248, 0x24E), b"UVQLE2")))
        faz = [cria(n[:-4], 700 + 600 * i, 440) for i, n in enumerate(arq)]  # longe: a cancao de um nao pode chegar ao outro
        return arq | {"uvqsel.spl": da_cancao(g.abrir(COPIA[0])[0])[1]}, faz
    if caso == "poderes":
        arq = {f"{n}.cre": pt.bicho(molde, n, ficha=FICHA | z[2]) for n, z in SOLOS.items()}
        arq["uvqleit.cre"] = pt.bicho(molde, "uvqleit", ficha=dict(zip(range(0x248, 0x24E), b"UVQLE2")))
        faz = [cria(n[:-4], 700 + 50 * (i % 12), 420 + 60 * (i // 12)) for i, n in enumerate(arq)]
        for i, (a, b, (_, _, _, _, _, ficha, vazia)) in enumerate(lutas2()):
            arq[a + ".cre"] = pt.bicho(molde, a, pt.ACERTA, pt.LADRAO, () if vazia else [(pt.ARMA1, pt.ADAGA)])
            arq[b + ".cre"] = pt.bicho(molde, b, pt.IMORTAL, {**SEMPRE, **ficha})
            x, y = 880 + 150 * (i % 4), 600 + 60 * (i // 4)
            faz += [cria(a, x, y), cria(b, x + 34, y)]
        return arq | DE_PROVA, faz
    arq, faz = {}, []
    for i, (a, b, (_, _, _, _, extra, ficha)) in enumerate(lutas()):
        arq[a + ".cre"] = pt.bicho(molde, a, [*pt.ACERTA, extra], pt.LADRAO, [(pt.ARMA1, pt.ADAGA)])
        arq[b + ".cre"] = pt.bicho(molde, b, pt.IMORTAL, {**dict.fromkeys(range(0x54, 0x59), 40), **ficha})
        x, y = 880 + 150 * (i % 4), 480 + 60 * (i // 4)
        faz += [cria(a, x, y), cria(b, x + 34, y)]
    return arq, faz


def fases(caso, cria):
    junto = lambda xs, ms: [(ms, " ".join(xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    if caso == "cancao":
        todos = lambda acao: (300, " ".join(E(f'ActionOverride("{n}",{acao})') for n in BARDOS))  # noqa: E731
        return [(800, "uvLog('comeca')"), *junto(cria, 250), (2500, "uvLog('criados')"), (300, E(f'ActionOverride("uvqs00",ApplySpellRES("{g.nome(36, 1)}",Myself))')), (1500, "uvLog('dados')"),
                todos('ApplySpellRES("UVQSEL",Myself)'), (5000, "uvLog('escolhida')"), todos("BattleSong()"), (8000, "uvLog('cantaram')"), todos("FindTraps()"), (9000, "uvLog('pararam')"),
                (3000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]
    if caso == "poderes":
        da = [E(f'ActionOverride("{n}",ApplySpellRES("{g.nome(z[0], 1)}",Myself))') for n, z in SOLOS.items() if z[0] is not None]
        depois = lambda i: [E(f'ActionOverride("{n}",ApplySpellRES("{z[1][i]}",Myself))') for n, z in SOLOS.items() if len(z[1]) > i]  # noqa: E731
        return [(800, "uvLog('comeca')"), *junto(cria, 250), (2500, "uvLog('criados')"), *junto(da, 300), (2000, "uvLog('dados')"), *junto(depois(0), 300), (1500, "uvLog('um')"), *junto(depois(1), 300),
                (300, " ".join(E(f'ActionOverride("{a}",ApplySpellRES("{z[2]}",Myself))') for a, _, z in lutas2())), (300, " ".join(E(f'ActionOverride("{a}",Attack("{b}"))') for a, b, _ in lutas2())),
                (9000, "uvLog('bateram')"), (3000, E("SaveGame(1)")), (15000, "uvLog('esperou')"), (500, E('SetGlobal("UVQPRON","GLOBAL",1)')), (4000, "uvLog('lidos')"),
                (3000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]
    quem = [(n, t) for n, t in pessoas() if t is not None] if caso == "ficha" else [(a, z[1]) for a, _, z in lutas() if z[1] is not None]
    da = [E(f'ActionOverride("{n}",ApplySpellRES("{g.nome(t, k)}",Myself))') for n, t in quem for k in GRAUS.get(t, (1, 1))]
    out = [(800, "uvLog('comeca')"), *junto(cria, 250), (2500, "uvLog('criados')"), *junto(da, 300), (9000, "uvLog('dados')")]
    if caso == "ficha":
        out += [(500, E('SetGlobal("UVQPRON","GLOBAL",1)')), (8000, "uvLog('lidos')")]
    else:
        out += junto([E(f'ActionOverride("{a}",Attack("{b}"))') for a, b, _ in lutas()], 250) + [(20000, "uvLog('bateram')")]
    return out + [(3000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def escolhas(f):
    """{variavel: valor} dos efeitos 187 na ficha"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return {v.c.txt(f[z + 0xA0:z + 0xC0]).upper(): struct.unpack_from("<i", f, z + 0x14)[0] for z in range(o, o + 264 * n, 264) if struct.unpack_from("<I", f, z + 8)[0] == 187}


def vivos(f):
    """os feiticos que deixaram algum efeito na ficha, fora a propria pergunta de imunidade"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return {v.c.txt(f[z + 0x8C:z + 0x94]).upper() for z in range(o, o + 264 * n, 264) if struct.unpack_from("<I", f, z + 8)[0] not in (321, 324)}


def tem_efeito(f, op):
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return any(struct.unpack_from("<I", f, z + 8)[0] == op for z in range(o, o + 264 * n, 264))


def julgar_poderes(pasta):
    ss = c.saves(pasta)
    if len(ss) != 2:
        yield None, f"poderes: {len(ss)} saves de 2"
        return
    (_, meio), (_, fim) = ss
    gl = pe.globais(pe.ultimo(pasta / "s0"))
    for n, (t, dadas, _, _, poderes, efs) in SOLOS.items():
        f, diz = fim.get(n), f"{'sem talento' if t is None else g.TALENTOS[t][0]} ({n}, {' '.join(dadas) or 'so o talento'})"
        if f is None:
            yield None, f"{diz}: fora do save"
            continue
        tem = {k: z for k, z in poderes_de(f).items() if (k.startswith("UVQ") or k in poderes) and k not in dadas}
        yield tem == poderes, f"{diz}: poderes {tem}, esperado {poderes}"
        for op, quer in efs.items():
            yield tem_efeito(f, op) == quer, f"{diz}: efeito {op} {'ficou' if tem_efeito(f, op) else 'nao esta'} na ficha"
    for nome, n, s, quer in medidas2():
        lido = gl.get(nome, 0)
        yield (None if not lido else lido - 1000 == quer), f"{n}, talento {SOLOS[n][0]} {' '.join(SOLOS[n][1])}: {s} {lido - 1000 if lido else '?'}, esperado {quer}"
    for a, b, (rotulo, t, _, op, quer, *_) in lutas2():
        f = meio.get(b)
        if f is None or struct.unpack_from("<h", f, 0x24)[0] >= 400:
            yield None, f"{rotulo}: nenhum golpe acertou"
            continue
        yield tem_efeito(f, op) == quer, f"{rotulo}: efeito {op} {'esta' if tem_efeito(f, op) else 'nao esta'} no alvo"


def julgar(caso, pasta):
    if caso == "poderes":
        yield from julgar_poderes(pasta)
        return
    if caso == "cancao":
        yield from julgar_cancao(pasta, COPIA[0])
        return
    ss = pr.dos_saves(pasta)
    if len(ss) != 1:
        yield None, f"{caso}: {len(ss)} saves de 1"
        return
    if caso == "golpes":
        for a, b, (rotulo, t, marca, espera, *_) in lutas():
            fa, fb = ss[0].get(a), ss[0].get(b)
            if fa is None or fb is None or struct.unpack_from("<h", fb, 0x24)[0] >= 400:
                yield None, f"{rotulo}: nenhum golpe acertou"
                continue
            tem = marca in vivos(fb)
            yield tem == espera, f"{rotulo}: o alvo {'levou' if tem else 'nao levou'} {marca}"
            if t is not None and escolhas(fa).get(f"UVQ{t:02d}") != 1:
                yield False, f"{rotulo}: a escolha nao ficou na ficha: {escolhas(fa)}"
        return
    gl = pe.globais(pe.ultimo(pasta / "s0"))
    solto = {(q, s): gl[n] - 1000 for n, q, s, _ in medidas() if q in CONTROLE and gl.get(n)}  # vale a diferenca para quem tem a mesma arma e nenhum talento
    for nome, quem, s, quer in medidas():
        t, lido = int(quem[-2:]), gl.get(nome, 0)
        if quem in CONTROLE:
            yield (None if not lido else True), f"controle {quem}: {s} {lido - 1000 if lido else '?'}"
            continue
        base = solto.get((QUAL.get(t, "uvqa99"), s))
        if base is None:
            yield None, f"{g.TALENTOS[t][0]}: {s} sem controle"
            continue
        quer += base - BASE[s]
        diz = f"{g.TALENTOS[t][0]}: {s} de {base} para {lido - 1000 if lido else '?'}, esperado {quer}"
        yield (None if not lido else lido - 1000 == quer), diz
    for quem, t in pessoas():
        f = ss[0].get(quem)
        if t is not None:
            grau = GRAUS.get(t, (1,))[-1]
            yield (None if f is None else escolhas(f) == {f"UVQ{t:02d}": grau}), f"{g.TALENTOS[t][0]}: escolha na ficha {escolhas(f) if f else '?'}, esperado grau {grau}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="ficha,golpes,poderes,cancao")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia, o.destino = o.copia.resolve(), o.destino.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    casos = o.casos.split(",")
    COPIA[:] = [o.copia]
    if not o.so_comparar:
        over = o.copia / "override"
        if [f.name for f in over.iterdir() if f.name.lower().startswith("uvq")]:
            sys.exit("a copia ja tem arquivo UVQ*: tirar antes")
        molde = mm.alvo(mm.gm.Leitor(o.copia), "a")
        feito = {c: gente(c, molde) for c in casos}
        arq = {**g.arquivos(*g.abrir(o.copia)), "uvqler.bcs": compilar(o.copia), "uvqle2.bcs": compilar(o.copia, roteiro2), **{n: b for a, _ in feito.values() for n, b in a.items()}}
        base = o.destino / "base"
        r.shutil.rmtree(base, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        try:
            for n, b in arq.items():
                (over / n).write_bytes(b)
            for c, z in p.rodar(o.copia, o.destino, {c: fases(c, cria) for c, (_, cria) in feito.items()}, {c: "log:UVREF.dados foto:meio log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim" for c in casos}, base=base, juntos=1).items():
                print(*(f"{c}: {'QUEDA DO JOGO: ' if 'o jogo morreu' in y else ''}{y}" for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            for n in arq:
                (over / n).unlink(missing_ok=True)
    js = [z for c in casos for z in julgar(c, o.destino / c)]
    provado = {z.split(":")[0] for ok, z in js if ok is not None}
    js = [(ok, z) for ok, z in js if not (ok is None and z.endswith("nenhum golpe acertou") and z.split(":")[0] in provado)]  # errou um, acertou os irmaos: ja esta provado
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'OUTRA COISA':11} {z}" for ok, z in js), sep="\n")
    conta = [sum(ok is z for ok, _ in js) for z in (True, False, None)]
    print(f"{conta[0]} como o texto, {conta[1]} diferentes, {conta[2]} sem prova")
    return 2 if conta[2] else int(bool(conta[1]))


if __name__ == "__main__":
    sys.exit(main())
