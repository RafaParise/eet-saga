#!/usr/bin/env python3
"""magias_iguais.py - P152 da EET: as magias do Icewind Dale 2 que a saga ja tem, com a diferenca de numeros de cada uma (so le os jogos; 25/12/2026)

Uma linha por magia de mesmo nome ou de nome trocado (a lista de pares vem de ferramentas/magias_iwd2.py da EET).
Compara, no MESMO nivel de conjurador, o que esta gravado no arquivo da magia: nivel, dano e cura, duracao, alcance, teste de resistencia e outros numeros.
Uso: python3 magias_iguais.py [--jogo PASTA] [--md MAGIAS-IGUAIS.md] [--ver ARQUIVO_IWD2]       saida 1 = magia sem par ou sem arquivo
"""
import argparse
import re
import struct
import sys
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)"
sys.path.insert(0, str(EET / "ferramentas"))
RODADA = {"iwd2": 7, "saga": 6}  # segundos; o IWD2 conta 7 (medido: "10 rounds" no texto = 70 no arquivo)
ALTO = 20
LUTA = 120  # segundos: o que passa disto nao muda a mesma luta
TIPO_DANO = {0: "impacto", 1: "ácido", 2: "frio", 4: "eletricidade", 8: "fogo", 0x10: "perfuração", 0x20: "veneno", 0x40: "mágico", 0x80: "projétil",
             0x100: "corte", 0x200: "fogo mágico", 0x400: "frio mágico", 0x800: "atordoante"}
TIPO_ARMA = {0: "", 1: "perfuração", 2: "impacto", 3: "corte", 4: "projétil", 5: "punho", 6: "impacto", 7: "impacto", 8: "impacto"}
RESISTE = {"iwd2": {4: "Fortitude", 8: "Reflexos", 0x10: "Vontade"},
           "saga": {1: "contra magia", 2: "contra sopro", 4: "contra morte", 8: "contra varinha", 0x10: "contra petrificação"}}
# o que so desenha, avisa, protege de repetir ou limpa: nao conta para duracao nem resistencia
ENFEITE = {"iwd2": {7, 8, 9, 50, 51, 52, 61, 139, 141, 142, 174, 206, 215, 233, 254, 261, 288, 290, 321},
           "saga": {7, 8, 9, 50, 51, 52, 61, 66, 139, 141, 142, 169, 174, 187, 206, 215, 233, 240, 265, 267, 282, 290, 291, 296, 318, 321, 324, 327, 328, 330, 337, 342}}
SEGUE = {"iwd2": {146: "spl", 148: "spl", 264: "spl", 402: "spl", 406: "spl", 417: "spl", 449: "spl", 111: "itm", 122: "itm"},
         "saga": {146: "spl", 148: "spl", 326: "spl", 333: "spl", 232: "spl", 177: "eff", 283: "eff", 272: "eff", 248: "eff", 249: "eff", 111: "itm", 122: "itm"}}
NUMEROS = {0: "CA", 1: "ataques", 6: "Carisma", 10: "Constituição", 15: "Destreza", 18: "PV máximos", 19: "Inteligência", 22: "sorte", 44: "Força", 49: "Sabedoria",
           27: "resistência a ácido", 28: "resistência a frio", 29: "resistência a eletricidade", 30: "resistência a fogo", 31: "resistência a dano mágico",
           86: "resistência a corte", 87: "resistência a impacto", 88: "resistência a perfuração", 89: "resistência a projétil", 73: "bônus de dano",
           54: "bônus de acerto", 166: "resistência à magia", 119: "imagens", 218: "peles", 98: "regeneração", 126: "movimento", 176: "movimento"}


def res(b):
    return b.split(b"\0")[0].decode("latin-1").lower()


def sorteio(ate, de):
    """fracao das vezes em que o efeito pega: o motor sorteia um numero e o efeito vale de 'de' a 'ate'"""
    return max(0, min(100, ate - de + 1)) / 100


def efeito(d, p):
    op, alvo, _po, p1, p2, quando, _r, dur, pr1, pr2, r, mx, mn, sv, sb = struct.unpack_from("<HBBiiBBiBB8siiii", d, p)
    return dict(op=op, alvo=alvo, rm=_r, p1=p1, p2=p2, quando=quando, dur=dur, res=res(r), dados=mx, lados=mn, sv=sv & 0xFFFFFF, sb=sb, esp=struct.unpack_from("<I", d, p + 0x2C)[0], pct=sorteio(pr1, pr2))


def efeito_eff(d):
    """arquivo .EFF V2.0"""
    v = struct.unpack_from("<IIIii", d, 0x10)
    quando, dur = struct.unpack_from("<Ii", d, 0x24)
    dados, lados, sv, sb = struct.unpack_from("<iiii", d, 0x38)
    return dict(op=v[0], alvo=v[1], p1=v[3], p2=v[4], quando=quando & 0xFF, dur=dur, res=res(d[0x30:0x38]), dados=dados, lados=lados, sv=sv & 0xFFFFFF, sb=sb,
                esp=struct.unpack_from("<I", d, 0x48)[0], pct=sorteio(*struct.unpack_from("<HH", d, 0x2C)))


def habilidade(d, nivel):
    """posicao da habilidade que vale para quem conjura nesse nivel"""
    o, n = struct.unpack_from("<IH", d, 0x64)
    bons = [o + 40 * h for h in range(n) if struct.unpack_from("<H", d, o + 40 * h + 0x10)[0] <= nivel]
    return bons[-1] if bons else (o if n else None)


def batidas(e, dentro):
    """em que segundos o efeito de fora aplica os de dentro, ate o fim da luta (LUTA); a maioria aplica uma vez, na hora.
    272 e 333: IESDP bgee, conferidos na partida de 29/12/2026 (magias_que_valem.py --regua). Arma criada: um golpe por ataque que ela da por rodada, ate acabar a carga ou o prazo"""
    prazo = min(LUTA, e["dur"]) if e["quando"] in (0, 10) else LUTA
    if e["op"] == 272:
        n = max(1, e["p1"])
        return {0: range(prazo), 2: [s for s in range(prazo) for _ in range(n)], 3: range(0, prazo, n), 4: range(prazo)}.get(e["p2"], ())
    if e["op"] == 333:
        return [k * (e["esp"] or 6) for k in range(max(1, e["p1"])) if k * (e["esp"] or 6) < LUTA]
    if e["op"] in (111, 122):
        a = next((x["p1"] for x in dentro if x["op"] == 1 and x["p2"] == 1 and x["fundo"] == e["fundo"] + 1), 1)
        a = max(1, int(a if a < 6 else a - 5.5))
        n = a * max(1, prazo // 6)
        return [6 * (k // a) for k in range(min(n, e["p1"]) if e["p1"] > 0 else n)]
    return (0,)


def colher(ler, jogo, nome, nivel, ext="spl", vistos=(), fundo=0):
    """[efeito] da magia nesse nivel, seguindo as magias, os efeitos externos e as armas que ela cria; arma: efeito de op 'arma'"""
    d = ler(nome, ext)
    if not d or (nome, ext) in vistos or fundo > 4:
        return []
    vistos = (*vistos, (nome, ext))
    fx = struct.unpack_from("<I", d, 0x6A)[0] if ext != "eff" else 0
    if ext == "eff":
        lista = [efeito_eff(d)]
    elif ext == "itm":
        o, n = struct.unpack_from("<IH", d, 0x64)
        lista = []
        if n:
            lados, dados = d[o + 0x16], d[o + 0x18]
            bonus, tipo = struct.unpack_from("<hH", d, o + 0x1A)
            q, i = struct.unpack_from("<HH", d, o + 0x1E)
            lista = [efeito(d, fx + 48 * (i + z)) for z in range(q)]
            if (dados and lados) or bonus:
                lista.insert(0, dict(op="arma", p1=bonus, p2=tipo, quando=1, dur=0, res="", dados=dados, lados=lados, sv=0, sb=0, esp=0))
        i, q = struct.unpack_from("<HH", d, 0x6E)
        lista += [efeito(d, fx + 48 * (i + z)) for z in range(q)]  # enquanto equipada
    else:
        b = habilidade(d, nivel)
        if b is None:
            return []
        q, i = struct.unpack_from("<HH", d, b + 0x1E)
        lista = [efeito(d, fx + 48 * (i + z)) for z in range(q)]
    out = []
    for e in lista:
        e["fundo"], e["em"] = fundo, ext
        out.append(e)
        segue = SEGUE[jogo].get(e["op"])
        if e["op"] == 333 and not e["res"]:
            e["res"] = nome[:7] + "b"  # regra do motor: sem nome, vale o arquivo irmao com B no fim
        if segue and e["res"]:
            dentro = colher(ler, jogo, e["res"], nivel, segue, vistos, fundo + 1)
            vez = batidas(e, dentro) if jogo == "saga" else (0,)
            for x in dentro:  # o teste ou o atraso de fora vale para o de dentro
                if e["op"] in (177, 283, 326):  # so vale para quem passa no filtro de fora (raca, tamanho, morto-vivo...)
                    x["cond"] = ((e["op"], e["p1"], e["p2"]), *x.get("cond", ()))
                if e["op"] == 333 and x["op"] == 12 and not x["dados"]:
                    x["dados"], x["lados"] = e["dados"], e["lados"]  # Carga Estatica: os dados moram no efeito de fora
                x["pct"] = x.get("pct", 1) * e.get("pct", 1)
                x["atraso"] = x.get("atraso", 0) + (e["dur"] if e["quando"] in (3, 4, 5) else 0)
                if len(vez) != 1 or vez[0]:
                    x["tempos"] = tuple(s + t for s in vez for t in x.get("tempos", (0,)) if s + t < LUTA)
                if not x["sv"] and x["op"] != "arma":
                    x["sv"], x["sb"] = e["sv"], e["sb"]
            out += dentro
    return out


def dado(n, lados, mais):
    if not n or not lados:
        return str(mais)
    return f"{n}d{lados}" + (f"{mais:+d}" if mais else "")


def medir(ler, jogo, nome, nivel):
    d = ler(nome, "spl")
    b = habilidade(d, nivel)
    fx = colher(ler, jogo, nome, nivel)
    m = {"dano": {}, "cura": {}, "resiste": set(), "numeros": {}, "dur": 0, "perm": False, "metade": False, "arma": False}
    for e in fx:
        op = e["op"]
        quando = e.get("atraso", 0) + (e["dur"] if e["quando"] in (3, 4, 5) else 0)
        m["arma"] |= op == 111 and "hum" not in e["res"]
        if op == "arma":
            m["dano"].setdefault((dado(e["dados"], e["lados"], e["p1"]), TIPO_ARMA.get(e["p2"], "")), set()).add(0)
        elif op == 12 and e["p2"] & 0xFFFF in (0, 3) and (e["p1"] or e["dados"] * e["lados"]):
            m["dano"].setdefault((dado(e["dados"], e["lados"], e["p1"]), TIPO_DANO.get(e["p2"] >> 16, "?")), set()).add(quando)
            m["metade"] |= bool(e["sv"]) and (e["p2"] & 0xFFFF == 3 if jogo == "iwd2" else bool(e["esp"] & 0x100))
        elif jogo == "iwd2" and op == 281:  # Esfera Vitriolica: o primeiro golpe mora num efeito so dela
            m["dano"].setdefault((dado(e["dados"], e["lados"], e["p1"]), "ácido"), set()).add(quando)
        elif op == 12 and e["p2"] & 0xFFFF == 1:
            m["dano"].setdefault((f"deixa com {dado(e['dados'], e['lados'], e['p1'])} de vida", ""), set()).add(quando)
        elif op == 17 and (e["p1"] or e["dados"] * e["lados"]):
            v = "tudo" if e["p2"] & 0xFFFF == 2 and e["p1"] >= 100 or e["p1"] >= 200 else dado(e["dados"], e["lados"], e["p1"])
            m["cura"].setdefault((v, ""), set()).add(quando)
        elif op in NUMEROS and e["fundo"] < 3 and (e["p1"] or e["dados"] * e["lados"]):
            fixo = e["p2"] == 16 if op == 0 else e["p2"] == 1
            if op in (126, 176):  # movimento: porcentagem do normal, ou pontos
                m["numeros"].setdefault(NUMEROS[op], set()).add(f"{e['p1']}% do normal" if e["p2"] == 2 else f"vira {e['p1']}" if fixo else f"{e['p1']:+d}")
                continue
            v = dado(e["dados"], e["lados"], e["p1"])
            m["numeros"].setdefault(NUMEROS[op], set()).add(("vira " if fixo else "" if v.startswith("-") or op in (119, 218) else "+") + v + ("%" if e["p2"] == 2 and op != 0 else ""))
        if op not in ENFEITE[jogo] and op != "arma":
            m["resiste"] |= {t for bit, t in RESISTE[jogo].items() if e["sv"] & bit}
            if e["em"] != "itm":
                if e["quando"] in (0, 10) and not SEGUE[jogo].get(op) == "spl":
                    m["dur"] = max(m["dur"], e["dur"] / 15 if e["quando"] == 10 else e["dur"])
                elif e["quando"] in (1, 9) and op not in (12, 17) and op not in SEGUE[jogo]:
                    m["perm"] = True
    if jogo == "iwd2" and (d[0x72] or d[0x73]):  # rodadas por nivel e rodadas fixas, no cabecalho do V2.0
        m["dur"] = RODADA[jogo] * (d[0x72] * nivel + d[0x73])
    m["alvo"], m["alcance"] = (d[b + 0xC], struct.unpack_from("<H", d, b + 0xE)[0]) if b is not None else (0, 0)
    m["proj"] = struct.unpack_from("<H", d, b + 0x26)[0] if b is not None else 0
    return m


# IWD2: o golpe (ou parte dele) mora no programa, no projetil ou partido em dois efeitos; vale o texto da magia, conferido em 25/12/2026
DO_TEXTO = {"spwi217": lambda nv: "3d6 fogo ×2 / 2d8 fogo", "spwi422": lambda nv: f"2d4 mágico / {nv} mágico", "spwi511": lambda nv: "3d6 fogo ×5 / 1d6 fogo",
            "spwi322": lambda nv: "1d4+3 projétil / 3 fogo"}
SO_MORTO_VIVO = {"sppr608", "sppr106", "sppr423", "sppr318", "sppr322", "sppr427", "sppr614", "spwi220", "spwi204"}  # o golpe maior e so contra morto-vivo: a media usa o menor
SO_EXEMPLO = {"sppr203", "spwi209"}  # o texto cita dados para explicar a sorte: nao e dano
UNID = {"round": 1, "rodada": 1, "turn": 10, "turno": 10, "minute": 10, "minuto": 10, "hour": 50, "hora": 50, "day": 1200, "dia": 1200}


def duracao_texto(t, nivel, jogo):
    """segundos pela linha Duracao do texto; None = nao da para ler"""
    f = re.search(r"^\s*(?:Duration|Dura[cç][aã]o)\s*:\s*(.*)$", t, re.M | re.I)
    if not f:
        return None
    s = f[1].strip().lower()
    if re.match(r"inst", s):
        return 0
    if not re.match(r"\d", s):
        return None
    tot = 0
    for n, u, por, cada in re.findall(r"(\d+)\s*(round|rodada|turno?|minuto?e?|hour|hora|day|dia)?s?\s*((?:/|per|por|a cada)\s*(\d+)?\s*(?:level|n[ií]ve))?", s):
        if u or por:
            tot += int(n) * UNID.get(u.rstrip("e") if u.startswith("minut") and u != "minute" else u, 1) * (nivel // int(cada or 1) if por else 1)
    return tot * RODADA[jogo] or None


def dados_texto(t):
    corpo = t.split("\n\n", 1)[-1]
    return sorted({re.sub(r"\s", "", x) for x in re.findall(r"\d+d\d+(?:\s*\+\s*\d+(?!\w))?", corpo)})


# ---------------------------------------------------------------- texto de cada campo
def tempo(s):
    if s < 3:
        return "instantânea"
    if s >= 14400 * 5:
        return "até ser desfeita"
    m, r = divmod(round(s), 60)
    h, m = divmod(m, 60)
    return " ".join(x for x in (f"{h} h" if h else "", f"{m} min" if m else "", f"{r} s" if r else "") if x)


def faixa(a, b):
    return a if a == b else f"{a}; no {ALTO}º nível: {b}" if " / " in a + b else f"{a} a {b}"


def media(s):
    """media do golpe escrito ('10d6 fogo ×2' = 70); 0 = nao ha numero"""
    f = re.match(r"(?:(\d+)d(\d+))?([+-]?\d+)?[^×†]*(?:×(\d+))?", s)
    return ((int(f[1]) * (int(f[2]) + 1) / 2 if f[1] else 0) + int(f[3] or 0)) * int(f[4] or 1) if s[:1].isdigit() else 0


def quantos(d):
    """{(dado, tipo): {instantes}} -> '3d6 fogo ×2 / 1d6 frio'"""
    v = [(f"{k[0]} {k[1]}".strip() + (f" ×{len(t)}" if len(t) > 1 else "")) for k, t in d.items()]
    s = " / ".join(sorted(v)) or "não tem"
    return "deixa com 1 a 4 de vida" if s.count("deixa com") == 4 else s


def alcance(m):
    if m["alvo"] in (5, 7):
        return "o próprio conjurador"
    a = m["alcance"]
    return "toque" if a <= 5 else "até onde a vista alcança" if a >= 90 else f"{round(a * 0.3)} m"


def resiste(m):
    return "sem teste" if not m["resiste"] else " ou ".join(sorted(m["resiste"])) + (", metade" if m["metade"] else "")


def campos(ler, jogo, nome, texto, cedo):
    """{campo: (texto para ler, chave de comparar)} com o que vale em 'cedo' (nivel de quem ja lanca a magia) e no 20"""
    a, b = medir(ler, jogo, nome, cedo), medir(ler, jogo, nome, ALTO)
    out = {}
    for c in ("dano", "cura"):
        v = faixa(quantos(a[c]), quantos(b[c]))
        if jogo == "iwd2" and c == "dano" and nome in DO_TEXTO:
            v = faixa(*(" / ".join(sorted(DO_TEXTO[nome](nv).split(" / "))) for nv in (cedo, ALTO))) + "†"
        if c == "dano" and v == "não tem" and not b["cura"] and nome not in SO_EXEMPLO:
            t = [x for x in dados_texto(texto) if re.search(re.escape(x).replace(r"\+", r"\s*\+\s*") + r"[^.]{0,60}(damage|dano)", texto)]
            v = " / ".join(t) + "†" if t else v
        out[c] = (v, re.sub(r"[†]", "", v))
    ds = []
    for m, nv in ((a, cedo), (b, ALTO)):
        t = duracao_texto(texto, nv, jogo)
        s, marca = m["dur"], ""
        d = ler(nome, "spl")
        if not (jogo == "iwd2" and (d[0x72] or d[0x73])) and t and abs(t - s) > max(RODADA[jogo], 0.17 * t):
            s, marca = t, "†"  # area que fica no chao, ou tempo guardado fora do arquivo da magia: vale o texto
        ds.append((s, marca, t == 0 and s >= 3, m["perm"] and s < 1))
    v = "permanente" if ds[1][3] else faixa(tempo(ds[0][0]), tempo(ds[1][0])) + ds[1][1]
    if ds[1][2]:
        v = f"instantânea (o efeito que fica: {v})"
    out["duração"] = (v, tuple(round(x[0] / RODADA[jogo]) for x in ds))  # permanente e instantanea sao a mesma coisa: nao ha tempo a contar
    out["alcance"] = (alcance(b), alcance(b))
    out["resistência"] = (resiste(b), (bool(b["resiste"]), b["metade"]))
    n = {}
    for k in {**a["numeros"], **b["numeros"]}:
        x, y = (" / ".join(sorted(m["numeros"].get(k, {"0"}))) for m in (a, b))
        n[k] = faixa(x, y)
    v = "; ".join(f"{k} {n[k]}" for k in sorted(n)) or MUDO
    out["outros"] = (v, v)
    return out


def celula(la, aqui):
    if la[1] == aqui[1]:
        if isinstance(la[1], tuple) and la[0] != aqui[0]:  # o mesmo em cada edicao: Reflexos la, contra magia aqui; 7 s la, 6 s aqui
            return f"= {la[0]} lá, {aqui[0]} aqui"
        return "=" if la[0] == MUDO else f"= {aqui[0]}"
    return f"{la[0]} → **{aqui[0]}**"


MUDO = "o arquivo não diz"
ORDEM = ("nível", "dano", "cura", "duração", "alcance", "resistência", "outros")


def nivel(classes, arquivo_saga, nv_saga):
    """o nivel de la, na classe mais proxima da lista daqui; ([niveis de la], igual?)"""
    grupos = (("SOR", "WIZ", "BRD") if arquivo_saga.startswith("spwi") else ("CLR", "DRD", "RGR", "PAL"))
    v = sorted({classes[c] for c in grupos if c in classes} or set(classes.values()))
    return v or [nv_saga], not v or nv_saga in v


def linha(ler2, ler1, x, texto2, texto1, nome1, nv1):
    """x = (arquivo, nome, classes, destino, par). Devolve {campo: (celula, difere?)} """
    arq, _nome, classes, _d, par = x
    nvs, bate = nivel(classes, par, nv1)
    cedo = max(2 * min(nvs) - 1, 2 * nv1 - 1)
    a, b = campos(ler2, "iwd2", arq, texto2, cedo), campos(ler1, "saga", par, texto1, cedo)
    out = {"nível": (f"= {nv1}º" if bate else f"{' ou '.join(f'{n}º' for n in nvs)} → **{nv1}º**", not bate)}
    for c in ORDEM[1:]:
        if c in ("dano", "cura"):
            out["forca " + c] = tuple((min if q in SO_MORTO_VIVO else max)(media(x) for x in re.split(r" a (?=\d)|nível: ", z[c][0])[-1].rstrip("†").split(" / ")) for z, q in ((a, arq), (b, par)))
        out[c] = (celula(a[c], b[c]), a[c][1] != b[c][1] and not (c == "outros" and MUDO in (a[c][0], b[c][0])))
    return out


class Iwd2:
    def __init__(self, pasta):
        import magias_iwd2 as mi
        self.j, self.tipos = mi.JogoIwd2(pasta), mi.TIPOS
        self.tlk = mi.ler_tlk(pasta / "dialog.tlk")
        self.over = {p.name.lower(): p for d in pasta.iterdir() if d.name.lower() == "override" for p in d.iterdir()}

    def ler(self, n, ext):
        p = self.over.get(f"{n}.{ext}")
        return p.read_bytes() if p else self.j.conteudo(n, self.tipos[ext]) or b""

    def txt(self, i):
        return self.tlk[i].strip() if 0 <= i < len(self.tlk) else ""


def descricao(j, n):
    return j.txt(struct.unpack_from("<i", j.ler(n, "spl"), 0x50)[0])


CURA = ("Cure Light Wounds", "Cure Moderate Wounds", "Cure Serious Wounds", "Cure Critical Wounds", "Healing Circle", "Mass Cure", "Heal",
        "Inflict Light Wounds", "Inflict Moderate Wounds", "Inflict Serious Wounds", "Inflict Critical Wounds", "Cause Light Wounds",
        "Cause Moderate Wounds", "Cause Serious Wounds", "Cause Critical Wounds", "Harm")


def levantar(jogo, pasta2):
    from conferir_magias import ensinadas, levantar as alcanca, magias
    from eet_ptbr import ler_tlk
    from lojas_itens import Leitor
    from magias_iwd2 import cruzar, do_iwd2, norm
    l, i2 = Leitor(jogo), Iwd2(pasta2)
    en, m = ler_tlk(jogo / "lang/en_US/dialog.tlk"), magias(l)
    tem, _ = alcanca(m, ensinadas(l))
    por_nome = {}
    for n in m:
        i = struct.unpack_from("<i", l.ler(n, "spl"), 8)[0]
        if 0 <= i < len(en) and en[i].strip():
            por_nome.setdefault(norm(en[i]), []).append(n)
    linhas = [(*x[:4], list(x[4])) for x in cruzar(do_iwd2(pasta2), m, tem[1] | tem[2], por_nome) if x[3] in ("nome", "par")]
    escondida = {x.split()[0].lower() for x in l.ler("hidespl", "2da").decode("latin-1").splitlines()[3:] if len(x.split()) > 1 and "1" in x.split()[1:]}
    for x in linhas:  # par que o jogo esconde do jogador: vale a irma visivel, de mesmo nome e mesmo nivel
        x[4][:] = [next((q for q in sorted(tem[int(p[2:4] == "pr") + 1]) if p in escondida and q not in escondida and m[q][1:3] == m[p][1:3]), p) for p in x[4]]
    return l, i2, m, linhas, escondida


def fazer(jogo, pasta2, so=None):
    l, i2, m, linhas, escondida = levantar(jogo, pasta2)
    out = []
    for arq, nome, classes, destino, pares in linhas:
        if so and arq != so:
            continue
        vistas = []
        quer = {t for t, cs in (("spwi", {"SOR", "WIZ", "BRD"}), ("sppr", {"CLR", "DRD", "RGR", "PAL"})) if cs & set(classes)}
        pares = [p for p in pares if p[:4] in quer] or pares  # so a lista de quem a lancava la
        for p in pares:
            c = linha(i2.ler, l.ler, (arq, nome, classes, destino, p), descricao(i2, arq), descricao(l, p), m[p][2], m[p][1])
            if vistas and all(c[k][0] == vistas[0]["campos"][k][0] for k in ORDEM if k != "nível"):
                vistas[0]["tambem"].append(p)  # a mesma magia na outra lista (mago e sacerdote), com os mesmos numeros
                continue
            vistas.append(dict(tipo=p[2:4], nv=m[p][1], some=p in escondida, arq=arq, nome=nome, destino=destino, par=p, daqui=m[p][2], campos=c, tambem=[], extra=bool(vistas)))
        out += vistas
    return out, l, i2


# ---------------------------------------------------------------- cura e ferimento: a saga contra o Icewind Dale 1
CURAS = {"sppr103": "sppr103", "sppr215": "sppr217", "sppr315": "sppr315", "sppr401": "sppr401", "sppr502": "sppr502", "sppr514": "sppr514", "sppr607": "sppr607",
         "sppr114": "sppr114", "sppr218": "sppr220", "sppr328": "sppr330", "sppr428": "sppr414", "sppr524": "sppr510", "sppr523": "sppr523", "sppr608": "sppr608"}


def curas(l, w):
    """[(arquivo na saga, arquivo no IWD1, nome, saga, IWD1, igual?)]; l e w = leitores da saga e do IWD1"""
    from magias_iwd2 import nossas
    out, ferir = [], nossas(l.ler("spell", "ids").decode("latin-1")).get("sppr611", ["sppr608"])[0]  # o do jogador, em numero livre desde o componente 977
    for a, b in CURAS.items():
        a, v = ferir if a == "sppr608" else a, []
        for j, n in ((l, a), (w, b)):
            m = [medir(j.ler, "saga", n, nv) for nv in (9, ALTO)]
            c = "cura" if m[1]["cura"] else "dano"
            v.append(f"{faixa(quantos(m[0][c]), quantos(m[1][c]))}; {'por uma arma na mão; ' if m[1]['arma'] else ''}{resiste(m[1])}")
        out.append((a, b, l.txt(struct.unpack_from("<i", l.ler(a, "spl"), 8)[0]), *v, v[0] == v[1]))
    return out


def relatorio(linhas, cs, jogo):
    muda = lambda x: [k for k in ORDEM if x["campos"][k][1]]  # noqa: E731
    uma = [x for x in linhas if not x["extra"]]
    iguais = [x for x in uma if not muda(x) and x["campos"]["outros"][0].startswith("=")]
    num = lambda v: f"{v:g}".replace(".", ",")  # noqa: E731
    conta = {k: sum(x["campos"][k][1] for x in uma) for k in ORDEM}
    pesa = []
    for x in linhas:
        for c in ("dano", "cura"):
            a, b = x["campos"]["forca " + c]
            if x["campos"][c][1] and a and b and not 2 / 3 < b / a < 1.5:
                pesa.append((b / a, x, c, a, b))
    pesa.sort(key=lambda z: z[0])
    ruins = [z for z in cs if not z[5]]
    t = ["# As magias do Icewind Dale 2 que a saga já tem (P152)", "",
         f"Gerado por `magias_iguais.py`; não editar à mão. Base lida: `{jogo}`. Os números saíram dos arquivos dos jogos; nenhuma foi lançada em jogo para esta lista.", "",
         "## Resumo", "",
         f"- São {len(uma)} magias: {sum(x['destino'] == 'nome' for x in uma)} com o mesmo nome e {sum(x['destino'] == 'par' for x in uma)} com o nome trocado.",
         f"- {len(iguais)} não têm diferença no que foi medido. As outras {len(uma) - len(iguais)} mudam em pelo menos um número.",
         f"- O que muda: duração em {conta['duração']}, alcance em {conta['alcance']}, dano em {conta['dano']}, cura em {conta['cura']}, nível em {conta['nível']}, "
         f"teste de resistência em {conta['resistência']}, outros números em {conta['outros']}.",
         f"- **O número que vale hoje no jogo é sempre o da saga**, o que está em negrito.",
         f"- Cura e ferimento: das {len(cs)}, {len(cs) - len(ruins)} já são as do Icewind Dale 1. " + (f"Falta trocar: {', '.join(z[2] for z in ruins)}." if ruins else "Nada a trocar."),
         f"- No golpe mais forte, no nível {ALTO}, {sum(z[0] < 1 for z in pesa)} magias da saga ficam bem abaixo das do IWD2 e {sum(z[0] > 1 for z in pesa)} bem acima (tabela mais abaixo).", "",
         "## Como ler", "",
         "- `=` quer dizer igual. `A → **B**` quer dizer: A no Icewind Dale 2, B na saga hoje.",
         f"- \"X a Y\" vai do nível em que se aprende a magia até o nível {ALTO}. Os dois jogos foram medidos no mesmo nível de personagem.",
         "- 10d6 são dez dados de seis lados. `/` separa golpes diferentes da mesma magia (outro alvo, ou outra rodada). `×3` é o mesmo golpe três vezes.",
         "- A rodada dura 7 segundos no IWD2 e 6 na saga. Por isso, \"10 rodadas\" aparece como 1 min 10 s lá e 1 min aqui, e conta como igual.",
         "- O teste de resistência tem outro nome em cada edição (Reflexos lá, contra magia aqui). Conta como igual quando os dois têm teste e os dois cortam o dano pela metade, ou os dois não.",
         "- † quer dizer que o número veio do texto da magia, porque no arquivo dela ele não aparece inteiro.",
         "- \"O arquivo não diz\": o efeito existe, mas mora dentro do programa do jogo e não dá para comparar por aqui.",
         "- Magia que mata (Dedo da Morte, Matar os Vivos): o dano da tabela é o de quem passa no teste.",
         "- O texto do IWD2 fala em minutos por nível, mas o arquivo conta rodadas: \"1 minuto por nível\" lá são 3 rodadas por nível. Vale o arquivo.",
         "- Fora da lista: o tamanho da área e quais criaturas cada invocação traz.", "",
         "## Cura e ferimento: a versão do Icewind Dale 1", "", "| Magia na saga | Saga hoje | Icewind Dale 1 | |", "|---|---|---|---|"]
    t += [f"| {n} (`{a}`) | {x} | {y} | {'igual' if ok else '**trocar**'} |" for a, _b, n, x, y, ok in cs]
    t += ["", f"## Onde o golpe mais muda (nível {ALTO}, média do golpe mais forte)", "", "| Magia | IWD2 | Saga hoje | |", "|---|---|---|---|"]
    t += [f"| {x['nome']} ({x['daqui']}) | {num(a)} | {num(b)} | {'saga ' + (f'{r:.1f}'.replace('.', ',') + ' vezes mais' if r > 1 else f'{1 / r:.1f}'.replace('.', ',') + ' vezes menos')} |" for r, x, _c, a, b in pesa]
    t += ["", "## Sem diferença no que foi medido", "", "; ".join(f"{x['nome']} ({x['daqui']})" for x in iguais) + ".", ""]
    for tipo, titulo in (("wi", "Magias de mago"), ("pr", "Magias de sacerdote")):
        for nv in range(1, 10):
            g = [x for x in linhas if x["tipo"] == tipo and x["nv"] == nv]
            if not g:
                continue
            t += [f"## {titulo}, {nv}º nível na saga", "", "| No IWD2 | Na saga | Nível | Dano ou cura | Duração | Alcance | Teste de resistência | Outros números |", "|---|---|---|---|---|---|---|---|"]
            for x in g:
                c = x["campos"]
                golpe = " e cura ".join(c[k][0] for k in ("dano", "cura") if c[k][0] != "= não tem") or "="
                daqui = f"{x['daqui']} (`{x['par']}`" + "".join(f" e `{p}`" for p in x["tambem"]) + ")" + (" **escondida**" if x["some"] else "")
                t.append(f"| {x['nome']} (`{x['arq']}`) | {daqui} | " + " | ".join((c["nível"][0], golpe, c["duração"][0], c["alcance"][0], c["resistência"][0], c["outros"][0])) + " |")
            t.append("")
    return "\n".join(t).rstrip() + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jogo", type=Path, default=Path.home() / "Jogos/_prova-iwd2ui")
    ap.add_argument("--iwd2", type=Path, default=EET / "Icewind Dale 2")
    ap.add_argument("--iwd1", type=Path, default=EET / "Icewind Dale Enhanced Edition")
    ap.add_argument("--md", type=Path)
    ap.add_argument("--ver", help="mostra uma magia so, pelo arquivo do IWD2 (ex.: spwi304)")
    a = ap.parse_args(argv)
    from lojas_itens import Leitor
    linhas, l, i2 = fazer(a.jogo, a.iwd2, a.ver)
    if a.ver:
        for x in linhas:
            print(f"{x['nome']} ({x['arq']}) = {x['daqui']} ({x['par']})")
            print("\n".join(f"  {k}: {x['campos'][k][0]}" for k in ORDEM))
        return int(not linhas)
    cs = curas(l, Leitor(a.iwd1))
    vazias = [x["arq"] for x in linhas if not l.ler(x["par"], "spl") or not i2.ler(x["arq"], "spl")]
    some = [f"{x['nome']}={x['par']}" for x in linhas if x["some"]]
    uma = [x for x in linhas if not x["extra"]]
    print(f"{len(uma)} magias em {len(linhas)} linhas; sem arquivo {len(vazias)}; escondidas do jogador {len(some)} {some}; cura e ferimento fora do IWD1: {[z[0] for z in cs if not z[5]]}")
    if a.md:
        a.md.write_text(relatorio(linhas, cs, a.jogo.name), encoding="utf-8")
    return int(bool(vazias) or not uma)


if __name__ == "__main__":
    sys.exit(main())
