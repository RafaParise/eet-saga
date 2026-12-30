#!/usr/bin/env python3
"""armas_de_longe.py - P342 (e P340): dano por rodada de cada tipo de arma de longe, com a melhor municao que se alcanca em cada momento da saga (so le; pc-linux, 29/12/2026)

Conta: ataques por rodada x chance de acertar x dano. Tudo sai das tabelas do jogo dado (wspecial, wspatck, thac0, strmod, strmodex, dexmod).
  ataques = o que a arma fixa (efeito 1, tipo 1) + o da pericia e do nivel (wspatck), ate 5
  dano = dado da municao + bonus dela + bonus do lancador + pericia + Forca, so onde o item liga a Forca + dano extra (efeito 12 pela chance dele)
  alvo = CA mediana e resistencia media dos inimigos dos jogos daquele momento
"sem fim" = municao vendida com estoque infinito, ou arma de arremesso que volta (pilha de 1). "melhor" = qualquer uma alcancavel, mesmo so uma pilha dela na saga.
NAO entra: kit, magia, estilo, item vestido, critico, imunidade por encantamento, municao contada x preco, explosao (o dano dela nao vai ao alvo direto: sai marcado com +), efeito do lancador (*).
Dano extra com salvaguarda conta metade (ou 3/4, se passar nela corta so metade). A loja `test`, de depuracao, nao conta como loja.
Uso: python3 armas_de_longe.py JOGO [--forca 18] [--excepcional 0] [--destreza 18] [--limite 20] [--quem TIPO] [--json ARQ]   (~1 min)
Saida 0 = em todo momento, todo tipo fica a no maximo LIMITE % do melhor, com 1, 2 e 5 pontos; 1 = ha tipo abaixo; 2 = falta dado
"""
import argparse
import json
import re
import statistics
import os
import struct
import sys
from pathlib import Path

sys.path.insert(0, os.environ.get("EET_FERRAMENTAS") or str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
from balanco_armas import alcance, efeitos, resistencias  # noqa: E402
from lojas_itens import Leitor, ler_sto  # noqa: E402

# nivel: jogos ja abertos (o Luth leva ao Vale 1 no capitulo 7 do BG1 e ao Vale 2 em Athkatla)
MOMENTOS = {1: ("BG1",), 10: ("BG1", "Icewind Dale 1", "Dragonspear"), 20: ("BG1", "Icewind Dale 1", "Dragonspear", "BG2", "Icewind Dale 2"),
            30: ("BG1", "Icewind Dale 1", "Dragonspear", "BG2", "Icewind Dale 2", "Trono de Bhaal")}
PONTOS = (1, 2, 5)
LANCADOR = {104: ("arco longo", 0x05, 1), 105: ("arco curto", 0x05, 1), 103: ("besta", 0x1F, 2), 107: ("funda", 0x0E, 3)}  # pericia: (tipo, categoria da municao, numero dela no cabecalho)
ARREMESSO = {106: "dardo", 96: "adaga", 92: "machado", 97: "martelo", 98: "lanca"}
TIPOS = ("arco longo", "arco curto", "besta leve", "besta pesada", "funda", "dardo", "adaga", "machado", "martelo", "lanca")
FERE = {1: "perf", 2: "esm", 3: "corte", 4: "dist"}
GUERREIRO = 0x0800
SEMPRE_ACERTA = 32767  # marcador do motor na flecha da detonacao, nao um bonus
SO_EM_VOLTA = 0x1000000  # na salvaguarda do efeito: o alvo direto nao leva, so quem esta em volta
LOJAS_DE_TESTE = {"test"}  # vende tudo sem fim; o jogador nunca a ve (29/12: fazia a flecha da detonacao parecer infinita)


def ataques_do_byte(v):
    """0 a 5 = inteiro; 6 a 10 = meio, um e meio... ate quatro e meio (efeito 1)"""
    return v if v <= 5 else v - 5.5


def ataques_da_tabela(v):
    """wspatck: positivo = ataques inteiros a mais; negativo = metades"""
    return v if v >= 0 else -v / 2 if v == -1 else -v - 0.5


def chance(thac0, ca):
    """d20: 1 sempre erra, 20 sempre acerta"""
    return max(1, min(19, 21 - (thac0 - ca))) / 20


def dano_extra(d, p):
    """(media no alvo direto, media em volta) de um efeito 12 em p"""
    p1, = struct.unpack_from("<i", d, p + 4)
    n, lados, salva, _, especial = struct.unpack_from("<IIIiI", d, p + 0x1C)
    v = (p1 + n * (lados + 1) / 2) * min(100, max(0, d[p + 0x12] - d[p + 0x13] + 1)) / 100
    v = v if p1 >= 0 else 0  # negativo e cura
    if salva & 0x1F:
        v *= 0.75 if especial & 0x100 else 0.5
    return (0, v) if salva & SO_EM_VOLTA else (v, 0)


def tabela(l, nome):
    ls = [x.split() for x in (l.ler(nome, "2da") or b"").decode("latin-1").splitlines()]
    if len(ls) < 4:
        raise SystemExit(f"SEM PROVA: {nome}.2da nao foi lida")
    return ls[2], {x[0]: x[1:] for x in ls[3:] if x}


def tabelas(l):
    _, esp = tabela(l, "wspecial")
    _, atk = tabela(l, "wspatck")
    _, th = tabela(l, "thac0")
    _, fo = tabela(l, "strmod")
    _, ex = tabela(l, "strmodex")
    _, de = tabela(l, "dexmod")
    n = lambda t: {int(k): [int(x) for x in v if x.lstrip("-").isdigit()] for k, v in t.items() if k.isdigit()}  # noqa: E731
    return {"esp": n(esp), "atk": n(atk), "thac0": [int(x) for x in th["FIGHTER"]], "forca": n(fo), "exc": n(ex), "des": n(de)}


def ler_arma(l, n, d):
    """cabecalhos que atiram, o que a arma fixa ao vestir, quem usa. None se nao e item que se larga"""
    if d[:4] != b"ITM " or len(d) < 0x72 or not d[0x18] & 4:
        return None
    o, q, oe, ini, nv = struct.unpack_from("<IHIHH", d, 0x64)
    nome = l.txt(struct.unpack_from("<i", d, 12)[0]) or l.txt(struct.unpack_from("<i", d, 8)[0]) or ""
    x = {"arq": n, "nome": nome, "cat": struct.unpack_from("<H", d, 0x1C)[0], "per": d[0x31], "enc": struct.unpack_from("<I", d, 0x60)[0], "nivel": struct.unpack_from("<H", d, 0x24)[0],
         "guerreiro": not struct.unpack_from("<I", d, 0x1E)[0] & GUERREIRO, "pilha": struct.unpack_from("<H", d, 0x38)[0], "ataques": 1, "mais": 0, "acerto": 0, "dano": 0, "tiros": [],
         "desc": l.txt(struct.unpack_from("<i", d, 0x54)[0]) or ""}
    for op, p1, p2, *_ in efeitos(d, oe + 0x30 * ini, nv):
        if op == 1 and p2 == 1:
            x["ataques"] = ataques_do_byte(p1)
        elif op == 1 and p2 == 0:
            x["mais"] += ataques_do_byte(p1) if p1 >= 0 else 0
        elif op in (278, 167) and p2 == 0:
            x["acerto"] += p1
        elif op == 73 and p2 == 0:
            x["dano"] += p1
    for i in range(q):
        p = o + 0x38 * i
        if p + 0x38 > len(d) or d[p] not in (2, 4):
            continue
        th, lados = struct.unpack_from("<hB", d, p + 0x14)
        bonus, fere, nf, k = struct.unpack_from("<hHHH", d, p + 0x1A)
        fl = struct.unpack_from("<I", d, p + 0x26)[0]
        ef = list(efeitos(d, oe + 0x30 * k, nf))
        dois = [dano_extra(d, oe + 0x30 * (k + j)) for j, e in enumerate(ef) if e[0] == 12]
        extra, volta = sum(z[0] for z in dois), sum(z[1] for z in dois)
        # municao que barra a si mesma (324 ou 318 com o proprio nome): queima por rodadas e nao acumula; vale uma parcela por rodada, nao por tiro
        fixo = 0
        if any(e[0] in (318, 324) and d[oe + 0x30 * (k + j) + 0x14:oe + 0x30 * (k + j) + 0x1C].split(b"\0")[0].decode("latin-1").lower() == n for j, e in enumerate(ef)) and dois:
            fixo, extra = extra / len(dois), 0
        x["tiros"].append({"modo": d[p], "municao": d[p + 0x10], "acerto": th, "dado": d[p + 0x18] * (lados + 1) / 2, "bonus": bonus, "extra": extra, "volta": volta, "fixo": fixo, "fere": FERE.get(fere, ""),
                           "forca_dano": bool(fl & 5), "forca_acerto": bool(fl & 9), "outros": sum(op != 12 for op, *_ in ef)})
    return x if x["tiros"] else None


def tipo_do_lancador(x):
    if x["per"] != 103:
        return LANCADOR[x["per"]][0]
    t = f"{x['nome']} {x['desc']}".lower()
    pes, lev = "besta pesada" in t, "besta leve" in t
    if pes != lev:
        return "besta pesada" if pes else "besta leve"
    return "besta pesada" if max(g["bonus"] for g in x["tiros"]) - x["enc"] >= 2 else "besta leve"


def por_rodada(arma, tiro, municao, nivel, pontos, t, ficha, alvo):
    """(dano por rodada, ataques, chance, dano do golpe). municao = o cabecalho dela, ou None no arremesso"""
    hit, dam, *_ = t["esp"][pontos]
    fo, ex, de = ficha
    f_hit, f_dano = t["forca"][fo][0], t["forca"][fo][1]
    if fo == 18:
        f_hit, f_dano = f_hit + t["exc"][ex][0], f_dano + t["exc"][ex][1]
    partes = [tiro] + ([municao] if municao else [])
    atq = min(5, arma["ataques"] + arma["mais"] + ataques_da_tabela(t["atk"][pontos][min(nivel, 50) - 1]))
    dano = sum(p["dado"] + p["bonus"] for p in partes) + arma["dano"] + dam + (f_dano if tiro["forca_dano"] else 0)
    fere = (municao or tiro)["fere"]
    dano = max(0, dano) * (1 - alvo["res"].get(fere, 0) / 100) + (municao or tiro)["extra"]
    thac0 = t["thac0"][min(nivel, len(t["thac0"])) - 1] - hit - arma["acerto"] - sum(p["acerto"] for p in partes) - t["des"][de][1] - (f_hit if tiro["forca_acerto"] else 0)
    c = 0.95 if any(p["acerto"] == SEMPRE_ACERTA for p in partes) else chance(thac0, alvo["ca"])
    fixo = (municao or tiro).get("fixo", 0) * (1 - (1 - c) ** atq)  # basta um acerto na rodada
    return round(atq * c * dano + fixo, 1), atq, c, round(dano, 1)


def alvos(l, alc):
    out, cache = {}, {}
    for j, t in alc.items():
        ca, rs = [], []
        for n in t["cre"]:
            d = l.ler(n, "cre")
            if d[:8] == b"CRE V1.0" and d[0x270] >= 200 and struct.unpack_from("<I", d, 0x14)[0]:
                ca.append(struct.unpack_from("<h", d, 0x48)[0])
                rs.append(resistencias(l, d, cache))
        out[j] = (ca, rs)
    return out


def juntar(alv, jogos):
    ca, rs = [x for j in jogos for x in alv[j][0]], [x for j in jogos for x in alv[j][1]]
    if not ca:
        raise SystemExit("SEM PROVA: nenhum inimigo lido em " + ", ".join(jogos))
    return {"ca": statistics.median(ca), "res": {k: statistics.mean(r[k] for r in rs) for k in FERE.values()}}


def sem_luth(nomes):
    """o mod do Luth devolve os itens guardados por quatro roteiros (uvnarm, fciwdelm, id1006, iw1000): seguidos, eles poem armas de um jogo no outro (29/12)"""
    if "uvnarm" in nomes:
        raise SystemExit("SEM PROVA: esta copia tem o mod do Luth, que mistura as armas dos jogos; meca numa copia sem ele")


DO_LUTH = {("uvnarm", "cre"), ("uvnarm", "dlg"), ("uvnarm", "bcs"), ("fciwdelm", "bcs"), ("id1006", "bcs"), ("iw1000", "bcs")}


class SemLuth(Leitor):
    """a copia como se o mod do Luth nao estivesse la: os roteiros por onde ele guarda e devolve itens nao sao seguidos. O que so sai por eles fica de fora (conta para menos, nunca para mais)"""

    def nomes(self, ext):
        return [n for n in super().nomes(ext) if (n, ext) not in DO_LUTH]

    def ler(self, nome, ext):
        return b"" if (nome.lower(), ext) in DO_LUTH else super().ler(nome, ext)


def medir(jogo, ficha, simula=None):
    """simula = {tipo: ataques a mais que toda arma daquele tipo ganharia}"""
    l = Leitor(jogo)
    sem_luth(set(l.nomes("cre")))
    alc, t = alcance(l), tabelas(l)
    itens = {n: x for n in l.nomes("itm") if (x := ler_arma(l, n, l.ler(n, "itm")))}
    semfim = {j: {i for s in a["sto"] - LOJAS_DE_TESTE for i, _, inf in ler_sto(l.ler(s, "sto"))[2] if inf} for j, a in alc.items()}
    alv, linhas = alvos(l, alc), []
    for nivel, jogos in MOMENTOS.items():
        ha, inf = set().union(*(alc[j]["itm"] for j in jogos)) & set(itens), set().union(*(semfim[j] for j in jogos))
        alvo = juntar(alv, jogos[-2:] if nivel > 1 else jogos)
        serve = {n: itens[n] for n in ha if itens[n]["guerreiro"] and itens[n]["nivel"] <= nivel}
        for n, x in serve.items():
            pares = []
            if x["per"] in LANCADOR:
                _, cat, num = LANCADOR[x["per"]]
                tipo = tipo_do_lancador(x)
                for g in x["tiros"]:
                    if g["modo"] == 4 or g["municao"] == num:
                        pares += [(g, m, k, mn in inf) for mn, m in serve.items() if m["cat"] == cat for k in m["tiros"] if k["modo"] == 2]
                    elif not g["municao"]:
                        pares.append((g, None, None, True))  # atira sem municao
            elif x["per"] in ARREMESSO:
                tipo = ARREMESSO[x["per"]]
                pares = [(g, None, None, x["pilha"] <= 1 or n in inf) for g in x["tiros"] if g["modo"] == 2]
            if pares and simula:
                x = {**x, "ataques": x["ataques"] + simula.get(tipo, 0)}
            for g, m, k, dura in pares:
                for pt in PONTOS:
                    v = por_rodada(x, g, k, nivel, pt, t, ficha, alvo)
                    linhas.append({"nivel": nivel, "tipo": tipo, "pontos": pt, "arma": n, "nome": x["nome"], "municao": m["arq"] if m else "", "nome_municao": m["nome"] if m else "", "dura": dura,
                                   "rodada": v[0], "ataques": v[1], "chance": v[2], "golpe": v[3], "marca": ("*" if g["outros"] and m else "") + ("+" if (k or g)["volta"] else "")})
    return {"linhas": linhas, "alvos": {n: juntar(alv, j[-2:] if n > 1 else j) for n, j in MOMENTOS.items()}}


def melhores(linhas, dura):
    """{(nivel, pontos): {tipo: a melhor linha}}"""
    out = {}
    for x in linhas:
        if dura and not x["dura"]:
            continue
        d = out.setdefault((x["nivel"], x["pontos"]), {})
        if x["tipo"] not in d or x["rodada"] > d[x["tipo"]]["rodada"]:
            d[x["tipo"]] = x
    return out


def medianas(linhas, dura, quantas=5):
    """{(nivel, pontos): {tipo: mediana das QUANTAS melhores armas de nome diferente}}: um item raro nao fala pelo tipo inteiro"""
    d = {}
    for x in linhas:
        if x["dura"] or not dura:
            v = d.setdefault((x["nivel"], x["pontos"]), {}).setdefault(x["tipo"], {})
            v[x["nome"]] = max(v.get(x["nome"], 0), x["rodada"])
    return {k: {tp: round(statistics.median(sorted(v.values())[-quantas:]), 1) for tp, v in e.items()} for k, e in d.items()}


def abaixo(por_tipo, limite):
    """tipos que ficam mais de LIMITE % atras do melhor; quem nem existe naquele momento entra como None"""
    topo = max(x["rodada"] for x in por_tipo.values())
    return {t: None if t not in por_tipo else round(100 * (1 - por_tipo[t]["rodada"] / topo)) for t in TIPOS if t not in por_tipo or por_tipo[t]["rodada"] < topo * (1 - limite / 100)}


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--forca", type=int, default=18)
    a.add_argument("--excepcional", type=int, default=0)
    a.add_argument("--destreza", type=int, default=18)
    a.add_argument("--limite", type=int, default=20)
    a.add_argument("--quem", help="as 12 melhores combinacoes de um tipo, por momento, com 5 pontos")
    a.add_argument("--simular", default="", help="ataques por rodada a mais por tipo, so na conta: 'funda=1,besta leve=1,besta pesada=0.5'")
    a.add_argument("--json", type=Path)
    a = a.parse_args(argv)
    simula = {k.strip(): float(v) for k, _, v in (x.partition("=") for x in a.simular.split(",") if x)}
    if ruins := set(simula) - set(TIPOS):
        raise SystemExit(f"nao conheco: {', '.join(sorted(ruins))}")
    m = medir(a.jogo.expanduser(), (a.forca, a.excepcional, a.destreza), simula)
    if a.json:
        a.json.write_text(json.dumps(m, ensure_ascii=False))
    ruim = 0
    for dura, titulo in ((True, "SEM FIM (municao de estoque infinito, ou arma que volta)"), (False, "MELHOR ALCANCAVEL (mesmo contada)")):
        print(f"\n== {titulo}; dano por rodada (ataques x chance x golpe)")
        meio = medianas(m["linhas"], dura)
        for (nv, pt), d in sorted(melhores(m["linhas"], dura).items()):
            fora = abaixo(d, a.limite)
            ruim += len(fora)
            print(f"nivel {nv:2} pontos {pt} CA {m['alvos'][nv]['ca']:g} | " + " | ".join(f"{t} {d[t]['rodada']} ({d[t]['ataques']:g}x{d[t]['chance']:.0%}x{d[t]['golpe']})" if t in d else f"{t} NAO HA" for t in TIPOS))
            print("     mediana das 5 melhores: " + " | ".join(f"{t} {meio[nv, pt][t]}" for t in TIPOS if t in meio[nv, pt]))
            print("     abaixo do limite: " + (", ".join(f"{t} {'-' if v is None else f'-{v}%'}" for t, v in fora.items()) or "nenhum"))
    if a.quem:
        for nv in MOMENTOS:
            v = sorted((x for x in m["linhas"] if x["nivel"] == nv and x["pontos"] == 5 and x["tipo"] == a.quem), key=lambda x: -x["rodada"])
            print(f"\n-- {a.quem}, nivel {nv}")
            for x in v[:12]:
                print(f"  {x['rodada']:6} {x['arma']:9}{re.sub(chr(10), ' ', x['nome'])[:38]:39}{x['municao']:9}{x['nome_municao'][:30]:31}{'sem fim' if x['dura'] else ''}{x['marca']}")
    return int(bool(ruim))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit as e:  # recado de falta de dado sai 2, para nao se confundir com "ha arma acima" (1)
        if isinstance(e.code, str):
            print(e.code, file=sys.stderr)
            sys.exit(2)
        raise
