#!/usr/bin/env python3
"""poderes_textos.py COPIA [--json SAIDA] [--conferir ARQ] [--lista CODIGO...]  P316: nome, texto e icone de todo poder incompleto usado por criatura.

Le a copia (nunca escreve nela). Cada feitico incompleto do poderes_sem_feitico.py cai em UMA classe:
  poder    alguem lanca (ficha ou acao de lancar num roteiro): ganha nome, icone e texto
  peca     so existe chamado por outro feitico, item ou .eff ("parte_de")
  roteiro  so aplicado por roteiro, sem lancar, ou lancado sem nenhum efeito de regra (som, imagem, variavel)
  item     o nome bateu com o de um item, criatura ou fala: o jogo nao lanca feitico nenhum
  ninguem  so citado (condicao de roteiro ou numero igual): ninguem lanca, aplica nem chama
Os numeros do texto saem do efeito; efeito sem frase conhecida e erro (saida 1). Os nomes que faltavam vem de poderes-nomes.json.
"""
import argparse, collections, contextlib, io, json, os, re, runpy, struct, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
NOMES = AQUI / "poderes-nomes.json"
LANCA = {"Spell", "ForceSpell", "SpellNoDec", "ForceSpellPoint", "SpellPoint", "ReallyForceSpell", "ReallyForceSpellPoint", "ReallyForceSpellDead"}
LIGA = {146, 147, 148, 326, 333, 232, 214, 248, 249, 177, 283, 272, 332, 341}
# imagem, som, cor, texto, icone, variavel e bastidor: nao mudam regra nenhuma
MUDO = {7, 8, 9, 50, 51, 52, 61, 66, 72, 103, 107, 112, 123, 138, 139, 140, 141, 142, 156, 169, 171, 172, 174, 184, 186, 187, 203, 206, 215, 220, 221, 229, 230, 240, 265, 267, 269, 271, 287, 290, 291, 293, 295, 296, 309, 310,
        315, 318, 321, 324, 327, 328, 330, 336, 339, 342, 155, 154, 282, 300, 365, 53, 164, 170}
MEDE = 0.3  # metros por unidade de alcance (conferido nos feiticos do livro: 40 = 12 metros)
Ef = collections.namedtuple("Ef", "op al p1 p2 t du a b r n lados sv sb sp")


# ---------- leitura ----------
def efs(d, o, n, res):
    out = []
    for i in range(n):
        p = o + 48 * i
        if p + 48 > len(d):
            break
        op, al, _, p1, p2, t, _, du, a, b = struct.unpack_from("<HBBiiBBiBB", d, p)
        out.append(Ef(op, al, p1, p2, t, du, a, b, res(d[p + 20:p + 28]), *struct.unpack_from("<iiIii", d, p + 28)))
    return out


def ler(copia):
    sys.path.insert(0, str(EET))
    from lojas_itens import Leitor, res
    l = Leitor(str(copia))
    import splprot
    J = dict(l=l, inchada=splprot.linha(l, INCHADA), S={}, E={}, C={}, PR={}, SP={}, chama=collections.defaultdict(set), rot=collections.defaultdict(set))
    for n in l.nomes("spl"):
        d = l.ler(n, "spl")
        if d[:4] != b"SPL " or len(d) < 0x72:
            continue
        ho, hn, eo, gi, gn = struct.unpack_from("<IHIHH", d, 0x64)
        H = []
        for h in range(hn):
            b = ho + 40 * h
            c, f = struct.unpack_from("<HH", d, b + 0x1E)
            H.append(dict(alvo=d[b + 0xC], alc=struct.unpack_from("<H", d, b + 0xE)[0], nivel=struct.unpack_from("<H", d, b + 0x10)[0], vel=struct.unpack_from("<H", d, b + 0x12)[0],
                          proj=struct.unpack_from("<H", d, b + 0x26)[0], ef=efs(d, eo + 48 * f, c, res)))
        J["S"][n] = dict(tipo=struct.unpack_from("<H", d, 0x1C)[0], nivel=struct.unpack_from("<I", d, 0x34)[0], nome=l.txt(struct.unpack_from("<i", d, 8)[0]).strip(), desc=l.txt(struct.unpack_from("<i", d, 0x50)[0]).strip(),
                         ic=res(d[0x3A:0x42]), esc=d[0x25], g=efs(d, eo + 48 * gi, gn, res), h=H)
    for n in l.nomes("eff"):
        d = l.ler(n, "eff")
        if len(d) >= 0x110:
            i = lambda o: struct.unpack_from("<i", d, o)[0]
            J["E"][n] = Ef(i(0x10), i(0x14), i(0x1C), i(0x20), i(0x24), i(0x28), 100, 0, res(d[0x30:0x38]), i(0x38), i(0x3C), i(0x40), i(0x44), i(0x48))
    for x in l.ler("projectl", "ids").decode("latin1").splitlines():
        m = re.match(r"\s*(0x[0-9A-Fa-f]+|\d+)\s+(\S+)", x)
        if m:
            p = l.over.get(m[2].lower() + ".pro")
            d = p.read_bytes() if p else (l.jogo.conteudo(m[2].lower(), 0x3FD) or b"")
            if d[:4] == b"PRO " and struct.unpack_from("<H", d, 8)[0] == 3 and len(d) >= 0x226:
                J["PR"][int(m[1], 0) + 1] = dict(marca=struct.unpack_from("<I", d, 0x200)[0], raio=struct.unpack_from("<H", d, 0x206)[0], cone=struct.unpack_from("<H", d, 0x224)[0])
    for x in l.ler("splprot", "2da").decode("latin1").splitlines()[3:]:
        m = re.match(r"(\d+)_(\S+)", x)
        if m:
            J["SP"][int(m[1])] = m[2]
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0":
            o, q = struct.unpack_from("<II", d, 0x2A0)
            J["C"][n] = (l.txt(struct.unpack_from("<i", d, 8)[0]).strip(), {res(d[o + 12 * k:o + 12 * k + 8]) for k in range(q)})
    acao, ids = {}, {}
    for x in l.ler("action", "ids").decode("latin1").splitlines():
        m = re.match(r"\s*(\d+)\s+(\w+)\(", x)
        if m:
            acao.setdefault(int(m[1]), m[2])
    for x in l.ler("spell", "ids").decode("latin1").splitlines():
        p = x.split()
        if len(p) > 1 and p[0].isdigit() and int(p[0]) // 1000 in (1, 2, 3, 4):
            ids[int(p[0])] = f"{('sppr', 'spwi', 'spin', 'spcl')[int(p[0]) // 1000 - 1]}{int(p[0]) % 1000:03d}"
    for n in l.nomes("bcs"):
        for bl in l.ler(n, "bcs").replace(b"\r", b"").split(b"AC\n")[1:]:
            m = re.match(rb"(\d+)OB", bl)
            f = m and re.search(rb'"OB\n(-?\d+) [-\d]+ [-\d]+ [-\d]+ [-\d]+ ?"([^"]*)" ?"([^"]*)"', bl[bl.rfind(b'"OB\n'):])
            if f:
                a = acao.get(int(m[1]), "?")
                for x in (f[2], f[3]):
                    J["rot"][x.decode("latin1").lower()].add((n, a))
                if "pell" in a and int(f[1]) in ids:
                    J["rot"][ids[int(f[1])]].add((n, a))
    fontes = [("feitiço", n, s["g"] + [e for h in s["h"] for e in h["ef"]]) for n, s in J["S"].items()]
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if d[:4] == b"ITM " and len(d) >= 0x72:
            ao, an, fo, gi, gn = struct.unpack_from("<IHIHH", d, 0x64)
            v = efs(d, fo + 48 * gi, gn, res)
            for k in range(an):
                c, f = struct.unpack_from("<HH", d, ao + 56 * k + 0x1E)
                v += efs(d, fo + 48 * f, c, res)
            fontes.append(("item", n, v))
    for tipo, n, v in fontes:
        for e in v:
            if e.op in LIGA and e.r:
                if e.r in J["S"]:
                    J["chama"][e.r].add((tipo, n))
                if e.r in J["E"] and J["E"][e.r].op in LIGA:
                    J["chama"][J["E"][e.r].r].add((tipo, n))
    return J


def base(copia):
    """a conta oficial da EET, sem repetir a regra dela aqui"""
    antes = sys.argv
    sys.argv = ["poderes_sem_feitico.py", str(copia)]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            g = runpy.run_path(str(EET / "poderes_sem_feitico.py"))
    finally:
        sys.argv = antes
    return {s: sorted(g["usa"][s]) for s in g["usa"] if not g["S"][s][2] or len(g["S"][s][3]) < 40 or not g["S"][s][4]}


def todos(s):
    return s["g"] + [e for h in s["h"] for e in h["ef"]]


def classificar(J, s):
    a = {x for _, x in J["rot"].get(s, ())}
    ficha = any(s in f for _, f in J["C"].values())
    if ficha or a & LANCA:
        if not ficha and all(e.op in MUDO for e in todos(J["S"][s])):
            return "roteiro", sorted({b for b, x in J["rot"][s] if x in LANCA})
        return "poder", []
    dono = sorted({f"{t} {n}" for t, n in J["chama"].get(s, ()) if n != s})
    if dono:
        return "peca", dono
    if "ApplySpell" in a:
        return "roteiro", sorted({b for b, x in J["rot"][s] if x == "ApplySpell"})
    if a - {"RemoveSpell"} or any(J["l"].ler(s, x) for x in ("itm", "cre")):
        return "item", sorted({b for b, _ in J["rot"].get(s, ())})[:3]
    return "ninguem", []


# ---------- texto ----------
ESCOLA = {1: "Abjuração", 2: "Conjuração", 3: "Adivinhação", 4: "Encantamento", 5: "Ilusão", 6: "Evocação", 7: "Necromancia", 8: "Alteração", 9: "Qualquer escola"}
DANO = {0: "de concussão", 1: "de ácido", 2: "de frio", 4: "elétrico", 8: "de fogo", 0x10: "perfurante", 0x20: "de veneno", 0x40: "mágico", 0x80: "de projétil", 0x100: "cortante", 0x200: "de fogo mágico", 0x400: "de frio mágico", 0x800: "de concussão não letal"}
SALVA = [(1, "Feitiço"), (2, "Sopro"), (4, "Morte"), (8, "Varinha"), (16, "Polimorfia")]
RESIST = {27: "ácido", 28: "frio", 29: "eletricidade", 30: "fogo", 31: "dano mágico", 84: "fogo mágico", 85: "frio mágico", 86: "dano cortante", 87: "dano de concussão", 88: "dano perfurante", 89: "dano de projétil", 173: "veneno", 166: "magia"}
SOMA = {0: "na classe de armadura", 6: "no carisma", 10: "na constituição", 15: "na destreza", 19: "na inteligência", 44: "na força", 49: "na sabedoria", 33: "no salvamento contra Morte", 34: "no salvamento contra Varinha", 35: "no salvamento contra Polimorfia",
        36: "no salvamento contra Sopro", 37: "no salvamento contra Feitiço", 325: "em todos os salvamentos", 54: "nas jogadas de ataque", 278: "nas jogadas de ataque", 285: "nas jogadas de ataque corpo a corpo", 21: "em conhecimento", 301: "na chance de acerto crítico", 18: "no máximo de pontos de vida"}
SIMPLES = {2: "acorda", 3: "entra em fúria e ataca quem estiver mais perto", 4: "sai da fúria", 11: "fica livre de veneno", 23: "recupera o moral", 24: "foge em pânico", 26: "fica livre de maldição", 32: "volta à vida", 38: "fica em silêncio, sem poder lançar feitiços falados",
           40: "fica lento", 43: "deixa de ser pedra", 45: "fica atordoado", 46: "deixa de estar atordoado", 58: "perde os efeitos mágicos que estiverem sobre si", 65: "fica com a imagem borrada", 70: "perde a proteção contra detecção", 74: "fica cego", 75: "recupera a visão",
           76: "tem a mente reduzida à de uma criança", 77: "recupera a inteligência perdida", 79: "fica livre de doenças", 80: "fica surdo", 81: "recupera a audição", 116: "perde a invisibilidade", 124: "se teletransporta para o ponto escolhido", 128: "fica confuso e age ao acaso",
           136: "volta a ficar visível", 157: "fica preso numa teia", 224: "recupera os níveis drenados", 236: "cria uma imagem de si mesmo que age no seu lugar", 242: "deixa de estar confuso", 273: "tem as nuvens e áreas mágicas ao redor dissipadas", 316: "descansa e recupera feitiços e pontos de vida",
           39: "fica inconsciente", 175: "fica paralisado", 109: "fica paralisado", 185: "fica paralisado", 238: "é desintegrado", 13: "morre", 55: "morre", 168: "desaparece", 165: "fica imóvel", 270: "volta a poder agir", 68: "desaparece", 161: "deixa de fugir em pânico", 162: "deixa de estar paralisado", 264: "larga o que tem nas mãos"}
IMUNE = {0: None, 3: "fúria", 5: "encantamento", 13: "morte instantânea", 23: "moral", 24: "medo", 25: "veneno", 38: "silêncio", 39: "sono", 40: "lentidão", 45: "atordoamento", 55: "morte instantânea", 60: "falha ao lançar feitiços", 74: "cegueira", 76: "debilidade mental", 78: "doença", 80: "surdez",
         106: "perda de moral", 109: "paralisia", 128: "confusão", 134: "petrificação", 175: "paralisia", 185: "paralisia", 209: "palavras de poder", 210: "palavras de poder", 211: "aprisionamento", 213: "labirinto", 216: "dreno de nível", 217: "sono de poder", 235: "empurrão", 238: "desintegração", 241: "controle da mente", 137: None}
POUPA = {77: "quem é imune a veneno", 1: "mortos-vivos", 3: "quem é imune a fogo", 25: "quem é imune a frio", 27: "golens", 9: "elementais", 58: "quem não é homem", 6: "quem não é humanoide", 23: "quem está cego"}
FEM = r"\b(arremessado|puxado|envenenado|encantado|desintegrado|atordoado|paralisado|preso|cego|surdo|lento|acelerado|cansado|protegido|confuso|cercado|coberto|empurrado)\b"
INCHADA = "UV_INCHADA"  # a linha da splprot da propria EET, pelo nome: o numero muda a cada montagem (225 na leva 21, 224 na zero, 01/01/2027). O desta copia fica em J["inchada"]
COM_NIVEL = {5, 13, 24, 38, 39, 40, 45, 55, 74, 76, 78, 80, 109, 128, 157, 175, 185, 238, 241, 216, 0, 6, 15, 44, 54, 325}  # nesses, os campos do dado sao o nivel minimo e maximo da vitima
ARMA = {90: "espada longa"}
DOENCA = {4: "na força", 5: "na destreza", 6: "na constituição", 7: "na inteligência", 8: "na sabedoria", 9: "no carisma"}


def num(x):
    return f"{x:g}".replace(".", ",")


def unir(v):
    """'lança A', 'lança B' -> 'lança A e B'; os cinco salvamentos iguais viram um"""
    v = list(dict.fromkeys(v))
    if "fica sob invisibilidade aprimorada" in v and "fica invisível" in v:
        v.remove("fica invisível")
    for n in {x.split()[1] for x in v if x.startswith("recebe ") and "no salvamento contra" in x}:
        cinco = [f"recebe {n} {SOMA[o]}" for o in (33, 34, 35, 36, 37)]
        if all(c in v for c in cinco):
            v = [f"recebe {n} em todos os salvamentos" if x == cinco[0] else x for x in v if x == cinco[0] or x not in cinco]
    nivel = [x for x in v if x.startswith("fica imune a feitiços de nível ")]
    if len(nivel) > 1:
        q = sorted(int(x.split()[-1]) for x in nivel)
        v = [f"fica imune a feitiços de nível {lista([str(n) for n in q])}" if x == nivel[0] else x for x in v if x == nivel[0] or x not in nivel]
    grupos = []
    for x in v:
        m = re.match(r"(fica com \d+ )(?:na|no) |(adoece e )|(devolve ao autor )", x)
        i = next(filter(None, m.groups()), None) if m else next((i for i in ("lança ", "invoca ", "fica imune a ", "fica livre de ", "fica protegido de ", "recebe ", "sofre ") if x.startswith(i)), None)
        g = next((g for g in grupos if i and g[0] == i), None)
        if g:
            g[1].append(x[len(i):])
        else:
            grupos.append((i, [x[len(i or ""):]]))
    return lista([(i or "") + lista(p) for i, p in grupos])


def lista(v):
    v = list(dict.fromkeys(v))
    return v[0] if len(v) == 1 else ", ".join(v[:-1]) + " e " + v[-1] if v else ""


def tempo(s):
    if s >= 1800 and s % 300:
        return f"cerca de {num(round(s / 300))} horas"
    if s > 120 and s % 6:
        return "cerca de " + tempo(round(s / 6) * 6)
    for q, um, dois in ((7200, "dia", "dias"), (300, "hora", "horas"), (60, "turno", "turnos"), (6, "rodada", "rodadas"), (1, "segundo", "segundos")):
        if s % q == 0:
            return f"{s // q} {um if s // q == 1 else dois}"


def dados(e, soma=None):
    v = e.p1 if soma is None else soma
    if e.n > 0 and e.lados > 0:
        return f"{e.n}d{e.lados}" + (f"{v:+d}" if v else "")
    return str(v)


def sinal(v):
    return f"+{v}" if v > 0 else f"−{-v}"


def nome_de(J, r, N):
    return N.get(r, {}).get("nome") or J["S"].get(r, {}).get("nome") or ""


def frase(J, e, N, prof=0):
    """[(e, frase)] do efeito; [] se for so imagem; levanta KeyError se nao souber dizer"""
    op, p1, p2 = e.op, e.p1, e.p2
    if op in MUDO:
        return []
    um = lambda t: [(e, t)]
    if op == 12:
        tipo, modo = p2 >> 16 & 0xFFFF, p2 & 0xFFFF
        if modo == 0:
            if not e.n and p1 <= 0:
                return []
            r = "" if not e.sp & ~0x100 else ""
            return um(f"sofre {dados(e)} de dano {DANO[tipo]}{r}")
        if modo == 1 and p1 <= 0:
            return um("morre")
        return um({1: f"fica com {p1} ponto{'s' * (p1 != 1)} de vida", 2: f"fica com {p1}% dos pontos de vida", 3: f"perde {p1}% dos pontos de vida"}[modo])
    if op in SOMA:
        if op == 0 and p2 & 16:
            return um(f"fica com classe de armadura {p1}")
        if op == 0 and p2:
            return um(f"recebe {sinal(p1)} na classe de armadura contra {lista([n for b, n in ((1, 'concussão'), (2, 'projéteis'), (4, 'perfuração'), (8, 'corte')) if p2 & b])}")
        if op in (54, 285, 278) and p2 == 0 and p1 == 0:
            return []
        if p1 == 0 and p2 == 0:
            return []
        if op == 18:
            p2 = {0: 0, 3: 0, 1: 1, 4: 1, 2: 2, 5: 2}[p2]
        if p2 == 1:
            return um(f"fica com {p1} {SOMA[op]}")
        if p2 == 2:
            return um(f"fica com {p1}% do valor {SOMA[op]}")
        if op == 301:
            return um(f"recebe {sinal(p1)}0% {SOMA[op]}" if abs(p1) < 5 else f"recebe {sinal(p1 * 5)}% {SOMA[op]}")
        if op == 33 and False:
            return []
        return um(f"recebe {sinal(p1)} {SOMA[op]}")
    if op in RESIST:
        q = RESIST[op]
        if p2 == 0 and op not in (86, 87, 88, 89, 173):
            return um(f"recebe {sinal(p1)}% de resistência a {q}") if p1 else []
        return um(f"fica imune a {q}" if p1 == 100 else f"fica sem resistência a {q}" if p1 == 0 else f"fica com {p1}% de resistência a {q}")
    if op == 17:
        m = p2 & 0xFFFF
        return um(("recupera todos os pontos de vida" if p1 >= 100 else f"recupera {p1}% dos pontos de vida") if m == 2 else (f"fica com {p1} ponto{'s' * (p1 != 1)} de vida" if m == 1 else f"recupera {dados(e)} ponto{'s' * (dados(e) != '1')} de vida"))
    if op == 5:
        return um("passa a obedecer ao lançador" if p2 % 1000 in (4, 5) else "fica encantado e passa a lutar ao lado do lançador")
    if op == 241:
        return um("fica sob o controle do lançador")
    if op == 16:
        return um({0: "fica acelerado, com o dobro de ações", 1: "fica acelerado, com o dobro de ações e de ataques", 2: "passa a andar com o dobro da velocidade"}[p2])
    if op == 20:
        return um("fica sob invisibilidade aprimorada" if p2 == 1 else "fica invisível")
    if op == 25:
        return um("fica envenenado e " + {0: "perde 1 ponto de vida por segundo", 1: f"perde {p1}% dos pontos de vida ao longo do efeito", 2: f"perde {p1} ponto{'s' * (p1 != 1)} de vida por segundo", 3: f"perde 1 ponto de vida a cada {p1} segundo{'s' * (p1 != 1)}", 4: f"perde {p1} pontos de vida por rodada"}[p2])
    if op == 78:
        if p2 in DOENCA:
            return um(f"adoece e recebe −{p1} {DOENCA[p2]}")
        return um("adoece e " + {0: "perde 1 ponto de vida por segundo", 2: f"perde {p1} ponto{'s' * (p1 != 1)} de vida por segundo", 3: f"perde 1 ponto de vida a cada {p1} segundo{'s' * (p1 != 1)}", 10: "fica lento"}[p2])
    if op == 98:
        return um({0: "recupera 1 ponto de vida por segundo", 2: f"recupera {p1} ponto{'s' * (p1 != 1)} de vida por segundo", 3: f"recupera 1 ponto de vida a cada {p1} segundo{'s' * (p1 != 1)}"}[p2])
    if op == 60:
        return um(f"tem {p1}% de chance de falhar ao lançar feitiços {({0: 'arcanos', 1: 'divinos', 2: 'natos'})[p2]}")
    if op == 145:
        return um(f"não consegue lançar feitiços {({0: 'arcanos', 1: 'divinos', 2: 'natos'})[p2]}")
    if op == 93:
        return um(f"fica mais cansado ({p1} de fadiga)")
    if op == 101:
        return um(f"fica imune a {IMUNE[p2]}") if IMUNE[p2] else []
    if op == 102:
        return um(f"fica imune a feitiços de nível {p1}")
    if op == 100:
        return um("fica protegido dos ataques de um tipo de criatura")
    if op == 83:
        return um("fica protegido de um tipo de projétil mágico")
    if op == 104:
        return um(f"{'perde' if p1 < 0 else 'ganha'} {abs(p1)} pontos de experiência")
    if op == 105:
        return um(f"perde {p1} peças de ouro" if p2 == 0 else f"fica com {p1} de ouro")
    if op == 106:
        return um(f"recebe {sinal(p1)} no limite de moral" if p2 == 0 else "perde a coragem" if p1 >= 15 else "não perde a coragem")
    if op in (67, 127, 331, 151, 135):
        if op == 67:
            return um(f"ELEinvoca {J['C'].get(e.r, ('',))[0] or 'uma criatura'}@para lutar ao seu lado")
        if op == 151:
            return um(f"assume a forma de {J['C'].get(e.r, ('',))[0] or 'outra criatura'}")
        if op == 135:
            return um("muda de corpo")
        if op == 331 and e.r:
            q = [x.split()[1].lower() for x in J["l"].ler(e.r, "2da").decode("latin1").splitlines()[3:] if len(x.split()) > 1]
            n = lista([J["C"].get(x, ("",))[0] or x for x in q]).replace(" e ", " ou ")
            return um(f"ELEinvoca {p1 or ''} {'criatura' if p1 == 1 else 'criaturas'}: {n}".replace("  ", " "))
        return um("ELEinvoca criaturas para lutar ao seu lado")
    if op in (111, 143, 122):
        return um("recebe na mão uma arma mágica" if op == 111 else "recebe um objeto criado pelo poder")
    if op == 126:
        return um({0: f"anda {'mais depressa' if p1 > 0 else 'mais devagar'}", 1: f"fica com velocidade {p1}", 5: "não consegue sair do lugar" if p1 == 0 else f"anda a {p1}% da velocidade"}[p2])
    if op == 132:
        return um(f"recebe +{p1} na força, na destreza e na constituição")
    if op == 189:
        return um(f"lança feitiços {p1} ponto{'s' * (p1 != 1)} mais depressa")
    if op == 200:
        return um(f"devolve ao autor {p1} níveis de feitiços de nível {p2}")
    if op == 201:
        return um(f"absorve {p1} níveis de feitiços de nível {p2}")
    if op in (204, 202, 205, 223, 226, 227, 228):
        return um(f"fica imune a feitiços de {ESCOLA[p2]}") if op == 204 else um("fica imune a um tipo de feitiço")
    if op == 208:
        return um(f"não cai abaixo de {p1} ponto{'s' * (p1 != 1)} de vida")
    if op == 216:
        return um(f"perde {p1} ní{'vel' if p1 == 1 else 'veis'}")
    if op == 219:
        return um("fica protegido: criaturas bondosas o atacam com −2" if (p1, p2) == (1, 8) else "fica protegido: criaturas malignas o atacam com −2")
    if op == 218:
        return um(f"fica coberto por {p1 or dados(e)} peles que anulam golpes")
    if op == 119:
        return um(f"fica cercado de {p1} imagens ilusórias")
    if op == 120:
        return um("fica imune a armas mágicas" if p2 in (1, 5) else "fica imune a certas armas")
    if op == 209:
        return um("morre se tiver poucos pontos de vida")
    if op == 73:
        return um(f"recebe {sinal(p1)} no dano")
    if op == 134:
        return um("vira pedra")
    if op == 222:
        return um("troca de lugar")
    if op == 235:
        return um("é puxado para perto do lançador" if p2 in (3, 4) else "é arremessado para longe")
    if op == 115:
        return um(f"revela se tem índole {({0: 'maligna', 1: 'neutra', 2: 'boa'})[p2]}")
    if op == 57:
        return um(f"passa a ser {({0x11: 'Leal e Bom', 0x33: 'Caótico e Mau'})[p2]}")
    if op == 233 and p2 in ARMA:
        return um(f"passa a ter {p1} pontos de proficiência em {ARMA[p2]}")
    if op == 165 and e.du <= 2:
        return []  # so o tempo da animacao
    if op == 233:
        return []  # marca interna de estado: a regra vem do efeito ao lado
    if op == 345:
        return um(f"ataca como se a arma fosse +{p1}")
    if op == 367:
        return []
    if op == 82:
        return []
    if op in (177, 283):
        x = J["E"].get(e.r)
        if e.r == "destself" or (x and x.op == 168):
            return um("desaparece (se for criatura invocada ou ilusão)" if p2 == 7 else "desaparece")
        if not x:
            return []
        return [(e._replace(sv=e.sv or x.sv, sb=e.sb or x.sb), t) for _, t in frase(J, x._replace(r=x.r if x.op != 67 or x.r else e.r), N, prof + 1)]
    if op == 326 and p2 == J.get("inchada", 225):
        return []  # a mesma regra com outros numeros, para as criaturas que a dificuldade fortalece: vai numa frase so, no fim
    if op in (146, 148, 326, 333, 232, 272, 248, 249):
        alvo = e.r
        if op in (248, 249):
            x = J["E"].get(e.r)
            return [(f._replace(op=248, t=e.t, du=e.du, sv=f.sv or x.sv, sb=f.sb or x.sb), t + (f" por {tempo(x.du)}" if x.t in (0, 10) and x.du > 0 and x.op not in (12, 146) else "")) for f, t in frase(J, x, N, prof + 1)] if x else []
        if op == 272:
            x = J["E"].get(e.r)
            if x and x.op not in LIGA:
                return [(e._replace(sv=e.sv or x.sv, sb=e.sb or x.sb, sp=x.sp, n=0, lados=0), t + f", a cada {'rodada' if e.p1 == 6 else tempo(e.p1)}") for _, t in frase(J, x, N, prof + 1)]
            alvo = x.r if x else ""
        s = J["S"].get(alvo)
        if not s or prof > 3:
            return []
        nome = nome_de(J, alvo, N)
        if op in (146, 148, 333) and nome and len(s["desc"]) >= 40:
            return um(f"ELElança {nome}@{'sobre si mesmo' if e.al == 1 or (s['h'] and s['h'][-1]['alvo'] in (5, 7)) else 'no alvo'}")
        dentro = junto(J, alvo, N, prof + 1)
        p = J["PR"].get(s["h"][-1]["proj"]) if s["h"] else None
        if p and p["raio"] > 40:  # a peca tem area propria: quem recebe e quem esta nela
            dentro = [(f._replace(al=area(J, s["h"][-1])) if f.al == 2 else f, t) for f, t in dentro]
        if op == 272:
            return [(e._replace(sv=f.sv, sb=f.sb, sp=f.sp, al=f.al, op=272), t + f", a cada {'rodada' if e.p1 == 6 else tempo(e.p1)}") for f, t in dentro]
        if op == 232:
            q = {0: "sempre que ele é atingido", 14: "enquanto a aura estiver ativa"}[e.p2]
            return [(f._replace(al=("", "quem o atingir") if e.p1 == 1 and f.al == 2 else f.al), t if not f.du or f.t not in (0, 10) else t) + ((q,) if 0 else ()) for f, t in dentro]
        return [(f._replace(sv=f.sv or e.sv, sb=f.sb or e.sb, a=min(f.a, e.a), b=max(f.b, e.b), al=e.al if f.al == 2 else f.al), t) for f, t in dentro]
    if op in SIMPLES:
        return um(SIMPLES[op])
    raise KeyError(f"efeito {op} ({p1},{p2},{e.r}) sem frase")


def junto(J, s, N, prof=0, h=-1):
    x = J["S"][s]
    v = x["g"] + (x["h"][h]["ef"] if x["h"] else [])
    return [p for e in v for p in frase(J, e, N, prof)]


def raio(q):
    if q >= 1500:
        return "Toda a área à vista"
    return "Raio de " + num({256: 4}.get(q, max(1, round(q / 57 * 2) / 2))) + f" metro{'s' * (q >= 84)}"


def area(J, h):
    """(texto do cabecalho, sujeito de quem recebe)"""
    p = J["PR"].get(h["proj"])
    if p:
        quem = {0x40: "cada inimigo na área", 0xC0: "cada aliado na área"}.get(p["marca"] & 0xC0, "cada criatura na área")
        return (f"Cone de {num(max(1, round(p['raio'] / 57 * 2) / 2))} metros" if 10 < p["cone"] < 360 else raio(p["raio"])), quem
    if h["alvo"] in (5, 7):
        return "O lançador", "o lançador"
    return ("O ponto escolhido", "quem estiver no ponto") if h["alvo"] == 4 else ("Uma criatura", "o alvo")


def salva(e):
    v = [n for b, n in SALVA if e.sv & b]
    return (v[0] if v else "", e.sb)


def corpo(J, s, N, i):
    """as frases de um nivel do feitico, e o que o cabecalho precisa"""
    h = J["S"][s]["h"][i]
    arq, sujeito = area(J, h)
    grupos = collections.OrderedDict()
    for e, t in junto(J, s, N, 0, i):
        fim = ""
        if "@" in t:
            t, fim = t.split("@")
        if isinstance(e.al, tuple):
            quem = e.al[1]
            arq = e.al[0] if arq == "O lançador" and e.al[0] else arq
        else:
            quem = {1: "o lançador", 3: "cada membro do grupo", 4: "cada criatura da região", 5: "cada criatura fora do grupo", 6: "cada companheiro do lançador", 7: "cada companheiro do alvo", 8: "cada criatura, menos o lançador,", 9: "o lançador"}.get(e.al, sujeito)
        if sujeito == "quem estiver no ponto" and t.startswith("se teletransporta"):
            quem = "o lançador"
        if t.startswith("ELE"):
            quem, t = "o lançador", t[3:]
        limitado = e.t in (0, 3, 10) and e.du < 100 * 7200 and e.op not in (12, 13, 55, 146, 148, 17, 58, 238, 216, 151, 124, 168) and e.du > 0
        fica = (e.t in (1, 4, 7, 8, 9) or e.du >= 100 * 7200) and e.op in (0, 5, 6, 10, 15, 19, 20, 24, 27, 28, 29, 30, 33, 34, 35, 36, 37, 38, 39, 40, 44, 45, 49, 54, 74, 78, 80, 84, 85, 166, 128, 175, 109, 325, 135)
        dur = 0 if not limitado else e.du
        chance = 100 if e.a >= 99 and e.b == 0 else e.a - e.b + 1
        meia = e.op == 12 and bool(e.sp & 0x100)
        if e.op in COM_NIVEL and (e.n > 0 or e.lados > 1):
            quem += f" de nível {e.lados} a {e.n}" if e.n > 0 and e.lados > 1 else f" de nível até {e.n}" if e.n > 0 else f" de nível {e.lados} ou mais"
        k = (quem + "|" + fim, chance, e.b if chance < 100 else 0, salva(e), meia, dur, fica, e.op == 248, e.t in (4, 5) and e.du or 0)
        if e.op == 248 and not dur:
            pass
        v = grupos.setdefault(k, [])
        if t not in v:
            v.append(t)
    frases, durs, sal = [], set(), set()
    com = {(k[3], k[4]) for k in grupos if k[3][0]}
    junta = len(com) == 1 and sum(bool(k[3][0]) for k in grupos) > 1 and all(k[3][0] for k in grupos)
    for (quem, chance, _, (tipo, bonus), meia, dur, fica, golpe, depois), v in grupos.items():
        quem, fim = quem.split("|")
        t = f"{quem} {unir(v)}" + (f" {fim}" if fim else "")
        if golpe:
            t = (f"durante {tempo(dur)}, " if dur else "daí em diante, ") + f"quem for atingido pelos golpes do lançador {unir(v)}"
        elif dur:
            t += f" por {tempo(dur)}"
        elif fica and not golpe:
            t += ", até que o efeito seja removido"
        if chance < 100:
            t = f"em {chance}% das vezes, {t}"
        if depois:
            t = f"{tempo(depois)} depois, {t}"
        if "cada criatura" in quem:
            t = re.sub(FEM, lambda m: m[1][:-1] + "a", t)
        t = t[0].upper() + t[1:] + "."
        if tipo:
            b = f", com {'bônus' if bonus > 0 else 'penalidade'} de {abs(bonus)}," if bonus else ""
            jogada = f" Uma jogada de salvamento contra {tipo}{b} "
            t += "" if junta else jogada + ("reduz o dano à metade." if meia else "evita esse efeito.")
            sal.add("1/2" if meia else "Anula")
        frases.append(t)
        durs.add(dur or ("fica" if fica else 0))
    if junta:
        frases.append(jogada.strip() + (" reduz o dano à metade." if meia else " evita qualquer um desses efeitos."))
    if {k[0].split("|")[0] for k in grupos} == {"o lançador"} and not any("@no alvo" in t or t.startswith("ELE") for _, t in junto(J, s, N, 0, i)):
        arq = "O lançador"
    poupa = [POUPA[e.p2] for e in h["ef"] if e.op in (318, 324) and e.r == s and e.p2 in POUPA and e.a >= 99]
    if poupa:
        frases.append(f"Não afeta {lista(poupa)}.")
    if any(e.op in (318, 324) and e.r == s and e.p2 == 15 and e.a < 99 for e in h["ef"]):
        frases.append("Elfos resistem em 90% das vezes e meio-elfos, em 30%.")
    if any(e.op == 326 and e.p2 == J.get("inchada", 225) for e in h["ef"]) and any(" de nível " in k[0] for k in grupos):
        frases.append("Contra criaturas que a dificuldade do jogo fortalece, esses limites de nível são mais altos.")
    if any(e.op in (318, 324) and e.r == s and e.p2 == 63 for e in h["ef"]):
        frases.append("Quem tem evasão pode escapar por completo.")
    return frases, durs, sal, arq


def descrever(J, s, N):
    x = J["S"][s]
    nome = N.get(s, {}).get("nome") or x["nome"]
    if not x["h"]:
        raise KeyError("feitico sem nivel nenhum")
    faixas = []
    for i, h in enumerate(x["h"]):
        c = corpo(J, s, N, i)
        if not faixas or faixas[-1][1][0] != c[0]:
            faixas.append((h["nivel"], c, h))
    durs, sal = set().union(*(c[1] for _, c, _ in faixas)), set().union(*(c[2] for _, c, _ in faixas))
    h, arq = faixas[-1][2], faixas[-1][1][3]
    n = [d for d in durs if isinstance(d, int) and d]
    alc = "Pessoal" if h["alvo"] in (5, 7) else "Toque" if h["alc"] <= 5 else "Alcance visual do lançador" if h["alc"] >= 100 else f"{num(round(h['alc'] * MEDE * 2) / 2)} metros"
    cab = [nome] + ([f"({ESCOLA[x['esc']]})"] if x["esc"] in ESCOLA and (x["esc"] < 9 or x["tipo"] in (1, 2)) else []) + [""]
    cab += [f"Nível: {x['nivel']}" if x["tipo"] in (1, 2) and 1 <= x["nivel"] <= 9 else "Tipo: poder especial", f"Alcance: {alc}",
            "Duração: " + ("Especial" if len(n) > 1 else tempo(n[0]) if n else "Permanente" if "fica" in durs else "Instantânea"),
            f"Tempo de Lançamento: {max(1, h['vel'])}", f"Área de Efeito: {arq}", "Jogada de Salvamento: " + ("Nenhuma" if not sal else "Especial" if len(sal) > 1 else sal.pop()), ""]
    abre = N.get(s, {}).get("abre", "")
    if len(faixas) == 1:
        txt = faixas[0][1][0]
        corpo_ = " ".join(([abre] if abre else []) + ([] if N.get(s, {}).get("so") else txt))
    else:
        q = faixas if len(faixas) <= 3 else [faixas[0], faixas[-1]]
        corpo_ = (abre + "\n\n" if abre else "") + "\n\n".join(f"{'No' if len(faixas) <= 3 else 'Do'} nível {n}{' em diante' if k == len(q) - 1 else ''}: {' '.join(c[0])}" for k, (n, c, _) in enumerate(q))
        if len(faixas) > 3:
            corpo_ += "\n\nEntre esses níveis, o efeito cresce aos poucos."
    if not faixas[-1][1][0] and not abre:
        raise KeyError("sem nenhuma frase")
    return "\n".join(cab) + "\n" + corpo_


# (efeito principal, de qual feitico do jogo vem o icone)
ICONE = [(151, "spwi416"), (135, "spwi416"), (67, "spwi309"), (331, "spwi309"), (127, "spwi309"), (216, "spwi914"), (124, "spwi402"), (238, "spwi616"), (24, "spwi205"), (5, "spwi104"), (241, "spwi104"), (45, "spwi715"), (109, "spwi715"), (175, "spwi715"), (185, "spwi715"),
         (157, "spwi215"), (74, "spwi106"), (128, "spwi401"), (40, "spwi312"), (39, "spwi116"), (13, "spwi713"), (55, "spwi713"), (25, "sppr411"), (78, "sppr320"), (166, "sppr509"), (102, "spwi406"), (58, "spwi302"), (16, "spwi305"), (20, "spwi206"), (17, "sppr103"),
         (111, "spwi408"), (236, "spwi703"), (38, "sppr211"), (80, "spwi715"), (115, "spwi202"), (68, "spwi402"), (168, "spwi402"), (270, "spwi302"), (235, "spwi204"), (15, "spwi409"), (19, "spwi409"), (49, "spwi409"), (10, "spwi409"), (54, "spwi409"), (233, "sppr214")]
ICONE_DANO = {1: "spwi211", 2: "spwi503", 4: "spwi308", 8: "spwi304", 0x20: "spwi502"}


def icone(J, s, N):
    q = N.get(s, {}).get("icone") or J["S"][s]["ic"]
    if q:
        return J["S"][q[1:]]["ic"] if q.startswith("=") else q
    v = [e for e, _ in junto(J, s, N)]
    for e in v:
        if e.op == 12 and e.p2 >> 16 in ICONE_DANO:
            return J["S"][ICONE_DANO[e.p2 >> 16]]["ic"]
    return next((J["S"][m]["ic"] for op, m in ICONE if any(e.op == op for e in v)), J["S"]["spwi112"]["ic"])


def montar(J, fal, N):
    out, erros = {}, []
    for s, quem in sorted(fal.items()):
        k, dono = classificar(J, s)
        if s.startswith("uv"):
            out[s] = dict(classe="2190 (da EET)")
            continue
        out[s] = dict(classe=k, **({"parte_de": dono} if dono else {}))
        if k != "poder":
            continue
        x = J["S"][s]
        if not x["nome"] and s not in N:
            with contextlib.suppress(KeyError):
                if not any(junto(J, s, N, 0, i) for i in range(len(x["h"]))):
                    falta = sorted({e.r for e in todos(x) if e.op in (272, 248, 249) and e.r and e.r not in J["E"]})
                    out[s] = dict(classe="defeito", falta_eff=falta) if falta else dict(classe="roteiro", parte_de=sorted({b for b, a in J["rot"][s] if a in LANCA}), sem_efeito=True)
                    continue
        try:
            d = descrever(J, s, N) if len(x["desc"]) < 40 else None
        except KeyError as q:
            erros.append(f"{s}: {q.args[0]}")
            continue
        nome = N.get(s, {}).get("nome") or x["nome"] or (x["desc"].split("\n")[0].strip() if len(x["desc"]) >= 40 and len(x["desc"].split("\n")[0]) < 50 else "")
        ic = icone(J, s, N)
        if not nome or nome == "<NO TEXT>":
            erros.append(f"{s}: sem nome")
        if not ic:
            erros.append(f"{s}: sem icone")
        out[s].update(quem=sorted({J['C'][c][0] or c for c in quem})[:3], muda=[q for q, m in (("nome", nome != x["nome"]), ("texto", d is not None), ("icone", ic != x["ic"])) if m], nome=nome, icone=ic, **({"texto": d} if d else {}))
    return out, erros


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--conferir", type=Path)
    ap.add_argument("--lista", nargs="*")
    o = ap.parse_args(argv)
    J, N = ler(o.copia), json.loads(NOMES.read_text(encoding="utf-8")) if NOMES.exists() else {}
    fal = base(o.copia)
    out, erros = montar(J, fal, N)
    erros += [f"{s}: nome para feitico que nao existe" for s in N if s not in J["S"]]
    if o.lista:
        for s in o.lista:
            print("=" * 8, s, out.get(s, {}).get("quem"), out.get(s, {}).get("icone"), "\n" + out.get(s, {}).get("texto", str(out.get(s))))
    if o.json:
        o.json.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if o.conferir and json.loads(o.conferir.read_text(encoding="utf-8")) != out:
        erros.append(f"{o.conferir}: o arquivo nao e mais o que o jogo diz; rode com --json")
    c = collections.Counter(v["classe"] for v in out.values())
    print(f"{len(fal)} incompletos, {len(out)} classificados:", dict(c))
    print(*erros[:400], sep="\n")
    print("erros:", len(erros))
    return int(bool(erros) or len(out) != len(fal))


if __name__ == "__main__":
    sys.exit(main())
