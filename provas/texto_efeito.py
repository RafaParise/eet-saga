#!/usr/bin/env python3
"""texto_efeito.py - P154 da EET: o que o texto em portugues de cada feitico diz contra o que o arquivo dele faz (so le o jogo; 25/12/2026)

Olha todo feitico que se aprende ou se ganha (classe, kit, dominio, alto nivel, raca). Campos: nivel, alcance, duracao, area, quem a area pega, teste de resistencia,
dano e cura, bonus e estados (sono, medo, cegueira...). Onde os dois lados nao batem sai uma linha; texto_efeito_motivos.json diz o destino de cada uma.
--todos CASOS.json: TODO .spl com texto (31/12/2026: o poder de criatura ficava de fora, e a Rajada Psionica passou errada). Compara duracao, teste, ajuste e resistencia a magia
em tudo o que alguem le na tela (o de cima e o catalogo_poderes.py); o texto que nao aparece em tela nenhuma so e contado. Os destinos vem do CASOS.json.
Uso: python3 texto_efeito.py [--jogo PASTA] [--md TEXTO-CONTRA-EFEITO.md] [--ver ARQUIVO] [--todos CASOS.json [--luta]]      saida 1 = ha linha sem destino, ou por corrigir
"""
import argparse
import json
import re
import struct
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import feiticos_iguais as f  # noqa: E402
import magias_iguais as g  # noqa: E402

RODADA, TURNO, HORA, DIA = 6, 60, 300, 7200
PE = 0.3048
PONTOS_POR_PE = 256 / 15  # medido: "15-ft. radius" = 256 em 58 feiticos
PALAVRA = {"um": 1, "uma": 1, "dois": 2, "duas": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10, "onze": 11, "doze": 12,
           "quinze": 15, "vinte": 20, "metade": 50, "dobro": 2, "dobra": 2, "dobrado": 2, "triplo": 3}


def raso(t):
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()


def cabecalho(t):
    return {raso(k).strip(): v.strip() for k, v in re.findall(r"^[ \t]*([^:\n]{2,30}):[ \t]*(.*)$", t, re.M)}


def corpo(t):
    """o texto sem o nome, a escola e as linhas de rotulo"""
    fim = 0
    for x in re.finditer(r"^[ \t]*(?:N[ií]vel|Esfera|Dom[ií]nio|Alcance|Dura[cç][aã]o|Tempo de \w+|[AÁ]rea de [Ee]feito|Jogada de Salvamento)[ \t]*:.*$", t, re.M):
        fim = x.end()
    return t[fim:].strip()


def metros(s):
    x = re.search(r"(\d+(?:,\d+)?)\s*m(?:etros?)?\b", s)
    return float(x[1].replace(",", ".")) if x else None


# ---------------------------------------------------------------- alcance
def ve_alcance(cab, m):
    """None = bate; senao (texto, arquivo)"""
    s = raso(cab.get("alcance", ""))
    if not s:
        return None
    no_proprio, a = m["alvo"] in (5, 7), m["alcance"]
    aqui = "o próprio conjurador" if no_proprio else "toque" if a <= 5 else f"{a * PE:.0f} metros"
    if s.startswith(("0", "lancador", "o conjurador", "o lancador")):
        ok = no_proprio
    elif s.startswith("toque"):
        ok = not no_proprio and a <= 5
    elif "vis" in s:
        ok = not no_proprio and a >= 25
    elif s.startswith("ilimitado"):
        ok = no_proprio or a >= 90
    elif (n := metros(s)) is not None:
        ok = not no_proprio and abs(n - a * PE) <= max(0.8, 0.12 * n)
    else:
        return None  # especial, nao se aplica
    return None if ok else (cab["alcance"], aqui)


# ---------------------------------------------------------------- duracao
UNID = {"rodada": RODADA, "turno": TURNO, "minuto": TURNO, "hora": HORA, "dia": DIA, "segundo": 1}


def duracao(s, nv):
    """segundos da linha Duracao no nivel nv; 0 = instantanea; inf = permanente; None = nao da para ler"""
    s = raso(s).strip().rstrip(".")
    if s.startswith("inst"):
        return 0
    if s.startswith("perm"):
        return float("inf")
    s = re.sub(r"\b(um|uma|dois|duas|tres|quatro|cinco|seis|dez)\b", lambda x: str(PALAVRA[x[1]]), s)
    pe = re.match(r"(\d+)\s*(rodada|turno|minuto|hora|dia|segundo)s?", s)
    if not pe:
        return None
    base = int(pe[1]) * UNID[pe[2]]
    r = s[pe.end():]
    por = re.match(r"\s*(?:/|por|a cada)\s*(\d+)?\s*nive(?:l|is)", r)
    if por:
        base *= nv // int(por[1] or 1)
        r = r[por.end():]
    mais = re.match(r"\s*(?:\+|e|mais)\s*(\d+)\s*(rodada|turno|minuto|hora|dia|segundo)s?\s*(?:/|por|a cada)\s*(\d+)?\s*nive(?:l|is)", r)
    if mais:
        r = r[mais.end():]
        depois = re.search(r"(?:apos|acima|a partir|depois|alem)\D*(\d+)", r)
        n = nv - (int(depois[1]) - (1 if "partir" in r else 0) if depois else 0)
        base += int(mais[1]) * UNID[mais[2]] * (max(0, n) // int(mais[3] or 1))
        r = "" if depois else r
    teto = re.search(r"max\w*\D*(\d+)\s*(rodada|turno|minuto|hora)", r)
    if teto:
        base = min(base, int(teto[1]) * UNID[teto[2]])
        r = ""
    return base if not re.search(r"\d", r) else None


def no_chao(pro, nv, mago):
    """segundos que a area do projetil fica no chao"""
    if len(pro) < 0x226 or struct.unpack_from("<H", pro, 8)[0] != 3:
        return 0
    marcas, passo, vezes = struct.unpack_from("<I", pro, 0x200)[0], struct.unpack_from("<H", pro, 0x210)[0], pro[0x216]
    if marcas & 0x300:
        vezes = max(1, vezes) * nv if vezes < 2 else vezes * nv
    return passo * (vezes - 1) / 15 if vezes > 1 else 0


def colher_tudo(l, nome, nv):
    """g.colher, seguindo tambem a armadilha armada (252) e os poderes emprestados de Sete Olhos (335)"""
    for e in g.colher(l.ler, "saga", nome, nv):
        yield e
        if e["op"] == 252 and e["res"] or e["op"] == 335 and nome in ("spwi727", "uvw727"):
            for x in g.colher(l.ler, "saga", e["res"], nv):
                yield {**x, "fundo": x["fundo"] + e["fundo"] + 1, "poder": e["op"]}


def efeitos(l, nome, nv, _cache={}):  # noqa: B006
    """g.colher, com o tempo do efeito externo (177 e 283) vindo de quem o chama, que e a regra do motor"""
    k = (id(l), nome, nv)
    if k not in _cache:
        pilha, out = [], []
        for e in colher_tudo(l, nome, nv):
            e = dict(e)
            pilha[e["fundo"]:] = [e]
            pai = pilha[e["fundo"] - 1] if e["fundo"] else None
            if pai and pai["op"] in (177, 283) and e["em"] == "eff":
                e["quando"], e["dur"] = pai["quando"], pai["dur"]
                e["alvo"] = pai.get("alvo", e.get("alvo"))
                e["atraso"] = pai.get("atraso", 0)
            if e["op"] == 333 and e["p1"] > 1:
                e["quando"], e["dur"] = 0, e["p1"] * (e["esp"] or RODADA)  # o intervalo entre as vezes e o campo special; 0 = uma rodada
            if pai and pai["op"] in (146, 148, 326, 232, 333):
                e["feitico"] = pai["res"]
            out.append(e)
        _cache[k] = out
    return _cache[k]


def tempos(fx):
    """{segundos: {efeitos}} dos efeitos que contam; inf = permanente"""
    out = defaultdict(set)
    for e in fx:
        if e["op"] in f.ENFEITE or e["op"] == "arma" or e["em"] == "itm" or e.get("poder") or e["op"] in g.SEGUE["saga"] and e["op"] not in (111, 122, 232, 248, 249, 333):
            continue
        espera = e.get("atraso", 0)
        if e["quando"] in (0, 10):
            out[espera + (e["dur"] / 15 if e["quando"] == 10 else e["dur"])].add(e["op"])
        elif e["quando"] in (3, 4, 5) and e["op"] in (12, 17):
            out[espera + e["dur"]].add(e["op"])
        elif espera and e["quando"] in (1, 9):  # repete a cada rodada: acaba uma rodada depois da ultima vez
            out[espera + RODADA].add(e["op"])
        elif e["quando"] in (1, 9) and e["op"] not in (12, 17, 13, 116, 220, 221, 230, 168, 68, 58, 161, 162, 2, 46, 41, 4, 11, 79, 75, 81, 48, 43, 242, 212, 32, 224, 124, 209, 55, 238, 229, 172, 136, 47, 23, 235):
            out[float("inf")].add(e["op"])
        else:
            out[0].add(e["op"])
    return out


def escreve(s):
    if s == float("inf"):
        return "permanente"
    if s < 3:
        return "instantânea"
    v = [(DIA, "dia"), (HORA, "hora"), (TURNO, "turno"), (RODADA, "rodada")]
    for u, n in v:
        if s % u == 0 and s >= u:
            q = int(s // u)
            return f"{q} {n}{'s' if q > 1 else ''}"
    return f"{s:g} segundos"


def tempos_ditos(c):
    """{segundos} citados na explicacao; -1 = ha tempo por nivel, sorteado ou por extenso que nao da para somar"""
    out = set()
    for x in re.finditer(r"(?:(\d+)|\b(um|uma|dois|duas|tres|quatro|cinco|seis|sete|oito|nove|dez|doze)\b)\s*(rodada|turno|hora|dia|segundo|minuto)s?(\s*(?:/|por|a cada|para cada)[^.,;]{0,20}nive)?", c):
        n = int(x[1]) if x[1] else PALAVRA[x[2]]
        out.add(-1 if x[4] or c[max(0, x.start() - 1):x.start()] == "d" else n * UNID[x[3]])
    return out


def ve_duracao(cab, corpo_, l, nome, projetil, niveis):
    s, ruins = cab.get("duracao", ""), []
    ditos = tempos_ditos(corpo_)
    if not s:
        return None
    for nv in niveis:
        t = duracao(s, nv)
        if t is None:
            return None
        v = tempos(efeitos(l, nome, nv))
        pro = projetil(nv)
        chao = no_chao(pro, nv, True)
        passo = struct.unpack_from("<H", pro, 0x210)[0] / 15 if chao else 0
        finitos = [x for x in v if x != float("inf")]
        maior = max([*finitos, chao], default=0)
        folga = max(RODADA, 0.05 * t) if t not in (0, float("inf")) else RODADA
        if t == float("inf"):
            ok = float("inf") in v or maior == 0
            aqui = maior
        elif t == 0:
            ok, aqui = maior <= RODADA + 2 or -1 in ditos or any(abs(maior - x) <= RODADA for x in ditos), maior
        else:
            ok = abs(maior - t) <= folga or chao and 0.9 * chao - 1 <= t <= chao + passo + maior + 1 or maior == 0 and not chao and float("inf") not in v
            aqui = max(maior, chao + passo if chao else 0) or (float("inf") if float("inf") in v else 0)
        if not ok:
            ruins.append((nv, t, aqui, sorted(v.get(aqui, ()), key=str), any(abs(x - t) <= folga for x in finitos) if t != float("inf") else False))
    if not ruins:
        return None
    return s, "; ".join(f"no {nv}º: texto {escreve(t)}, arquivo {escreve(a)}" for nv, t, a, _o, _q in (ruins[0], ruins[-1])[:len(ruins)]) + (
        " (outro efeito dura o que o texto diz)" if ruins[-1][4] else "") + f" [efeito {', '.join(map(str, ruins[-1][3]))}]"


def ao_lancar(d):
    """prazos dos efeitos que valem ja ao lancar (feature blocks do cabecalho, fora das formas): quem lanca fica imune ao proprio grito, por exemplo"""
    fx, i, q = struct.unpack_from("<I", d, 0x6A)[0], *struct.unpack_from("<HH", d, 0x6E)
    return {struct.unpack_from("<I", d, p + 14)[0] for p in range(fx + 48 * i, min(fx + 48 * (i + q), len(d) - 47), 48)}


def ve_tempo(t, l, nome, projetil, niveis):
    """tempo fixo escrito na explicacao que nenhum efeito tem, em nivel nenhum"""
    c, faz, antes = raso(corpo(t)), set(), ao_lancar(l.ler(nome, "spl"))
    for nv in range(1, 31):
        pro = projetil(nv)
        chao = no_chao(pro, nv, True)
        faz |= {chao, chao + struct.unpack_from("<H", pro, 0x210)[0] / 15, round((chao + struct.unpack_from("<H", pro, 0x210)[0] / 30) / RODADA) * RODADA} if chao else set()
        for e in efeitos(l, nome, nv):
            faz |= {e["dur"] / (15 if e["quando"] == 10 else 1), e.get("atraso", 0) + e["dur"], e.get("atraso", 0) + RODADA if e.get("atraso") else 0}
    falta = sorted({x.group(0) for x in re.finditer(r"\b(?:por|durante|dura|duram|ate|apos|depois de|em) (?:ate )?(\d+|um|uma|dois|duas|tres|quatro|cinco|seis|sete|oito|nove|dez|doze) (rodada|turno|hora|dia|segundo|minuto)s?\b(?!\s*(?:/|por|a cada|para cada|apos|\+|mais))", c)
                    if not any(abs((int(x[1]) if x[1].isdigit() else PALAVRA[x[1]]) * UNID[x[2]] - y) <= max(1.5, 0.05 * y) for y in faz | antes)})
    return (", ".join(falta), "tempos do arquivo: " + (", ".join(escreve(y) for y in sorted({round(y) for y in faz if 3 <= y < DIA * 2})) or "nenhum")) if falta else None


# ---------------------------------------------------------------- area
def ve_area(cab, texto, fx, pro):
    s = raso(cab.get("area de efeito", ""))
    tem = len(pro) >= 0x226 and struct.unpack_from("<H", pro, 8)[0] == 3
    r = struct.unpack_from("<H", pro, 0x206)[0] if tem else 0
    cone = struct.unpack_from("<H", pro, 0x224)[0] if tem and struct.unpack_from("<I", pro, 0x200)[0] & 0x800 else 0
    aqui = (f"cone de {r / PONTOS_POR_PE * PE:.1f} metros, {cone} graus" if cone else f"raio de {r / PONTOS_POR_PE * PE:.1f} metros").replace(".", ",") if r else "um alvo"
    if not r and any(e.get("alvo") in (3, 4, 5, 6, 8) for e in fx if e["op"] not in f.ENFEITE):
        aqui = "o grupo ou o mapa inteiro"
    if not s or s.startswith("especial"):
        return None
    n = metros(s)
    if re.match(r"(uma?|1)\s+(criatura|pessoa|alvo)", s) and n is None or re.match(r"(o )?(lancador|conjurador|sacerdote)", s):
        ok = not r or re.search(r"rai[oa]|area|redor|volta|proxim|perto|metro|cercan|vizinh|em torno", raso(corpo(texto)))
    elif n is not None and re.search(r"raio|cone|esfera|leque", s):
        ok = bool(r) and abs(r / PONTOS_POR_PE * PE - n) <= max(0.8, 0.2 * n)
        ok |= n >= 15 and (r >= 1000 or aqui.startswith("o grupo"))
    else:
        return None
    return None if ok else (cab["area de efeito"], aqui)


TODOS = re.compile(r"(inclu\w+|inclusive|tanto|sejam?)[^.]{0,40}(alia|amig|lancador|companheir)|amigos? (e|ou) inimig|aliados? (e|ou) inimig|inimigos? (e|ou) (alia|amig)|todas as criaturas(?! (afetad|que serao|hostis|inimig|amig|aliad|invocad))|todos (os que|na area|dentro)")
SO_INIMIGO = re.compile(r"(todos os|apenas|somente|so) (os )?inimig|inimigos (do lancador|dentro|na area|no raio|num raio|em um raio|proxim)|nao afeta[^.]{0,30}(alia|amig|grupo)|exceto[^.]{0,30}(alia|amig|grupo)")
SO_ALIADO = re.compile(r"(todos os|apenas|somente) (os )?(alia|membros do grupo|companheir)|aliados (do lancador|dentro|na area|no raio|num raio|em um raio|proxim)|membros do grupo")


def ve_quem(t, pro):
    if len(pro) < 0x226 or struct.unpack_from("<H", pro, 8)[0] != 3:
        return None
    q = struct.unpack_from("<I", pro, 0x200)[0] >> 6 & 3
    c = raso(corpo(t))
    c = re.sub(r"(atacando|atacar|entre|mesmo|distingu\w+) (amig|alia|inimig)\w+ (e|ou) (amig|alia|inimig)\w+", "", c)
    diz = {n for n, er in (("todos", TODOS), ("só inimigos", SO_INIMIGO), ("só aliados", SO_ALIADO)) if er.search(c)}
    aqui = ("todos", "só inimigos", "todos", "só aliados")[q]
    return None if not diz or aqui in diz else (" / ".join(sorted(diz)), aqui)


# ---------------------------------------------------------------- teste de resistencia
CONTRA = {"contra magia": r"feitic|magia|encant", "contra sopro": r"sopro", "contra morte": r"morte|paralis|venen", "contra varinha": r"varinh|cajad|bast", "contra petrificação": r"petrific|polimorf|metamorf"}


# a linha "Jogada de Salvamento: Sopro anula" diz contra o que e sem a palavra "contra"
NA_LINHA = {"contra magia": r"feitic|magia", "contra sopro": r"sopro", "contra morte": r"morte|paralis|venen", "contra varinha": r"varinh|cajad|bast", "contra petrificação": r"petrific|polimorf|metamorf"}


def ve_teste(cab, t, m):
    s, c = raso(cab.get("jogada de salvamento", "")), raso(corpo(t))
    tem, aqui = m["resiste"], g.resiste(m)
    if s:
        nenhum = s.startswith(("nenhum", "nao"))
        if nenhum and tem:
            return cab["jogada de salvamento"], aqui
        if not nenhum and not tem:
            return cab["jogada de salvamento"], aqui
        if re.match(r"(1/2|metade)|.*metade", s) and tem and not m["metade"]:
            return cab["jogada de salvamento"], aqui
        linha = {n for n, er in NA_LINHA.items() if re.match(rf"(?:contra )?(?:{er})", s)}
        if linha and not linha <= tem:
            return cab["jogada de salvamento"], aqui
    c = " ".join(x for x in re.split(r"(?<=[.;\n])", c) if not re.search(r"nao ha|sem direito|(bonus|penalidade|\+\s*\d+)[^.]{0,40}(jogadas?|testes?|salvamentos?)|salvamentos? contra[^.]{0,40}(aument|recebe|ganha|melhor)|jogadas de", x))
    ditos = {n for n, er in CONTRA.items() if re.search(rf"salvamento[^.]{{0,25}}contra (?:\w+ )?(?:{er})", s + ". " + c)}
    if ditos and ditos != tem:
        return "; ".join(sorted(ditos)), aqui
    if tem and not s and not re.search(r"salvamento|salvaguarda|resist", c):
        return "não fala em teste", aqui
    return None


def ve_ajuste(t, fx):
    v = {e["sb"] for e in fx if e["sv"] and e["sb"] and e["op"] not in f.ENFEITE}
    # so vale o numero da frase que fala do teste: o "4" de "4 rodadas" nao e o ajuste
    c, falta = numeros(" ".join(x for x in re.split(r"(?<=[.;\n])", raso(t)) if re.search(r"salva|teste|resist|penalidade|bonus|redutor", x))), []
    for x in sorted(v):
        if abs(x) not in c and abs(x) < 20:
            falta.append(x)
    return ("não diz", "ajuste no teste: " + ", ".join(f"{x:+d}" for x in falta)) if falta else None


# ---------------------------------------------------------------- resistencia a magia
RM = r"resistencia (?:a|contra) magia"
RM_NAO = re.compile(RM + r"[^.]{0,40}(nao (?:interfere|afeta|o para|impede|vale|protege|barra)|(?:e|sao) ignorad)|(?:ignora|nao (?:ha|permite))[^.]{0,20}" + RM)
RM_SIM = re.compile(RM + r"[^.]{0,20}(pode (?:deter|impedir|anular|barrar)|vale contra)|afetad\w+ por " + RM)


def ve_rm(t, d, b):
    """o texto diz que a resistencia a magia barra (ou nao) o feitico; no arquivo, o byte 13 de cada efeito: bit 0 ligado = barra"""
    c = raso(corpo(t))
    nao, sim = RM_NAO.search(c), RM_SIM.search(c)
    if bool(nao) == bool(sim):
        return None
    q, i = struct.unpack_from("<HH", d, b + 0x1E)
    fx = struct.unpack_from("<I", d, 0x6A)[0]
    es = [d[p:p + 48] for p in range(fx + 48 * i, fx + 48 * (i + q), 48)]
    barra = {bool(e[13] & 1) for e in es if e[2] != 1 and struct.unpack_from("<H", e)[0] not in f.ENFEITE}
    if not barra or bool(sim) in barra:
        return None
    return (nao or sim)[0], "a resistência à magia " + ("barra" if nao else "não barra")


# ---------------------------------------------------------------- numeros
def numeros(t):
    v = {int(x) for x in re.findall(r"\d+", t)}
    return v | {PALAVRA[x] for x in re.findall(r"[a-z]+", t) if x in PALAVRA}


def dados(t):
    out = set()
    for n, d, k in re.findall(r"\b(\d+)\s*d\s*(\d+)(?:\s*([+-]\s*\d+)(?!\s*(?:d\s*\d|por|/|rodada|turno))\b)?", t):  # "+12 de dano": o d de "de" nao e dado (01/01/2027, 35 linhas falsas)
        out.add((int(n), int(d), int(re.sub(r"\s", "", k)) if k else 0))
    out |= {(1, int(n), 0) for n in re.findall(r"\bde 1 a (\d+) pontos", t)}
    return out


def golpes(l, nome, niveis):
    """{nivel: {(dados, lados, mais)}} de dano, cura e golpe de arma criada"""
    out = {}
    for nv in niveis:
        v = set()
        for e in efeitos(l, nome, nv):
            if e["op"] == 12 and e["p2"] & 0xFFFF in (0, 3) or e["op"] in (17, 18, "arma", 25, 331, 127) or e["op"] in (0, 44, 10, 15, 19, 49, 6, 54, 278, 98, 23, 119, 218, 73, 216):
                if e["dados"] and e["lados"]:
                    v.add((e["dados"], e["lados"], e["p1"] if e["op"] in (12, 17, 18, "arma") else 0))
                elif e["op"] in (12, 17, 18, "arma") and e["p1"] and not (e["op"] == 17 and e["p1"] >= 100) and e.get("chance", (0, 100)) == (0, 100):
                    v.add((0, 0, abs(e["p1"])))
        out[nv] = v
    return out


def ve_dado(t, l, nome, niveis):
    """dado escrito que o arquivo nao rola em nivel nenhum; dado do arquivo que o texto nao diz"""
    c = raso(corpo(t))
    diz, faz = dados(c), golpes(l, nome, range(1, 31))
    por_nivel = re.search(POR_NIVEL + "|metade do nivel|igua(?:l|is) ao nivel", c)
    todos = set().union(*faz.values())
    lados = {(d, k) for _n, d, k in todos}
    c2 = re.sub(r"\d+\s*d\s*\d+\s*(?:\+\s*\d+\s*)?(rodada|turno|hora|dia|segundo|criatura|mort|verme|dado|dv|inimig|pessoa|monstro|rato|lobo|sombra|alvo|animal|animais|imagen|ponto\w* de (?:forca|destreza|carisma))\w*", lambda x: "" if not x[1].startswith("ponto") else x[0], c)
    diz, ditos = dados(c2), dados(c)
    sorteio = defaultdict(set)
    for nv in niveis:
        for e in efeitos(l, nome, nv):
            if e.get("chance", (0, 100)) != (0, 100):
                sorteio[e["op"]].add(abs(e["p1"]))
    por_chance = lambda x: any({x[0] + x[2], x[0] * x[1] + x[2]} <= v for v in sorteio.values())  # noqa: E731
    mais = {(x[0] + y[0], x[1], x[2] + y[2]) for x in todos for y in todos if x[1] == y[1] or not y[1]} | {(x[0] // 2, x[1], x[2]) for x in todos}
    diz = {x for x in diz if not por_chance(x)}
    a = sorted(x for x in diz if x not in todos and x not in mais and not (por_nivel and (x[1] in {d for d, _ in lados})))
    escritos = {d for _n, d, _k in diz}
    ns = numeros(c)
    b = sorted(x for x in faz[20] if x[1] and x not in ditos and x[1] > 2 and not (por_nivel and x[1] in escritos) and x[1] > 1 and not any(x == (y[0] + k * z[0], y[1], y[2] + k * z[2]) or x == (y[0] - z[0], y[1], y[2] - z[2]) for y in ditos for z in ditos | todos for k in (0, 1) if z[1] == y[1]) and not {x[0] + x[2], x[0] * x[1] + x[2]} <= numeros(c))
    fixo = sorted(x[2] for x in faz[20] if not x[1] and x[2] not in ns and x[2] < 200 and not por_nivel)
    if not a and not b and not fixo:
        return None
    w = lambda x: g.dado(*x)  # noqa: E731
    return ", ".join(map(w, a)) or ("não diz" if not diz else ", ".join(map(w, sorted(diz)))), ", ".join([*map(w, b), *map(str, fixo)]) or ", ".join(map(w, sorted(faz[20]))) or "sem dado nenhum"


POR_NIVEL = r"(?:por|/|a cada|para cada|cada)[^.]{0,30}nive"
BONUS = {0: "CA", 54: "chance de acerto", 278: "chance de acerto", 73: "dano", 325: "testes de resistência", 33: "teste contra morte", 34: "teste contra varinha", 35: "teste contra petrificação",
         36: "teste contra sopro", 37: "teste contra magia", 44: "Força", 10: "Constituição", 15: "Destreza", 19: "Inteligência", 49: "Sabedoria", 6: "Carisma", 22: "sorte", 1: "ataques",
         27: "resistência a ácido", 28: "resistência a frio", 29: "resistência a eletricidade", 30: "resistência a fogo", 84: "resistência a fogo mágico", 85: "resistência a frio mágico",
         86: "resistência a corte", 87: "resistência a impacto", 88: "resistência a perfuração", 89: "resistência a projéteis", 31: "resistência a dano mágico", 166: "resistência à magia",
         119: "imagens", 218: "peles", 216: "níveis drenados", 23: "moral", 126: "movimento", 176: "movimento", 21: "saber", 59: "furtividade", 90: "arrombar", 91: "armadilhas", 92: "furtar"}
IMUNIDADE = {27, 28, 29, 30, 84, 85, 86, 87, 88, 89, 31, 166}


def ve_bonus(t, l, nome, niveis):
    c = raso(corpo(t))
    ns, falta = numeros(c), {}
    escala = re.search(POR_NIVEL, c)
    tudo, sorteio = {}, defaultdict(set)
    ditos = [set(range(a + k, a * d + k + 1)) for a, d, k in dados(c)] + ([set(range(2, 9))] if "de duas a oito" in c else [])
    for nv in niveis:
        for e in efeitos(l, nome, nv):
            if e["op"] in BONUS and not (e["em"] == "itm" and e["quando"] == 2) and e["p1"]:
                tudo.setdefault(e["op"], set()).add((e["p1"], e["p2"]))
                if e.get("chance", (0, 100)) != (0, 100):
                    sorteio[e["op"]].add(abs(e["p1"]))
    for op, vs in tudo.items():
        for p1, p2 in sorted(vs):
            n = abs(p1)
            if n in ns or any(n in x and sorteio[op] | {n} <= x for x in ditos) or op in IMUNIDADE and (n >= 100 and re.search(r"imun|total|complet|invulner|absorv", c) or 100 + p1 in ns) or escala and len(vs) > 1:
                continue
            if op in (126, 176) and re.search(r"moviment|velocidad|lent|rapid|desloc", c) or op == 1 and re.search(r"ataque", c):
                continue
            falta.setdefault(BONUS[op], set()).add(f"vira {p1}" if p2 == 1 and op != 0 or p2 == 16 and op == 0 else f"{p1:+d}" + ("%" if p2 == 2 and op != 0 else ""))
    return ("não diz", "; ".join(f"{k} {', '.join(sorted(v))}" for k, v in sorted(falta.items()))) if falta else None


# estado -> (efeitos que causam, efeitos que curam, palavras)
ESTADO = {"sono": ((39,), (2,), r"inconscien|dorm|durm|parad[oa]|sono|desmai|desacord|derrub|cair|\bcai|queda|nocaut|incapacit|\bchao|arremess|desequil|indefes"), "atordoamento": ((45, 210), (46,), r"atordo|estonte|tont"), "lentidão": ((40,), (41,), r"lent|metade d[ea]|vagar|velocidade (diminu|reduz)|retard"),
          "rapidez": ((16, 317), (), r"veloc|aceler|rapid|agil"), "medo": ((24,), (23, 161), r"medo|panic|fug|fog|aterror|amedront|horror|terror|apavor|assust"),
          "encantamento": ((5, 241), (), r"encant|enfeit|control|domin|domest|obedec|charme|amig"), "fúria": ((3,), (4,), r"furi|enfurec|berserk|enlouquec|frenes|atacar? "),
          "cegueira": ((74,), (75,), r"ceg"), "surdez": ((80,), (81,), r"surd|ensurdec"), "silêncio": ((38,), (48,), r"silen|mud|falar|\bfala"),
          "paralisia": ((109, 175, 185), (162,), r"paralis|imobil|prend|pres[oa]|congel|segur|imove"), "petrificação": ((134,), (43,), r"petrif|pedra"), "morte": ((13, 55, 209, 238), (), r"mort|mata|morr|destru|desinteg|anquil|aniquil|elimin"),
          "confusão": ((128,), (242,), r"confus|confund|aleator"), "invisibilidade": ((20,), (116, 136, 47), r"invis|desaparec|esconde|sombras"), "teia": ((157,), (), r"teia|pres|grud|prend"),
          "emaranhar": ((154,), (), r"emaranh|enred|sair do lugar|prend|pres|imobil|raiz|vinha"), "labirinto": ((213,), (), r"labirint"), "aprisionamento": ((211,), (212,), r"aprision|pres"),
          "veneno": ((25,), (11,), r"venen|toxic|peconh"), "doença": ((78,), (79,), r"doen|adoec|enferm|prag|infect|apodrec|infest"), "drenar nível": ((216,), (224,), r"nive|dren"),
          "dano": ((12, "arma", 333), (), r"dano|fer|mord|perde|\d+d\d+"), "cura": ((17,), (), r"cura|recuper|restaur|regener|ganha|pontos de vida|\bpv\b|saude"), "invocação": ((67, 331, 127), (68,), r"invoc|conjur|cham|cri|convoc|surg|anim|apare"),
          "falha de feitiço": ((60, 145), (), r"falh|lancar|feitic|conjur"), "regeneração": ((98,), (), r"regener|recuper|cura"), "santuário": ((153,), (), r"santu|invis|ignor|desperceb|atac"),
          "teleporte": ((124,), (), r"tele|transport|porta|salt")}


def ve_estado(t, l, nome, niveis):
    c = raso(t)
    ops, cita = set(), set()
    for nv in niveis:
        for e in efeitos(l, nome, nv):
            ops.add(e["op"])
            if e["op"] in (101, 261, 337, 169, 240, 267, 296, 321):
                cita.add(e["p2"])
    falta = [k for k, (causa, _c, er) in ESTADO.items() if ops & set(causa) and not re.search(er, c)]
    return ("não fala em " + ", ".join(falta), "o arquivo faz") if falta else None


# frase que promete o estado (e nao a cura nem a imunidade)
PROMETE = {"sono": r"(cai\w*|fica\w*|deixa\w*)[^.]{0,20}(inconscien|dorm|desacord)", "atordoamento": r"(fica\w*|deixa\w*|sera\w*|sao|e) atordoad", "lentidão": r"(fica\w*|deixa\w*) lent|reduz\w* a velocidade",
           "medo": r"(foge|fogem|fugir|entra\w* em panico|fica\w* (com medo|aterroriz|amedront|apavor))", "cegueira": r"(fica\w*|deixa\w*|sera\w*|e|sao) ceg[oa]", "surdez": r"(fica\w*|deixa\w*|sera\w*) surd|ensurdec",
           "silêncio": r"(fica\w*|deixa\w*|sera\w*) (silenciad|mud)", "paralisia": r"(fica\w*|deixa\w*|sera\w*|e|sao) (paralisad|imobilizad)", "petrificação": r"(transforma\w*|vira\w*)[^.]{0,20}(pedra|estatua)",
           "morte": r"(morre\w*|mata|mata\w* instant|e destruid)", "confusão": r"(fica\w*|deixa\w*) confus", "veneno": r"(fica\w*|e|sao|sera\w*) envenenad", "doença": r"(fica\w*|contrai\w*)[^.]{0,15}doen",
           "drenar nível": r"(perde\w*|dren\w*)[^.]{0,25}nive(l|is)", "invisibilidade": r"(fica\w*|torna\w*|deixa\w*)[^.]{0,20}invisive"}


def ve_promessa(t, l, nome, niveis):
    c, ops, cita = raso(corpo(t)), set(), set()
    for nv in niveis:
        for e in efeitos(l, nome, nv):
            ops.add(e["op"])
            if e["op"] in (101, 261, 337):
                cita.add(e["p2"])
    if ops & {67, 127, 331, 111, 122, 135, 232, 248, 249, 341, 342, 402}:  # criatura, arma ou forma criada: o estado mora nela
        return None
    falta = []
    for k, er in PROMETE.items():
        causa, cura, _ = ESTADO[k]
        if re.search(r"\b(?:" + er + ")", c) and not (ops | cita) & {*causa, *cura}:
            falta.append(k)
    return ("promete " + ", ".join(falta), "o arquivo não faz") if falta else None


FORMA = {"forca": (0x238, "B"), "destreza": (0x23C, "B"), "classe de armadura base": (0x46, "h")}
RESISTE_FORMA = {"fogo": 0x59, "frio": 0x5A, "eletricidade": 0x5B, "acido": 0x5C, "magia": 0x5D, "corte": 0x60, "esmagamento": 0x61, "perfuracao": 0x62, "projeteis": 0x63}


def ve_forma(t, l, nome):
    """a ficha escrita no texto (Forca: 18, Resistencia a Frio: 75%) contra a criatura em que ele vira"""
    c = raso(t)
    if "classe de armadura base" not in c:
        return None
    fx = efeitos(l, nome, 20)
    cre = next((x for e in fx if e["op"] == 135 and e["res"] and len(x := l.ler(e["res"], "cre")) > 0x2D4), b"")
    if not cre:
        return "ficha de forma", "sem criatura"
    ruim, faz = [], []
    for k, (o, tipo) in FORMA.items():
        x = re.search(rf"^{k}:\s*(-?\d+)", c, re.M)
        if x and int(x[1]) != (v := struct.unpack_from("<" + tipo, cre, o)[0]):
            ruim.append(f"{k} {x[1]}")
            faz.append(f"{k} {v}")
    itens = defaultdict(int)  # o que a arma da forma soma enquanto empunhada
    for e in fx:
        if e["em"] == "itm" and e["quando"] == 2 and e["op"] in BONUS:
            itens[e["op"]] += e["p1"]
    soma = {"fogo": 30, "frio": 28, "eletricidade": 29, "acido": 27, "magia": 166, "corte": 86, "esmagamento": 87, "perfuracao": 88, "projeteis": 89}
    for k, o in RESISTE_FORMA.items():
        x = re.search(rf"resistencia (?:a|ao|a) {k}:\s*(-?\d+)", c)
        v = struct.unpack_from("<b", cre, o)[0] + itens[soma[k]]
        if (int(x[1]) if x else 0) != v:
            ruim.append(f"{k} {x[1] + '%' if x else 'não diz'}")
            faz.append(f"{k} {v}%")
    return ("; ".join(ruim), "; ".join(faz)) if ruim else None


def ve_nivel(cab, d, m, nome):
    s = cab.get("nivel", "")
    if not re.fullmatch(r"\d+", s):
        return None
    n = struct.unpack_from("<I", d, 0x34)[0]
    return None if int(s) == n else (s, str(n))


CAMPOS = ("outro feitiço", "nível", "alcance", "duração", "tempo na explicação", "forma", "área", "quem pega", "teste", "ajuste do teste", "resistência à magia", "dano e cura", "bônus", "estado", "promessa")


def projetil_de(l, ids, d, nv):
    b = g.habilidade(d, nv) if len(d) > 0x72 else None
    p = struct.unpack_from("<H", d, b + 0x26)[0] if b is not None else 0
    return l.ler(ids.get(p - 1, ""), "pro") if p > 1 else b""


def comparar(l, ids, nome, texto):
    """{campo: (o que o texto diz, o que o arquivo faz)} so dos campos que nao batem; None = sem habilidade"""
    d = l.ler(nome, "spl")
    if g.habilidade(d, 20) is None:
        return None
    nv = struct.unpack_from("<I", d, 0x34)[0]
    cedo = max(1, 2 * nv - 1) if struct.unpack_from("<H", d, 0x1C)[0] in (1, 2) else 1
    o, q = struct.unpack_from("<IH", d, 0x64)
    formas = [struct.unpack_from("<H", d, o + 40 * h + 0x10)[0] for h in range(q)]
    cedo = max(cedo, *(x - 1 for x in formas[1:2]), 1)  # a primeira forma vale para todo nivel abaixo da segunda
    niveis = sorted({min(cedo, 20), *(x for x in (10, 15, 20) if x > cedo)})
    projetil = lambda x: projetil_de(l, ids, d, x)  # noqa: E731
    b, m, cab = g.habilidade(d, 20), g.medir(l.ler, "saga", nome, 20), cabecalho(texto)
    fx = efeitos(l, nome, 20)
    golpe = [e for e in fx if e["op"] == 12 and e["p2"] & 0xFFFF == 0]
    m["metade"] |= any(e["sv"] for e in golpe) and any(not e["sv"] for e in golpe)  # metade a moda antiga: um golpe que nao se evita e outro, igual, que o teste anula
    pro = projetil(20)
    dentro = [q for x in sorted({e["feitico"] for e in fx if e.get("feitico")}) if len(q := projetil_de(l, ids, l.ler(x, "spl"), 20)) >= 0x226 and struct.unpack_from("<H", q, 8)[0] == 3]
    if not (len(pro) >= 0x226 and struct.unpack_from("<H", pro, 8)[0] == 3) and dentro:
        pro = max(dentro, key=lambda x: struct.unpack_from("<H", x, 0x206)[0])
    v = {"nível": ve_nivel(cab, d, m, nome), "alcance": ve_alcance(cab, m), "duração": ve_duracao(cab, raso(corpo(texto)), l, nome, projetil, niveis), "tempo na explicação": ve_tempo(texto, l, nome, projetil, niveis), "forma": ve_forma(texto, l, nome), "área": ve_area(cab, texto, fx, pro),
         "quem pega": ve_quem(texto, pro), "teste": ve_teste(cab, texto, m), "ajuste do teste": ve_ajuste(texto, fx), "resistência à magia": ve_rm(texto, d, b), "dano e cura": ve_dado(texto, l, nome, niveis),
         "bônus": ve_bonus(texto, l, nome, niveis), "estado": ve_estado(texto, l, nome, niveis), "promessa": ve_promessa(texto, l, nome, niveis)}
    return {k: x for k, x in v.items() if x}


def alvos(l, m, tem, esconde):
    """{feitico: (nome, texto, aprende?)}: os que se aprendem e os que uma tabela de classe, kit, dominio, raca ou alto nivel da"""
    livre = (tem[1] | tem[2]) - esconde | {"spwi124", "spwi222", "spwi723"}
    out = {}
    for n in l.nomes("spl"):
        d = l.ler(n, "spl")
        if len(d) > 0x72 and (nome := l.txt(struct.unpack_from("<i", d, 8)[0])) and nome != "<NO TEXT>" and len(t := g.descricao(l, n)) > 60:
            out[n] = (nome, t, n in livre)
    c2 = f.citados(l, "2da", set(out))
    return {n: x for n, x in out.items() if x[2] or set(c2.get(n, [])) - {"hidespl", "wildmag", "speldesc", "splautos"}}


DE_TODOS = ("duração", "tempo na explicação", "teste", "ajuste do teste", "resistência à magia")
LUTA = ("outro feitiço", "dano e cura", "bônus", "estado", "promessa")  # 01/01/2027: centenas de linhas sem destino na leva 20; so com --luta ate a triagem acabar, senao o portao da leva para


def de_outro(todos):
    """{feitico: titulo}: a descricao abre com o nome de OUTRO feitico (a Batida de Asas mostra a Nao Deteccao); os numeros podem ate coincidir, e por isso o titulo se confere a parte"""
    nomes = {f.sem_enfeite(nome) for nome, _t, _a in todos.values()} - {""}
    out = {}
    for n, (nome, t, _ap) in todos.items():
        titulo = (t.strip().splitlines() or [""])[0].strip()
        if f.sem_enfeite(titulo) in nomes - {f.sem_enfeite(nome)}:
            out[n] = titulo
    return out


def so_entrega(fx):
    """botao de escolha (o livro do bruxo, o segredo do bardo): abre a lista, da ou gasta um feitico e mais nada; o texto e o do feitico dado, comparado la"""
    ops = {e["op"] for e in fx if e["op"] not in f.ENFEITE} - {146}  # 146 lanca outro feitico, e o efeitos() ja traz o que ele faz: a porta das vagas (componente 2870 do EET)
    return bool(ops) and ops <= {171, 172, 214}


def de_todos(l, jogo, lidos):
    """{feitico: (nome, texto, aprende?)} de todo .spl com texto que aparece em alguma tela, e a conta dos outros"""
    import catalogo_poderes as cp
    import poderes_textos as pt
    visto = {x[0] for x in cp.montar(pt.ler(jogo))[0]} | set(lidos)
    out, conta = {}, Counter()
    for n in l.nomes("spl"):
        d = l.ler(n, "spl")
        if len(d) <= 0x72 or len(t := g.descricao(l, n)) <= 20:
            conta["sem texto"] += 1
        elif n not in visto:
            conta["texto que não aparece em tela nenhuma"] += 1
        elif so_entrega(efeitos(l, n, 20)):
            conta["botão que só entrega outro feitiço"] += 1
        else:
            out[n] = (l.txt(struct.unpack_from("<i", d, 8)[0]), t, n in lidos)
    return out, conta


class Original:
    """os tres jogos originais: diz se a mesma divergencia ja vinha de la, ou que lado mudou"""

    def __init__(self):
        from lojas_itens import Leitor
        self.jogos = []
        for pasta in ("Baldur's Gate II Enhanced Edition", "Icewind Dale Enhanced Edition"):
            l = Leitor(g.EET / pasta)
            nomes = defaultdict(list)
            for n in l.nomes("spl"):
                d = l.ler(n, "spl")
                if len(d) > 0x72 and len(l.txt(struct.unpack_from("<i", d, 0x50)[0])) > 60:
                    nomes[f.sem_enfeite(l.txt(struct.unpack_from("<i", d, 8)[0]))].append(n)
            self.jogos.append(("BG2" if "Gate" in pasta else "IWD1", l, f.projeteis(l), nomes))

    def achar(self, arquivo, nome):
        """[(jogo, leitor, projeteis, arquivo de la)], do mais parecido ao menos"""
        out, s = [], f.sem_enfeite(nome)
        for j, l, ids, nomes in self.jogos:
            v = nomes.get(s, [])
            if v:
                out.append((j, l, ids, arquivo if arquivo in v else next((x for x in v if x[:4] == arquivo[:4]), v[0])))
        return sorted(out, key=lambda x: x[3] != arquivo)

    def julgar(self, arquivo, nome, campo, aqui):
        """(jogo, veredito): 'igual' ja vinha assim; 'bate' la nao ha divergencia; 'outra' ha, com outros valores; None = nao existe la"""
        pior = None
        for j, l, ids, n in self.achar(arquivo, nome):
            v = (comparar(l, ids, n, g.descricao(l, n)) or {}).get(campo)
            if v and v[1] == aqui[1]:
                return j, "igual", v, n
            pior = pior or (j, "outra" if v else "bate", v, n)
        return pior


def levantar(jogo, so=None, tudo=None, campos=DE_TODOS):
    """[(campo, nome, texto, arquivo, [feiticos], juiz)] e quantos feiticos foram olhados; tudo = um Counter: olha todo .spl com texto e anota nele os que ficaram de fora"""
    l, m, tem, esconde, _lojas, _onde = f.carregar(jogo)
    ids, vistos = f.projeteis(l), defaultdict(list)
    todos, o = alvos(l, m, tem, esconde), Original()
    if tudo is not None:
        todos, conta = de_todos(l, jogo, todos)
        tudo.update(conta)
    for n, (nome, t, _ap) in sorted(todos.items()):
        if so and n != so:
            continue
        for k, x in (comparar(l, ids, n, t) or {}).items():
            if tudo is not None and k not in campos:
                continue
            vistos[k, nome, *x].append(n)
    for n, titulo in (de_outro(todos) if "outro feitiço" in campos else {}).items():
        if not so or n == so:
            vistos["outro feitiço", todos[n][0], f"o texto é o de {titulo}", "é outro feitiço"].append(n)
    return [(*k, ns, o.julgar(ns[0], k[1], k[0], k[2:])) for k, ns in sorted(vistos.items(), key=lambda z: (CAMPOS.index(z[0][0]), z[0]))], len(todos)


MOTIVOS = Path(__file__).with_name("texto_efeito_motivos.json")
DESTINOS = {"texto": "Corrigir o texto", "arquivo": "Corrigir o arquivo", "jogo": "Só se decide vendo em jogo", "motivo": "Não é defeito, com o motivo"}


def com_destino(linhas, casos):
    """[(linha, caso ou None)]: o caso so vale para o mesmo campo, feitico e valores; mudou o numero, volta a ficar sem destino"""
    por = {(c["campo"], n, c["texto"], c["arquivo"]): c for c in casos for n in c["feiticos"]}
    return [(k, next((c for n in k[4] if (c := por.get((k[0], n, k[2], k[3])))), None)) for k in linhas]


def corrigido(texto, c):
    """o texto do feitico depois da correcao que o caso pede; ValueError = o trecho a trocar nao existe"""
    rotulo = {"alcance": "Alcance", "duração": "Duração", "área": "Área de Efeito", "teste": "Jogada de Salvamento"}.get(c["campo"])
    if c.get("novo"):
        texto, n = re.subn(rf"(?m)^([ \t]*{rotulo}[ \t]*:).*$", lambda x: f"{x[1]} {c['novo']}", texto, count=1)
        if not n:
            raise ValueError(f"sem a linha {rotulo}")
    for de, para in c.get("troca", []):
        if de not in texto and para not in texto:
            raise ValueError(f"sem o trecho: {de}")
        texto = texto.replace(de, para)
    if c.get("junta") and c["junta"] not in texto:
        texto = texto.rstrip() + "\n\n" + c["junta"]
    return texto


def relatorio(pares, total, jogo):
    n = Counter(c["destino"] if c else "sem destino" for _k, c in pares)
    falta = sum(v for k, v in n.items() if k != "motivo")
    t = ["# O que o texto diz contra o que o feitiço faz (P154)", "", f"Gerado por `texto_efeito.py` em cima de `{jogo}`. Não editar à mão. Só leitura: nada foi lançado em jogo.", "",
         f"Foram comparados {total} feitiços: todos os que se aprendem ou que uma classe, kit, domínio ou raça dá. Em {len(pares)} pontos o texto e o arquivo não dizem a mesma coisa:", "",
         f"- {n['texto']} são o texto errado. O arquivo faz o que o jogo original faz.", f"- {n['arquivo']} são o arquivo errado. O texto é o do jogo original.",
         f"- {n['jogo']} só se decide lançando em jogo.", f"- {n['motivo']} não são defeito, e cada um traz o motivo.", *([f"- {n['sem destino']} ainda sem destino."] if n["sem destino"] else []), "",
         f"Falta corrigir ou ver: {falta}.", "", "Regra usada: vale o que o jogo original faz. Se o arquivo é igual ao do original, muda o texto. Se um mod mudou o arquivo, muda o arquivo.", ""]
    for d, titulo in ((None, "Sem destino"), *DESTINOS.items()):
        ls = [(k, c) for k, c in pares if (c["destino"] if c else None) == d]
        if ls:
            t += [f"## {titulo} ({len(ls)})", "", "| Feitiço | Arquivo | O quê | O texto diz | O arquivo faz | Destino |", "|---|---|---|---|---|---|"]
            for k, c in ls:
                novo = "" if not c else " ".join([f"Novo: {c.get('novo')}."] * bool(c.get("novo")) + [f"Acrescentar: {c.get('junta', '').lstrip('- ')}"] * bool(c.get("junta")) + [c["por"]])
                t.append("| " + " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in (k[1], " ".join(k[4]), k[0], k[2], k[3], novo)) + " |")
            t.append("")
    return "\n".join(t)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jogo", type=Path, default=Path.home() / "Jogos/_prova-iwd2ui")
    ap.add_argument("--md", type=Path)
    ap.add_argument("--ver")
    ap.add_argument("--todos", type=Path, metavar="CASOS.json")
    ap.add_argument("--luta", action="store_true", help="com --todos: compara tambem dano e cura, bonus, estado e promessa")
    a = ap.parse_args(argv)
    fora = Counter() if a.todos else None
    linhas, total = levantar(a.jogo, a.ver, fora, DE_TODOS + LUTA * a.luta)
    casos = json.loads(MOTIVOS.read_text(encoding="utf-8")) + (json.loads(a.todos.read_text(encoding="utf-8")) if a.todos and a.todos.exists() else [])
    pares = com_destino(linhas, casos)
    if fora:
        print("fora da conta:", dict(fora))
    n = Counter(c["destino"] if c else "sem destino" for _k, c in pares)
    print(total, "feitiços,", len(linhas), "diferenças:", dict(n))
    for k, c in pares:
        if a.ver or not c:
            print(" | ".join(k[:4]), "|", " ".join(k[4]), "|", " ".join(map(str, k[5][:2])) if k[5] else "sem original", "|", c["destino"] + ": " + c["por"] if c else "SEM DESTINO")
    if a.md:
        a.md.write_text(relatorio(pares, total, a.jogo.name), encoding="utf-8")
    return int(not total or any(k != "motivo" for k in n))


if __name__ == "__main__":
    sys.exit(main())
