#!/usr/bin/env python3
"""magias_que_valem.py - P336 e P337: o que cada magia que se aprende faz nos niveis 10, 20 e 30, e qual perde em TUDO para outra do mesmo circulo e da mesma lista (so le).

Perde em tudo = a outra tem cada efeito dela com forca, duracao, chance e teste iguais ou melhores, chega tao longe, pega a mesma area (ou maior, sem ferir aliado a mais),
sai tao rapido, e e melhor em pelo menos um ponto, em TODOS os niveis medidos. Um motivo so de nao perder = "quase", com o motivo escrito.
Efeito que a conta nao entende (roteiro, tabela, protecao por nome) so empata com o mesmo efeito: na duvida, NAO acusa.
Dano = total na luta (2 minutos) e o da 1a rodada: soma o pulso da area, o efeito por segundo (272), a carga repetida (333), a arma criada (um golpe por ataque) e os misseis que saem juntos.
Fraca em dano = uma so rival do mesmo circulo, lista e jeito passa dela com folga no total e nao perde na 1a rodada. --regua compara a conta com o dano medido em partida.
NAO conta: os feiticos e imunidades de quem e invocado, dano fora do arquivo da magia, valor de uso fora da luta. Conta, nao partida: quem confirma e o jogo.
Uso: python3 ferramentas/magias_que_valem.py JOGO [--quase] [--ver ARQUIVO] [--dano] [--regua] [--md ARQ]
Saida 1 = ha magia que perde em tudo sem motivo em docs/magias-que-valem-motivos.json ("PIOR|MELHOR").
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import feiticos_iguais as f  # noqa: E402
import magias_iguais as g  # noqa: E402

EET = Path(__file__).resolve().parent.parent
NIVEIS = (1, 10, 20, 30)
SEMPRE = 10 ** 9
LUTA = g.LUTA
JOGO = Path.home() / "Jogos/_prova-congelada"
# dano que UM alvo parado, falhando em tudo, levou do comeco ao fim (partida de 29/12/2026, lancador no nivel 20); as Muralhas de Fogo ficam fora: a parte 11 do 2290 muda o golpe
MEDIDO = {"sppr422": 12, "spwi422": 81, "spwi429": 128, "sppr739": 180, "sppr517": 19, "spwi911": 92, "sppr717": 36, "spwi323": 19, "sppr319": 20}
NO_INIMIGO = {(326, 255, 102)}  # filtro "o alvo e inimigo" (SPLPROT 102, EA 255): para a magia da equipe e sempre verdade
# pagina que o titulo do jogo nao acha sozinho; lida em 29/12/2026
PAGINA = {"spwi435": ("Player's Handbook page 208", "Wall of Fire (Wizard Spell)"), "sppr528": ("Player's Handbook page 286", "Wall of Fire (Priest Spell)"),
          "sppr328": ("Spells and Magic page 164", "Cure Moderate Wounds (Priest Spell)"), "sppr332": ("Faiths & Avatars", "Ice Blade (Priest Spell)"), "sppr221": ("Faiths & Avatars", "Ice Blade (Priest Spell)"),
          "sppr739": ("Player's Handbook", "Regenerate (Priest Spell)")}
POUCO = 0.10  # ganhar so nisto de duracao nao e papel: 84 s contra 78 (Protecao contra os Elementos e Barreira Elemental, 30/12/2026)
CURSO = 0.25  # magia de dano mais que isto abaixo da melhor do circulo: a mesma folga proposta no P342
VER = {206, 318, 321, 324}  # enfeite para quem mede numero, mas protecao de verdade quando cita outra magia
# nome curto do que nao e numero; conferido em gibberlings3.github.io/iesdp/opcodes/bgee.htm (29/12/2026); o que falta aqui sai "efeito N" e entra na conta do fim
NOME = {2: "cura sono", 3: "fúria", 4: "tira a fúria", 5: "encanta", 11: "cura veneno", 13: "mata", 16: "acelera", 20: "invisível", 21: "mais saber", 23: "moral", 24: "medo", 26: "tira maldição",
        32: "ressuscita", 33: "salva morte", 34: "salva varinha", 35: "salva petrificação", 36: "salva sopro", 37: "salva magia", 38: "silêncio", 39: "inconsciente", 40: "lento", 43: "desfaz pedra",
        45: "atordoa", 46: "tira atordoamento", 48: "tira silêncio", 53: "muda a forma", 55: "mata o tipo", 57: "troca o alinhamento", 58: "dissipa", 59: "furtividade", 60: "falha ao lançar",
        63: "infravisão", 65: "embaçado", 69: "indetectável", 71: "troca o sexo", 74: "cega", 75: "cura cegueira", 76: "fraqueza mental", 77: "cura fraqueza mental", 78: "doença", 79: "cura doença",
        80: "surdo", 81: "cura surdez", 83: "imune a projétil", 84: "resiste fogo mágico", 85: "resiste frio mágico", 90: "abrir fechaduras", 91: "achar armadilhas", 92: "bater carteira",
        93: "fadiga", 97: "Força alterada", 100: "protege do tipo", 101: "imune a efeito", 102: "imune a círculo", 106: "moral de fuga", 109: "paralisa", 111: "arma na mão", 112: "tira item",
        115: "revela alinhamento", 116: "tira invisibilidade da área", 117: "mostra o mapa", 120: "imune a arma", 122: "cria item", 123: "tira item", 124: "teletransporta", 125: "abre tranca",
        127: "chama criaturas", 128: "confunde", 129: "ajuda", 130: "bênção", 131: "canto", 132: "força divina", 133: "sorte de luta", 134: "petrifica", 135: "vira criatura", 136: "deixa à vista",
        137: "canto contra", 144: "trava botão", 145: "não lança magia", 150: "acha armadilhas", 153: "santuário", 154: "emaranha", 155: "globo menor", 156: "protege de projétil", 157: "teia",
        158: "graxa", 159: "imagens", 161: "tira medo", 162: "tira paralisia", 163: "movimento livre", 164: "tira embriaguez", 165: "pausa o alvo", 168: "expulsa invocado", 171: "dá poder",
        172: "tira poder", 173: "resiste veneno", 175: "imobiliza", 179: "dano contra tipo", 185: "imobiliza", 188: "magias mais juntas", 189: "lança mais rápido", 190: "rapidez da arma",
        197: "devolve projétil", 200: "desvia círculos", 201: "absorve círculo", 204: "imune a escola", 205: "imune a tipo", 209: "palavra: matar", 210: "palavra: atordoar", 211: "aprisiona",
        212: "liberta", 213: "labirinto", 214: "escolhe magia", 216: "dreno de nível", 217: "palavra: dormir", 219: "defesa contra o tipo", 220: "tira escola", 221: "tira tipo de magia",
        222: "campo de teletransporte", 224: "restaura níveis", 226: "absorve tipo", 230: "tira uma proteção", 231: "para o tempo", 234: "cria contingência", 235: "empurra", 236: "projeta imagem",
        238: "desintegra", 239: "vê longe", 241: "controla", 242: "tira confusão", 250: "mexe nos dados de dano", 257: "cria sequência", 259: "armadilha de feitiço", 261: "recupera magia",
        269: "treme", 273: "limpa zona", 275: "esconder-se", 276: "detectar ilusão", 277: "armar armadilha", 278: "acerto", 301: "mais crítico", 309: "marca do roteiro", 325: "salva tudo",
        329: "segura o veneno", 331: "chama", 334: "expulsa morto-vivo", 335: "sete olhos", 336: "figura dos olhos", 343: "troca de vida", 345: "encanto da arma"}


def media(e):
    return e["p1"] + e["dados"] * (e["lados"] + 1) / 2


def largura(e):
    """fracao das vezes em que o efeito pega (magia que sorteia um entre dez resultados nao soma os dez)"""
    return e.get("pct", 1)


def dura(e):
    return SEMPRE if e["quando"] in (1, 9) or e["dur"] >= 14400 * 5 else e["dur"]


def teste(e):
    """quanto o alvo escapa: 1000 = nao ha teste; senao, a penalidade (ajuste negativo e pior para o alvo)"""
    return 1000 if not e["sv"] else -e["sb"]


RESISTE = ("fogo", "frio", "eletricidade", "ácido", "magia", "fogo mágico", "frio mágico", "corte", "impacto", "perfuração", "projétil")


def golpe(l, d):
    """media do golpe mais forte que a criatura carrega (dados + bonus + dano extra vezes a chance)"""
    o, n = struct.unpack_from("<II", d, 0x2BC)
    out = 0
    for i in range(n):
        x = l.ler(g.res(d[o + 20 * i:o + 20 * i + 8]), "itm")
        if len(x) < 0x72 or not struct.unpack_from("<H", x, 0x68)[0]:
            continue
        h, fx = struct.unpack_from("<I", x, 0x64)[0], struct.unpack_from("<I", x, 0x6A)[0]
        if x[h] not in (1, 2):
            continue
        q, z = struct.unpack_from("<HH", x, h + 0x1E)
        v = x[h + 0x18] * (x[h + 0x16] + 1) / 2 + struct.unpack_from("<h", x, h + 0x1A)[0]
        out = max(out, v + sum(media(e) * largura(e) for e in (g.efeito(x, fx + 48 * (z + k)) for k in range(q)) if e["op"] == 12))
    return out


def criatura(l, nome):
    """{medida: valor} da ficha, tudo em 'maior e melhor'"""
    d = l.ler(nome, "cre")
    if d[:4] != b"CRE ":
        return None
    at = d[0x53]
    c = {"vida": struct.unpack_from("<H", d, 0x26)[0], "nível": max(d[0x234:0x237]), "acerto": 20 - struct.unpack_from("<b", d, 0x52)[0], "armadura": -struct.unpack_from("<h", d, 0x48)[0],
         "ataques": at if at < 6 else at - 5.5, "golpe": golpe(l, d), "salvamentos": -sum(d[0x54:0x59])}
    return {**c, **{f"resistência a {r}": v for r, v in zip(RESISTE, struct.unpack_from("<11b", d, 0x59))}}


def tabela(l, nome):
    """criaturas de uma tabela de invocacao"""
    return sorted({p.lower() for x in l.ler(nome, "2da").decode("latin-1").splitlines()[3:] for p in x.split()[1:] if l.ler(p.lower(), "cre")})


def invoca(l, e):
    """{medida: valor} de quem e chamado, pela pior criatura da lista; None = a conta nao sabe"""
    nomes = [e["res"]] if e["op"] == 67 else tabela(l, e["res"]) if e["op"] == 331 and e["res"] else []
    fs = [x for x in (criatura(l, n) for n in nomes) if x]
    if not fs:
        return None
    n = 1 if e["op"] == 67 else max(1, media(e))
    pior = {m: min(x[m] for x in fs) for m in fs[0]}
    return {**pior, "vida": n * pior["vida"], "quantos": n}


def perfil(efs, nome, vezes=1, chama=lambda e: None):
    """{efeito: {medida: valor}}, tudo em 'maior e melhor para quem lanca'"""
    out, vistos = {}, {}
    for e in efs:
        op, cond = e["op"], tuple(sorted(set(e.get("cond", ())) - NO_INIMIGO))
        if op in VER:
            if e["res"] in ("", nome) or e["res"].startswith(nome[:7]):
                continue
            out.setdefault(("contra magia", op, e["res"], cond), {})["duração"] = dura(e)
            continue
        if op in f.ENFEITE or op in g.SEGUE["saga"] and op not in (111, 122) or op == 146:
            continue
        if op == 12 or op == "arma" or op == 17:
            modo, tipo = (e["p2"] & 0xFFFF, e["p2"] >> 16) if op == 12 else (0, e["p2"])
            k = ("cura" if op == 17 else "arma criada" if op == "arma" else "dano", modo, tipo, cond)
            x = out.setdefault(k, {"força": 0, "já": 0, "teste": 1000, "meio dano": 1})
            t0 = e.get("atraso", 0) + (e["dur"] if e["quando"] in (3, 4, 5) else 0)
            ts = [t0 + t for t in e.get("tempos", (0,)) if t0 + t < LUTA]
            v = media(e) * largura(e) * vezes
            x["força"] += v * len(ts)
            x["já"] += v * sum(t < 6 for t in ts)
            x["teste"] = min(x["teste"], teste(e))
            x["meio dano"] = min(x["meio dano"], 1 if not e["sv"] or e.get("esp", 0) & 0x100 else 0)
            continue
        c = chama(e) if op in (67, 331) else None
        if c:
            x = out.setdefault(("invoca", cond), {})
            for m, v in {**c, "duração": dura(e)}.items():
                x[m] = x.get(m, 0) + v * largura(e) if m in ("vida", "quantos") else min(x.get(m, SEMPRE), v)
            continue
        if op == 25 and e["p2"] in (0, 2, 3):  # veneno: vira o dano do tempo inteiro
            x = out.setdefault(("dano", 0, 32, cond), {"força": 0, "já": 0, "teste": 1000, "meio dano": 1})
            por_s = (e["p1"] if e["p2"] == 2 else 1 / max(1, e["p1"]) if e["p2"] == 3 else 1) * largura(e) * vezes
            x["força"] += por_s * min(e["dur"], LUTA)
            x["já"] += por_s * min(e["dur"], 6)
            x["teste"], x["meio dano"] = min(x["teste"], teste(e)), min(x["meio dano"], int(not e["sv"]))
            continue
        v = media(e)
        fixo = op == 0 and e["p2"] == 16  # armadura que VIRA o numero: menor e melhor
        k = (op, e["p2"], (v > 0) - (v < 0), e["res"] if op in f.COM_NOME or op in (111, 122) else "", cond)
        x = out.setdefault(k, {"força": -SEMPRE, "duração": 0, "teste": -SEMPRE, "chance": 0, "golpes": 0})
        inicio = (e.get("atraso", 0), e["quando"] in (3, 4, 5) and e["dur"])
        vistos.setdefault(k, set()).add(inicio)
        x["golpes"] = len(vistos[k])  # uma vez agora e outra daqui a uma rodada sao dois (Chicote de Khelben)
        x["força"] = max(x["força"], -v if fixo else abs(v))
        x["duração"], x["teste"], x["chance"] = max(x["duração"], dura(e)), max(x["teste"], teste(e)), min(1, x["chance"] + largura(e))
    return out


def misseis(l, ids, p):
    """quantos projeteis saem juntos: os dez do Projetil Magico sao do motor; nos outros, a marca 'multiplos' soma o numero de baixo (IESDP, PRO 0x2C bit 10)"""
    if 69 <= p <= 78:
        return p - 68
    n = 1
    while n < 20 and len(x := l.ler(ids.get(p - n, ""), "pro")) > 0x30 and struct.unpack_from("<I", x, 0x2C)[0] & 0x400:
        n += 1
    return n


def uso(l, ids, nome, d, b):
    """alvo, alcance, area, quem poupa, repeticoes e tempo de execucao"""
    p = struct.unpack_from("<H", d, b + 0x26)[0]
    r, poupa = f.raio(l, ids, p)
    x = l.ler(ids.get(p - 1, ""), "pro") if r else b""
    vezes, ja = max(1, x[0x216]) if x else 1, 1
    if x and struct.unpack_from("<I", x, 0x2C)[0] & 2:
        vezes = 1  # atravessa e bate uma vez em cada um (bit 1); quantas voltas da nao foi medido
    elif x:
        passo = max(1, struct.unpack_from("<H", x, 0x210)[0])  # tiques entre os pulsos, 15 por segundo
        vezes, ja = min(vezes, 1 + (LUTA * 15 - 1) // passo), min(vezes, 1 + 89 // passo)
    return {"alvo": d[b + 0xC], "alcance": struct.unpack_from("<H", d, b + 0xE)[0], "área": r, "poupa": poupa, "vezes": vezes, "já": ja,
            "rapidez": -struct.unpack_from("<H", d, b + 0x12)[0]}


def no_uso(a, b):
    """[motivos] de o uso de A nao ser coberto pelo de B"""
    out, si = [], (5, 7)
    if a["alvo"] in si or b["alvo"] in si:
        if b["alvo"] in si and a["alvo"] not in si and not b["área"]:
            out.append("a outra só vale em quem lança")
        if b["alvo"] in si and a["alvo"] not in si and b["área"]:
            out.append("a outra sai de quem lança")
    elif a["alvo"] == 3 or b["alvo"] == 3:
        out += ["alvo morto"] if a["alvo"] != b["alvo"] else []
    elif b["alcance"] < a["alcance"]:
        out.append("alcance")
    if b["área"] < a["área"]:
        out.append("área")
    if b["área"] and b["poupa"] != "só inimigos" and (not a["área"] or a["poupa"] not in ("", b["poupa"])):
        out.append("a outra pega quem não devia")
    return out + (["repetições"] if b["vezes"] < a["vezes"] else []) + (["rapidez"] if b["rapidez"] < a["rapidez"] else [])


def motivos(a, b, teto=SEMPRE, folga=1):
    """[por que A nao perde de B]; lista vazia = B cobre A inteira. a e b = (perfil, uso); teto = duracao acima da qual tanto faz; folga = parte da duracao de A que ja basta a B"""
    out = no_uso(a[1], b[1])
    for k, x in a[0].items():
        y = b[0].get(k)
        if y is None:
            out.append(("efeito", k))
        else:
            out += [(m, k) for m, v in x.items() if y[m] < (min(v, teto) * folga if m == "duração" else v)]
    return out


def contra(a, b, teto=SEMPRE, folga=1):
    """motivos juntando todos os niveis medidos de A; None = nada para comparar"""
    nvs = [n for n in a if n in b and a[n][0]]
    return list(dict.fromkeys(m for n in nvs for m in motivos(a[n], b[n], teto, folga))) if nvs else None


def parentes(a, b):
    """fazem ao menos uma coisa em comum em algum nivel"""
    return any(set(a[n][0]) & set(b[n][0]) for n in a if n in b)


def pares(ms, m, menor=False, teto=SEMPRE, folga=1):
    """[(pior, melhor, motivos)] da mesma lista, com no maximo um motivo e algum efeito em comum; do mesmo circulo, ou (menor) a melhor de circulo mais baixo.
    Iguais dos dois lados no mesmo circulo = P153, fica fora"""
    out = []
    for a in ms:
        for b in ms:
            if a == b or m[a][0] != m[b][0] or not (m[b][1] < m[a][1] if menor else m[b][1] == m[a][1]) or m[a][0] == 2 and m[b][3] & ~m[a][3] & 0xC0000000:
                continue  # o ultimo: a melhor nao existe para uma das classes da pior
            if not parentes(ms[a], ms[b]):
                continue
            v = contra(ms[a], ms[b], teto, folga)
            if v is not None and len(v) < 2 and (v or menor or contra(ms[b], ms[a], teto, folga) != []):
                out.append((a, b, v))
    return sorted(out)


def dano(ms, nv):
    """{magia: (dano medio na luta inteira, na 1a rodada, 'área' | 'toque' | 'longe')} no nivel; arma criada conta como toque"""
    out = {}
    for n, x in ms.items():
        if nv in x:
            p, u = x[nv]
            golpes = [y for k, y in p.items() if k[0] in ("dano", "arma criada") and k[1] in (0, 3) and not k[3]]
            v, ja = sum(y["força"] for y in golpes) * u["vezes"], sum(y["já"] for y in golpes) * u.get("já", 1)
            if v:
                out[n] = v, ja, "área" if u["área"] else "toque" if u["alcance"] <= 5 or any(k[0] == "arma criada" for k in p) else "longe"
    return out


def fracas(ms, m, nv):
    """[(magia, dano, rival, dano da rival)] a rival mais forte do circulo, da lista e do mesmo jeito (area, toque ou de longe) que passa dela com folga no total e nao perde na 1a rodada:
    golpe na hora nao se mede pela nuvem que leva um minuto"""
    d, out = dano(ms, nv), []
    for n, (v, ja, jeito) in sorted(d.items()):
        xs = [(w, y) for y, (w, z, j) in d.items() if m[y][:2] == m[n][:2] and j == jeito and v < (1 - CURSO) * w and z >= ja]
        if xs:
            out.append((n, v, *reversed(max(xs))))
    return out


def regua(jogo):
    """[frase] das magias em que a conta foge mais de um quarto do que a partida mediu"""
    _l, _m, ms = levantar(jogo, set(MEDIDO))
    d = dano(ms, 20)
    return [f"{n}: a conta diz {d.get(n, (0,))[0]:.0f}, a partida mediu {v}" for n, v in MEDIDO.items() if abs(d.get(n, (0,))[0] - v) > v / 4]


def levantar(jogo, so=None):
    from conferir_magias import ensinadas, levantar as listas, magias
    from lojas_itens import Leitor
    l = Leitor(jogo)
    m = magias(l)
    tem, _ = listas(m, ensinadas(l))
    fora = {x.split()[0].lower() for x in l.ler("hidespl", "2da").decode("latin-1").splitlines()[3:] if "1" in x.split()[1:]}
    ids, ms = f.projeteis(l), {}
    for n in sorted(so or (tem[1] | tem[2]) - fora):
        d, ms[n] = l.ler(n, "spl"), {}
        for nv in sorted({max(1, 2 * m[n][1] - 1), *(x for x in NIVEIS if x >= 2 * m[n][1] - 1)}):
            b = g.habilidade(d, nv)
            if b is not None:
                efs = g.colher(l.ler, "saga", n, nv)
                ms[n][nv] = perfil(efs, n, misseis(l, ids, struct.unpack_from("<H", d, b + 0x26)[0]), lambda e: invoca(l, e)), uso(l, ids, n, d, b)
    return l, m, ms


def faz(p):
    """lista curta do que a magia faz, com numero; devolve (texto, {efeitos sem nome})"""
    out, sem = [], set()
    for k, x in p.items():
        so = " (só em alguns alvos)" if k[-1] else ""
        d = x.get("duração", 0)
        d = "" if d in (0, SEMPRE) else f" por {g.tempo(d)}"
        if k[0] in ("dano", "cura", "arma criada"):
            tipo = g.TIPO_DANO.get(k[2], "?") if k[0] == "dano" else g.TIPO_ARMA.get(k[2], "") if k[0] == "arma criada" else ""
            if k[0] == "dano" and k[1] & 0xFFFF == 1:
                out.append(f"deixa com {x['força']:.0f} de vida" + so)
            elif x["força"]:
                out.append(f"{k[0]} {x['força']:.0f} {tipo}".strip() + so)
        elif k[0] == "invoca":
            out.append(f"chama {x['quantos']:.1f} (vida {x['vida']:.0f}, nível {x['nível']}, golpe {x['golpe']:.0f}){d}{so}")
        elif k[0] == "contra magia":
            out.append("protege de magia ou a tira, pelo nome")
        else:
            nome = g.NUMEROS.get(k[0]) or NOME.get(k[0])
            if not nome:
                sem.add(k[0])
            v = x["força"] if k[0] in g.NUMEROS else 0
            v = -v if k[0] == 0 and k[1] == 16 else v
            sinal = "vira " if k[0] == 0 and k[1] == 16 else "" if not v else "-" if k[2] < 0 else "+"
            out.append(f"{nome or 'efeito %d' % k[0]}{f' {sinal}{v:g}' if v else ''}{d}{so}")
    return "; ".join(dict.fromkeys(out)), sem


# enfeite de outra coisa que a magia faz: so vale como papel dela se ela nao faz mais nada
JUNTO = {"protege de magia ou a tira, pelo nome", "tira embriaguez", "trava botão", "tira poder", "dá poder", "vira criatura", "troca o alinhamento", "troca o sexo", "marca do roteiro", "tira item", "pausa o alvo", "deixa à vista",
         "não lança magia", "falha ao lançar", "fadiga", "arma na mão", "figura dos olhos", "muda a forma", "expulsa invocado", "tira escola", "tira tipo de magia"}
BOM = {"força": "mais forte", "já": "mais forte na 1ª rodada", "duração": "dura mais", "teste": "mais difícil de resistir", "chance": "mais certa", "vida": "chama quem aguenta mais", "golpe": "chama quem bate mais forte",
       "quantos": "chama mais", "nível": "chama quem tem nível maior", "acerto": "chama quem acerta mais", "armadura": "chama quem tem armadura melhor", "ataques": "chama quem ataca mais", **{f"resistência a {r}": f"chama quem resiste mais a {r}" for r in RESISTE}}


def coisa(k):
    """o que o efeito e, sem forca nem alvo: para saber se outra magia do circulo faz o mesmo"""
    return (k[0], k[2]) if k[0] in ("dano", "arma criada") else (k[0],) if isinstance(k[0], str) else (k[0], k[2], k[1] if k[0] in (0, 6, 10, 15, 19, 20, 44, 49, 101, 102, 120) else "")  # nos atributos, p2 separa somar de por o numero


def curto(k, x):
    """o nome do efeito, com o numero e o prazo dele"""
    return faz({k: x})[0].replace(" (só em alguns alvos)", "")


def papel(n, m, ms):
    """(frase, prova?) do que so esta magia faz entre as do mesmo circulo e da mesma lista, ou do que ela faz melhor que TODAS as que fazem o mesmo; ("", False) = nada disso, e e preciso ler"""
    nv = 20 if 20 in ms[n] else max(ms[n])
    p, u = ms[n][nv]
    outras = {y: ms[y][nv] for y in ms if y != n and m[y][:2] == m[n][:2] and nv in ms[y]}
    nome = lambda k: re.sub(r" (por|vira|[-+]?\d).*", "", curto(k, p[k]))  # noqa: E731
    vale = {k: x for k, x in p.items() if curto(k, x)}
    vale = {k: x for k, x in vale.items() if nome(k) not in JUNTO} or vale
    so = [k for k in vale if not any(coisa(k) == coisa(z) for q, _ in outras.values() for z in q)]
    if so:
        return "só ela no círculo: " + "; ".join(dict.fromkeys(curto(k, p[k]) for k in so[:3])), True
    for k, x in vale.items():
        iguais = [(max((q[z] for z in q if coisa(z) == coisa(k)), key=lambda y: y.get("força", y.get("vida", 0))), v) for q, v in outras.values() if any(coisa(z) == coisa(k) for z in q)]
        ganha = [frase for c, frase in BOM.items() if c in x and all(x[c] > y.get(c, -SEMPRE) for y, _ in iguais)]
        ganha += [frase for c, frase in (("área", "área maior"), ("rapidez", "sai mais depressa"), ("alcance", "alcança mais longe")) if all(u[c] > v[c] for _, v in iguais)]
        if u["área"] and u["poupa"] == "só inimigos" and all(v["poupa"] != "só inimigos" for _, v in iguais):
            ganha.append("a única que poupa a equipe")
        if ganha:
            return f"entre as {len(iguais) + 1} do círculo que fazem isto ({nome(k)}): {', '.join(ganha)}", True
    return "", False


def documento(m, ms, livro, ruins, menor, luta, motivo):
    """(linhas do .md, efeitos sem nome, magias a decidir, magias sem papel achado e sem motivo escrito)"""
    marca, sem, abertas, sem_papel = collections.defaultdict(list), set(), [], []
    for xs, frase in ((ruins, "perde em tudo para"), (menor, "perde para a de círculo menor"), (luta, "na mesma luta, perde para")):
        for a, b, _v in xs:
            marca[a].append(f"{frase} {m[b][2]} (`{b}`)")
    for nv in NIVEIS[1:]:
        for n, v, y, w in fracas(ms, m, nv):
            marca[n].append(f"dano {v:.0f} contra {w:.0f} de {m[y][2]} no nível {nv}")
    t = []
    for tipo, titulo in ((1, "Mago"), (2, "Sacerdote, druida e xamã")):
        for nv in range(1, 10):
            ns = sorted((n for n in ms if m[n][:2] == (tipo, nv)), key=lambda n: m[n][2])
            if not ns:
                continue
            t += [f"### {titulo}, {nv}º círculo ({len(ns)})", "", "| Magia | Arquivo | O que faz (no nível 20, ou no primeiro em que se lança) | Livro | O que a conta diz | Decisão |", "|---|---|---|---|---|---|"]
            for n in ns:
                texto, s = faz(ms[n][20 if 20 in ms[n] else max(ms[n])][0])
                sem |= s
                d, diz = motivo.get(n, ""), papel(n, m, ms)[0]
                if not d and not marca[n]:
                    d = f"fica: {diz}" if diz else ""
                    sem_papel += [n] * (not diz)
                if marca[n] and not d:
                    abertas.append(n)
                t.append(f"| {m[n][2]} | {n} | {texto or 'só o que o motor faz'} | {livro.get(n, 'sem página na 2ª edição')} | {'; '.join(marca[n]) or 'nada contra'} | {d or ('a decidir' if marca[n] else 'sem sinal, não lida')} |")
            t.append("")
    return t, sem, abertas, sem_papel


def dito(v):
    if not v:
        return "perde em tudo"
    x = v[0]
    return x if isinstance(x, str) else f"{x[0]} de {x[1]}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--quase", action="store_true")
    ap.add_argument("--dano", action="store_true")
    ap.add_argument("--regua", action="store_true")
    ap.add_argument("--ver")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    if a.regua:
        fora = regua(a.jogo)
        print("\n".join(fora) or f"{len(MEDIDO)} de {len(MEDIDO)} iguais à partida")
        return int(bool(fora))
    l, m, ms = levantar(a.jogo)
    if a.ver:
        for nv, (p, u) in ms[a.ver].items():
            print(nv, u)
            for k, x in p.items():
                print("   ", k, x)
        return 0
    arq = EET / "docs/magias-que-valem-motivos.json"
    motivo = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}
    ps = pares(ms, m)
    ruins = [x for x in ps if not x[2]]
    for x, y, v in ps if a.quase else ruins:
        print(f"{m[x][1]}º {'mago' if m[x][0] == 1 else 'sacerdote'}: {m[x][2]} ({x}) < {m[y][2]} ({y}): {dito(v)}")
    menor = [x for x in pares(ms, m, menor=True) if not x[2]]
    luta = [x for x in pares(ms, m, teto=LUTA, folga=1 - POUCO) if not x[2] and x not in ruins]
    for titulo, xs in (("perde para círculo menor", menor), ("na luta (até 2 min, e com 10% de folga na duração) perde em tudo", luta)):
        for x, y, v in xs:
            print(f"{titulo}: {m[x][2]} ({x}, {m[x][1]}º) < {m[y][2]} ({y}, {m[y][1]}º)")
    if a.dano:
        for nv in NIVEIS[1:]:
            for x, v, y, w in fracas(ms, m, nv):
                print(f"nível {nv}, {m[x][1]}º: {m[x][2]} ({x}) {v:.0f} contra {w:.0f} de {m[y][2]} ({y})")
    if a.md:
        import magias_livro as ml
        livro = {c["arq"]: f"[{c['fonte'] or 'página'}]({ml.SITE}wiki/{ml.urllib.parse.quote(c['titulo'].replace(' ', '_'))})" for c in ml.levantar(a.jogo, ml.PASTA) if c["livro"]}
        livro.update({n: f"[{p}]({ml.SITE}wiki/{ml.urllib.parse.quote(t.replace(' ', '_'))})" for n, (p, t) in PAGINA.items() if n in ms})
        corpo, semnome, abertas, sem_papel = documento(m, ms, livro, ruins, menor, luta, motivo)
        adiv = sorted((n for n in ms if l.ler(n, "spl")[0x25] == 3), key=lambda n: (m[n][0], m[n][1], m[n][2]))
        cab = ["# As magias que valem a pena (P336 e P337)", "", "Gerado por `ferramentas/magias_que_valem.py`; não editar à mão. Conta, não partida.", "",
               f"{len(ms)} magias que se aprendem, {len(livro)} com página no livro. Perdem em tudo para outra do mesmo círculo: {len({x[0] for x in ruins})}. Perdem para uma de círculo menor: {len({x[0] for x in menor})}. "
               f"Só ganham em duração que a luta não usa, ou em menos de 10% dela: {len({x[0] for x in luta})}. Com algum sinal e sem decisão: {len(abertas)}. As outras não têm sinal: a decisão delas é o papel que têm no círculo, tirado da conta (o que só elas fazem, ou no que passam de todas as que fazem o mesmo). Sem papel achado e sem motivo escrito: {len(sem_papel)}.", "",
               "Dano somado por até 2 minutos, como se o alvo ficasse na área até o fim, falhasse no teste e a arma criada acertasse todo golpe: serve para suspeitar, não para condenar. Conferido com a partida: `--regua`.", "",
               f"## Adivinhação ({len(adiv)})", "", "| Magia | Lista | O que faz | Livro |", "|---|---|---|---|",
               *(f"| {m[n][2]} (`{n}`) | {'mago' if m[n][0] == 1 else 'sacerdote'} {m[n][1]}º | {faz(ms[n][max(ms[n])][0])[0]} | {livro.get(n, 'sem página na 2ª edição')} |" for n in adiv), "", "## Todas", ""]
        a.md.write_text("\n".join(cab + corpo), encoding="utf-8")
        print(f"{a.md}: {len(abertas)} a decidir; {len(sem_papel)} sem papel: {" ".join(sem_papel)}; efeitos sem nome: {sorted(semnome)}")
    vazias = [n for n, x in ms.items() if not any(p for p, _u in x.values())]
    sem = [x for x in ruins if f"{x[0]}|{x[1]}" not in motivo]
    print(f"{len(ms)} magias; {len({x[0] for x in ruins})} perdem em tudo; {len({x[0] for x in ps if x[2]} - {x[0] for x in ruins})} quase; {len(vazias)} que a conta nao ve: {' '.join(vazias)}; sem motivo {len(sem)}")
    return int(bool(sem))


if __name__ == "__main__":
    sys.exit(main())
