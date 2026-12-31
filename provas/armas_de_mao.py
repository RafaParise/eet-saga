#!/usr/bin/env python3
"""armas_de_mao.py - P340: dano por rodada de toda arma de mao que se alcanca em cada momento da saga, e quais ficam muito acima das outras (so le; pc-linux, 29/12/2026)

Conta: ataques x chance de acertar x golpe, com as tabelas do jogo dado, a ficha e os alvos de armas_de_longe.py. No golpe entram:
  dado + bonus + pericia + Forca (a da arma, se ela fixa ou soma Forca) + dano extra direto, por arquivo .eff (177) e por magia chamada ao acertar (146 e 326), com a chance e a salvaguarda mediana dos inimigos; veneno vale uma vez por rodada.
Fora da conta e em coluna propria: DERRUBA = chance por rodada de tirar o alvo da luta (morte, atordoar, paralisar, petrificar, dormir...), e o que dura menos de uma rodada vale so a parte dela; CONTRA = dano extra so contra um tipo de criatura.
Referencia do momento = mediana, entre as pericias, da mediana das 5 melhores armas de cada uma (uma mao e duas maos separadas). ACIMA = passa a referencia em mais de LIMITE %.
NAO entra: kit, estilo, magia do grupo, critico, resistencia a magia, imunidade por encantamento, segunda arma, poder de usar (botao), protecao que a arma da a quem a segura.
Uso: python3 armas_de_mao.py JOGO [--forca 18] [--limite 40] [--derruba 25] [--pericia NOME] [--json ARQ]
Saida 0 = nenhuma acima; 1 = ha arma acima; 2 = falta dado
"""
import argparse
import json
import statistics
import struct
import sys
from pathlib import Path

import armas_de_longe as longe
from armas_de_longe import FERE, MOMENTOS, Leitor, alcance, ataques_da_tabela, ataques_do_byte, chance, efeitos, tabelas
from balanco_armas import PERICIAS

DERRUBA = {13: "mata", 45: "atordoa", 109: "paralisa", 134: "petrifica", 175: "paralisa", 185: "paralisa", 39: "derruba", 209: "mata", 210: "atordoa", 238: "desintegra", 157: "prende", 154: "prende", 211: "aprisiona"}
ETERNOS = {13, 134, 209, 211, 238}  # morte, pedra, prisao e desintegrar nao tem duracao
SALVAS = {0: 4, 1: 3, 2: 0, 3: 1, 4: 2}  # bit da salvaguarda no efeito -> posicao na ficha (morte, varinha, polimorfia, sopro, magia)
GUERREIROS = {0x0800: "guerreiro", 0x100000: "paladino", 0x200000: "patrulheiro"}


def texto(b):
    return b.split(b"\0")[0].decode("latin-1").lower()


def falha(salva, bonus, fichas):
    """chance de o alvo falhar: a melhor salvaguarda dele entre as que o efeito aceita"""
    s = [fichas[SALVAS[b]] for b in SALVAS if salva & (1 << b)]
    return 1.0 if not s else max(0.0, min(1.0, (min(s) - 1 - bonus) / 20))


def ler_efeitos(d, o, n):
    """efeitos curtos (0x30) de item ou magia, num formato so"""
    for i in range(n):
        p = o + 0x30 * i
        if p + 0x30 > len(d):
            return
        op, alvo = struct.unpack_from("<HB", d, p)
        p1, p2 = struct.unpack_from("<iI", d, p + 4)
        dur, = struct.unpack_from("<I", d, p + 0x0E)
        nd, ld, salva, bs, esp = struct.unpack_from("<IIIiI", d, p + 0x1C)
        yield {"op": op, "alvo": alvo, "p1": p1, "p2": p2, "dur": dur, "chance": max(0, min(100, d[p + 0x12] - d[p + 0x13] + 1)) / 100, "res": texto(d[p + 0x14:p + 0x1C]), "n": nd, "lados": ld, "salva": salva, "bs": bs, "esp": esp}


def ler_eff(d):
    """arquivo .eff v2, no mesmo formato"""
    if len(d) < 0x4C or d[:4] != b"EFF ":
        return None
    op, alvo, _, p1, p2 = struct.unpack_from("<IIIiI", d, 0x10)
    a, b = struct.unpack_from("<HH", d, 0x2C)
    nd, ld, salva, bs, esp = struct.unpack_from("<IIIiI", d, 0x38)
    return {"op": op, "alvo": alvo, "p1": p1, "p2": p2, "dur": struct.unpack_from("<I", d, 0x28)[0], "chance": max(0, min(100, a - b + 1)) / 100, "res": texto(d[0x30:0x38]), "n": nd, "lados": ld, "salva": salva, "bs": bs, "esp": esp}


def soma(golpe, fichas, ler, nivel=1, fundo=0):
    """junta o que os efeitos fazem no alvo: {dano, fixo (por rodada), contra, derruba {nome: chance}, outros}. ler(nome, tipo) devolve os bytes"""
    t = {"dano": 0.0, "fixo": 0.0, "contra": 0.0, "derruba": {}, "outros": set()}
    for e in golpe:
        if e["alvo"] == 1:  # em quem segura
            continue
        f = falha(e["salva"], e["bs"], fichas) * e["chance"]
        if e["op"] == 12:
            v = max(0, e["p1"] + e["n"] * (e["lados"] + 1) / 2)
            if e["salva"] & longe.SO_EM_VOLTA:
                continue
            metade = e["esp"] & 0x100 and e["salva"] & 0x1F
            t["dano"] += v * (f + (e["chance"] - f) / 2 if metade else f)
        elif e["op"] == 25:  # veneno: tipo 2 = p1 por segundo; tipo 3 = 1 a cada p1 segundos; os outros contam 1 por segundo
            ritmo = e["p1"] if e["p2"] == 2 else 1 / max(1, e["p1"]) if e["p2"] == 3 else 1
            t["fixo"] += f * max(0, ritmo) * min(6, e["dur"] or 6)
        elif e["op"] in DERRUBA:
            k = DERRUBA[e["op"]]
            if e["op"] not in ETERNOS and e["dur"]:  # meia rodada no chao vale metade
                f *= min(1, e["dur"] / 6)
            t["derruba"][k] = 1 - (1 - t["derruba"].get(k, 0)) * (1 - f)
        elif e["op"] in (177, 146, 326) and e["res"] and fundo < 3:
            if e["op"] == 177:
                x = ler_eff(ler(e["res"], "eff"))
                dentro, todos = [x] if x else [], e["p1"] == 0
            else:
                dentro, todos = magia(ler(e["res"], "spl"), nivel), e["op"] == 146 or not e["p2"]
            espera = max((x["dur"] for x in dentro if x["op"] in (318, 324) and x["res"] == e["res"]), default=0)
            y = soma([{**x, "alvo": 2} if x["alvo"] != 1 else x for x in dentro], fichas, ler, nivel, fundo + 1)
            if not todos:  # so contra um tipo de criatura
                t["contra"] += f * (y["dano"] + y["fixo"])
                t["outros"] |= {f"{k} (so contra um tipo)" for k in y["derruba"]}
                continue
            if espera:  # a magia barra a si mesma: uma por rodada, ou menos
                t["fixo"] += f * y["dano"] / max(1, espera / 6)
            else:
                t["dano"] += f * y["dano"]
            t["fixo"] += f * y["fixo"]
            t["contra"] += f * y["contra"]
            t["outros"] |= y["outros"]
            for k, v in y["derruba"].items():
                t["derruba"][k] = 1 - (1 - t["derruba"].get(k, 0)) * (1 - f * v)
        elif e["op"] not in (139, 141, 142, 174, 215, 318, 324, 321, 50, 61):  # texto, som e brilho nao contam
            t["outros"].add(str(e["op"]))
    return t


def magia(d, nivel):
    """efeitos do cabecalho de maior nivel que o NIVEL alcanca"""
    if d[:4] != b"SPL " or len(d) < 0x72:
        return []
    o, n, fo = struct.unpack_from("<IHI", d, 0x64)
    hs = [p for p in range(o, o + 0x28 * n, 0x28) if p + 0x28 <= len(d) and struct.unpack_from("<H", d, p + 0x10)[0] <= max(1, nivel)]
    if not hs:
        return []
    q, k = struct.unpack_from("<HH", d, hs[-1] + 0x1E)
    return list(ler_efeitos(d, fo + 0x30 * k, q))


def ler_arma(l, n, d):
    """a arma de mao, ou None"""
    if d[:4] != b"ITM " or len(d) < 0x72 or not d[0x18] & 4 or d[0x31] not in PERICIAS or d[0x31] in longe.LANCADOR:
        return None
    o, q, oe, ini, nv = struct.unpack_from("<IHIHH", d, 0x64)
    uso, = struct.unpack_from("<I", d, 0x1E)
    x = {"arq": n, "nome": (l.txt(struct.unpack_from("<i", d, 12)[0]) or l.txt(struct.unpack_from("<i", d, 8)[0]) or "").replace("\n", " "), "pericia": PERICIAS[d[0x31]], "enc": struct.unpack_from("<I", d, 0x60)[0],
         "nivel": struct.unpack_from("<H", d, 0x24)[0], "duas": bool(d[0x18] & 2), "quem": [v for k, v in GUERREIROS.items() if not uso & k], "ataques": 1, "mais": 0, "final": None, "dobra": False, "forca": None, "forca_mais": 0, "golpes": []}
    for e in ler_efeitos(d, oe + 0x30 * ini, nv):
        if e["op"] == 1 and e["p2"] == 1:
            x["ataques"] = ataques_do_byte(e["p1"])
        elif e["op"] == 1 and e["p2"] == 3:  # valor final: nada mais soma (a Esmagadora de Chesley reduz a 1)
            x["final"] = ataques_do_byte(e["p1"])
        elif e["op"] == 1 and e["p2"] == 0:
            x["mais"] += ataques_do_byte(e["p1"]) if e["p1"] >= 0 else 0
        elif e["op"] == 16:
            x["dobra"], x["mais"] = x["dobra"] or e["p2"] == 1, x["mais"] + (e["p2"] == 0)
        elif e["op"] == 44 and e["p2"] == 1:
            x["forca"] = e["p1"]
        elif e["op"] == 44 and e["p2"] == 0:
            x["forca_mais"] += e["p1"]
    for p in range(o, o + 0x38 * q, 0x38):
        if p + 0x38 <= len(d) and d[p] == 1:
            th, lados = struct.unpack_from("<hB", d, p + 0x14)
            bonus, fere, nf, k = struct.unpack_from("<hHHH", d, p + 0x1A)
            fl, = struct.unpack_from("<I", d, p + 0x26)
            x["golpes"].append({"acerto": th, "dado": d[p + 0x18] * (lados + 1) / 2, "bonus": bonus, "fere": FERE.get(fere, {5: "esm", 6: "perf", 7: "perf", 8: "corte"}.get(fere, "")), "forca": bool(fl & 1), "efeitos": list(ler_efeitos(d, oe + 0x30 * k, nf))})
    return x if x["golpes"] else None


def por_rodada(x, g, nivel, pontos, t, forca, alvo, extra):
    hit, dam, *_ = t["esp"][pontos]
    fo = min(25, max(forca, x["forca"] or 0) + x["forca_mais"])
    f_hit, f_dano = t["forca"][fo][:2] if g["forca"] else (0, 0)
    atq = min(5, x["ataques"] + x["mais"] + ataques_da_tabela(t["atk"][pontos][min(nivel, 50) - 1])) * (2 if x["dobra"] else 1)
    atq = atq if x["final"] is None else x["final"]
    golpe = max(0, g["dado"] + g["bonus"] + dam + f_dano) * (1 - alvo["res"].get(g["fere"], 0) / 100) + extra["dano"]
    tac0 = t["thac0"][min(nivel, len(t["thac0"])) - 1] - hit - g["acerto"] - f_hit
    c = chance(tac0, alvo["ca"])
    um = 1 - (1 - c) ** atq
    cai = 1 - (1 - c * (1 - _nenhum(extra["derruba"]))) ** atq
    return {"rodada": round(atq * c * golpe + extra["fixo"] * um, 1), "ataques": atq, "chance": c, "golpe": round(golpe, 1), "tac0": tac0, "fixo": extra["fixo"], "derruba": round(100 * cai), "contra": round(atq * c * extra["contra"], 1)}


def _nenhum(d):
    r = 1.0
    for v in d.values():
        r *= 1 - v
    return r


def salvas(l, alc, jogos):
    v = []
    for j in jogos:
        for n in alc[j]["cre"]:
            d = l.ler(n, "cre")
            if d[:8] == b"CRE V1.0" and d[0x270] >= 200 and struct.unpack_from("<I", d, 0x14)[0]:
                v.append(d[0x54:0x59])
    if not v:
        raise SystemExit("SEM PROVA: nenhuma salvaguarda lida")
    return [statistics.median(x[i] for x in v) for i in range(5)]


def medir(jogo, forca, pontos=5, l=None):
    """l = leitor pronto (o SemLuth, por exemplo)"""
    l = l or Leitor(jogo)
    longe.sem_luth(set(l.nomes("cre")))
    alc, t = alcance(l), tabelas(l)
    itens = {n: x for n in l.nomes("itm") if (x := ler_arma(l, n, l.ler(n, "itm")))}
    alv, linhas, fichas = longe.alvos(l, alc), [], {}
    for nivel, jogos in MOMENTOS.items():
        ult = jogos[-2:] if nivel > 1 else jogos
        alvo, fichas[nivel] = longe.juntar(alv, ult), salvas(l, alc, ult)
        for n in sorted(set().union(*(alc[j]["itm"] for j in jogos)) & set(itens)):
            x = itens[n]
            if x["nivel"] > nivel:
                continue
            v = []
            for g in x["golpes"]:
                ex = soma(g["efeitos"], fichas[nivel], l.ler)
                v.append({**por_rodada(x, g, nivel, pontos, t, forca, alvo, ex), "como": sorted(ex["derruba"]), "outros": sorted(ex["outros"])})
            r = max(v, key=lambda y: y["rodada"])
            linhas.append({"nivel": nivel, "arma": n, "nome": x["nome"], "enc": x["enc"], "pericia": x["pericia"], "duas": x["duas"], "quem": x["quem"], "forca": x["forca"], **r})
    return {"linhas": linhas, "salvas": fichas}


def referencias(linhas, quantas=5):
    """{(nivel, duas): mediana entre as pericias da mediana das QUANTAS melhores de nome diferente}"""
    d = {}
    for x in linhas:
        if x["quem"]:
            v = d.setdefault((x["nivel"], x["duas"]), {}).setdefault(x["pericia"], {})
            v[x["nome"]] = max(v.get(x["nome"], 0), x["rodada"])
    return {k: round(statistics.median(statistics.median(sorted(v.values())[-quantas:]) for v in p.values()), 1) for k, p in d.items()}


def acima(linhas, ref, limite, derruba):
    """armas que passam o limite no dano, ou que tiram o alvo da luta demais; o mesmo nome conta uma vez por momento"""
    out = {}
    for x in linhas:
        if not x["quem"]:
            continue
        mais = round(100 * (x["rodada"] / ref[x["nivel"], x["duas"]] - 1))
        if mais > limite or x["derruba"] >= derruba:
            k = x["nivel"], x["nome"]
            if k not in out or x["rodada"] > out[k]["rodada"]:
                out[k] = {**x, "mais": mais}
    return sorted(out.values(), key=lambda x: (x["nivel"], -x["rodada"]))


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--forca", type=int, default=18)
    a.add_argument("--pontos", type=int, default=5)
    a.add_argument("--limite", type=int, default=40)
    a.add_argument("--derruba", type=int, default=25)
    a.add_argument("--pericia", help="as 10 melhores de uma pericia por momento")
    a.add_argument("--json", type=Path)
    a = a.parse_args(argv)
    m = medir(a.jogo.expanduser(), a.forca, a.pontos)
    if a.json:
        a.json.write_text(json.dumps(m, ensure_ascii=False))
    ref = referencias(m["linhas"])
    fora = acima(m["linhas"], ref, a.limite, a.derruba)
    for nv in MOMENTOS:
        v = [x for x in m["linhas"] if x["nivel"] == nv]
        print(f"\n== nivel {nv}, Forca {a.forca}, {a.pontos} pontos: {len(v)} armas; referencia uma mao {ref.get((nv, False))}, duas maos {ref.get((nv, True))}; salvaguardas {m['salvas'][nv]}")
        for x in [x for x in fora if x["nivel"] == nv] if not a.pericia else sorted((x for x in v if x["pericia"] == a.pericia), key=lambda x: -x["rodada"])[:10]:
            print(f"  {x['rodada']:6} {str(x.get('mais', '')) + '%':>6} {x['arma']:9}+{x['enc']} {x['nome'][:36]:37}{x['pericia'][:12]:13}{'2m' if x['duas'] else '1m'} {x['ataques']:g}x{x['chance']:.0%}x{x['golpe']}"
                  + (f" DERRUBA {x['derruba']}% {'/'.join(x['como'])}" if x["derruba"] else "") + (f" CONTRA +{x['contra']}" if x["contra"] else "") + (f" Forca {x['forca']}" if x["forca"] else "") + ("" if "guerreiro" in x["quem"] else f" [{'/'.join(x['quem']) or 'outros'}]"))
    return int(bool(fora))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit as e:  # recado de falta de dado sai 2, para nao se confundir com "ha arma acima" (1)
        if isinstance(e.code, str):
            print(e.code, file=sys.stderr)
            sys.exit(2)
        raise
