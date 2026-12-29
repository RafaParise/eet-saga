#!/usr/bin/env python3
"""itens_vestidos.py - P340: quanto cada item que se VESTE (e a protecao que a arma da a quem a segura) muda a luta, por lugar do corpo e por momento da saga, e quais ficam muito acima dos outros do mesmo lugar (so le; pc-linux, 29/12/2026)

Heroi da conta: guerreiro do nivel do momento, Forca 18, Destreza 16, espada de dado 4,5 com o encanto do momento, armadura e escudo de referencia (os do meio entre os 5 melhores). Poe-se UM item e mede-se o que muda:
  BATE     = dano por rodada a mais, em % (Forca, acerto, dano, ataques, pressa)
  AGUENTA  = rodadas de pancada a mais, em % (CA geral e por tipo, resistencia fisica, vida; quatro tipos de dano em partes iguais, acerto mediano dos 10% de inimigos que dao mais experiencia, sem a Forca e a arma deles)
  ESCAPA   = pontos a menos na chance de uma magia de estado pegar (cinco salvaguardas e resistencia a magia)
  ELEMENTO = pontos a menos no dano de fogo, frio, raio, acido e magia que passa
  IMUNE    = quantos estados que tiram da luta ele barra; ESPECIAL = o que nao cabe em conta (pressa, magia dobrada, imune a arma...)
Referencia do lugar no momento = a mediana dos 5 melhores de nome diferente, em cada medida. ACIMA = passa dela em mais de --limite % (BATE, AGUENTA), --pontos-limite pontos (ESCAPA, ELEMENTO) ou --imunes estados.
NAO entra: kit, estilo, magia do grupo, poder de usar (botao), efeito so para outra classe, magia que o item barra pelo nome (206, 318), "nao acumula com outro item magico", conjunto de dois itens.
Uso: python3 itens_vestidos.py JOGO [--forca 18] [--limite 40] [--pontos-limite 25] [--imunes 4] [--lugar NOME] [--json ARQ]
Saida 0 = nenhum acima; 1 = ha item acima; 2 = falta dado
"""
import argparse
import json
import statistics
import struct
import sys
from pathlib import Path

import armas_de_longe as longe
from armas_de_longe import MOMENTOS, Leitor, alcance, ataques_da_tabela, ataques_do_byte, chance, tabela, tabelas
from armas_de_mao import GUERREIROS, PERICIAS, ler_eff, ler_efeitos

LUGAR = {2: "armadura", **dict.fromkeys(range(60, 69), "armadura"), **dict.fromkeys((12, 41, 47, 49, 53), "escudo"), 7: "elmo", 72: "elmo", 1: "amuleto", 3: "cinto", 4: "bota", 6: "luva", 73: "luva", 10: "anel", 32: "manto"}
LUGARES = ("armadura", "escudo", "elmo", "amuleto", "cinto", "bota", "luva", "anel", "manto", "arma de uma mao", "arma de duas maos")
CLASSES = {0x800: "guerreiro", 0x100000: "paladino", 0x200000: "patrulheiro", 0x80: "clerigo", 0x40000000: "druida", 0x400000: "ladrao", 0x40: "bardo", 0x40000: "mago"}
ENCANTO = {1: 1, 10: 3, 20: 4, 30: 5}
TIPOS = ("esm", "dist", "perf", "corte")
CA_TIPO = {1: "esm", 2: "dist", 4: "perf", 8: "corte"}
FISICA = {86: "corte", 87: "esm", 88: "perf", 89: "dist"}
ELEMENTOS = {27: "acido", 28: "frio", 29: "raio", 30: "fogo", 31: "magia"}
SALVA = {33: 0, 34: 1, 35: 2, 36: 3, 37: 4}
ESTADOS = {13: "morte", 24: "medo", 5: "encanto", 45: "atordoar", 39: "sono", 109: "paralisia", 175: "paralisia", 185: "paralisia", 128: "confusao", 134: "pedra", 216: "dreno de nivel", 211: "prisao", 40: "lentidao", 74: "cegueira", 38: "silencio",
           76: "debilidade", 157: "teia", 154: "enredar", 25: "veneno", 78: "doenca", 3: "furia", 238: "desintegrar", 209: "palavra de morte", 210: "atordoar", 217: "sono"}
ESPECIAL = {20: "invisivel", 120: "imune a arma", 102: "imune a magia ate o nivel", 100: "protegido de um tipo de criatura", 145: "IMPEDE conjurar", 163: "acao livre", 292: "imune a golpe pelas costas", 232: "gatilho", 272: "efeito que se repete", 119: "imagens", 65: "borrado",
            197: "devolve projetil", 198: "devolve efeito", 199: "devolve magia por nivel", 200: "devolve magia", 201: "absorve magia", 191: "nivel de conjurador", 189: "conjura mais rapido", 83: "imune a projetil"}


FORA = {"bdentang": "e o efeito da magia Emaranhar: prende quem o recebe (154) e ninguem o guarda"}


def nada():
    return {"ca": 0, "ca_tipo": dict.fromkeys(TIPOS, 0), "ca_base": 10, "fis": dict.fromkeys(TIPOS, 0), "ele": dict.fromkeys(ELEMENTOS.values(), 0), "salva": [0] * 5, "rm": 0, "vida": 0, "forca": None, "forca_mais": 0, "des": None, "des_mais": 0,
            "acerto": 0, "dano": 0, "ataques": 0, "dobra": False, "imune": set(), "especial": set()}


def juntar_efeitos(x, efs, ler, fundo=0):
    """soma em x o que os efeitos de vestir fazem no guerreiro"""
    for e in efs:
        op, a, b = e["op"], e["p1"], e["p2"]
        if op == 0:
            if b == 16:
                x["ca_base"] = min(x["ca_base"], a)
            elif b == 0:
                x["ca"] += a
            else:
                for k, t in CA_TIPO.items():
                    x["ca_tipo"][t] += a if b & k else 0
        elif op in FISICA or op in ELEMENTOS:
            d, k = (x["fis"], FISICA[op]) if op in FISICA else (x["ele"], ELEMENTOS[op])
            d[k] = d[k] + a if b == 0 else a if b == 1 else d[k]
        elif op in SALVA and b == 0:
            x["salva"][SALVA[op]] += a
        elif op == 325 and b == 0:
            x["salva"] = [s + a for s in x["salva"]]
        elif op == 166:
            x["rm"] = x["rm"] + a if b == 0 else a
        elif op == 18 and b in (0, 3):  # 3 = aumenta o maximo, sem curar
            x["vida"] += a
        elif op in (44, 15):
            k = "forca" if op == 44 else "des"
            if b == 0:
                x[k + "_mais"] += a
            elif b == 1:
                x[k] = a
        elif op in (54, 278, 284, 306) and b == 0:
            x["acerto"] += a
        elif op in (73, 285) and b == 0:
            x["dano"] += a
        elif op == 1 and b == 0:
            x["ataques"] += ataques_do_byte(a) if a >= 0 else a
        elif op in (16, 317):
            if b == 1:
                x["dobra"] = True
            elif b == 0:
                x["ataques"] += 1
            x["especial"].add("pressa")
        elif op == 101 and b in ESTADOS:
            x["imune"].add(ESTADOS[b])
        elif op in (42, 62):
            quem = "de mago" if op == 42 else "de clerigo"
            x["especial"].add(f"dobra as magias {quem} ate o nivel {a}" if b == 0 else f"dobra as magias {quem} do nivel {a}" if b & 0x200 else f"+{a * bin(b & 0x1FF).count('1')} magias {quem}")
        elif op == 98 and b in (2, 3):
            v = a * 6 if b == 2 else 6 / max(1, a)
            if v >= 1:
                x["especial"].add(f"cura {v:g} por rodada")
        elif op == 301:
            x["especial"].add("critico mais facil ou mais forte")
        elif op == 177 and e["res"] and fundo < 2:
            y = ler_eff(ler(e["res"], "eff"))
            if y and (a == 0 or b == 2 or (b, a) in ((5, 2), (3, 1))):  # todos, aliado, guerreiro, humanoide
                juntar_efeitos(x, [y], ler, fundo + 1)
            elif y:
                x["especial"].add("efeito so para um tipo de heroi")
        elif op in ESPECIAL:
            x["especial"].add(ESPECIAL[op] + (f" {a}" if op == 102 else ""))
    return x


def ler_item(l, n, d):
    if d[:4] != b"ITM " or len(d) < 0x72 or not d[0x18] & 4:
        return None
    cat, uso = struct.unpack_from("<HI", d, 0x1C)
    lugar = LUGAR.get(cat)
    if not lugar and d[0x31] in PERICIAS:
        lugar = "arma de duas maos" if d[0x18] & 2 else "arma de uma mao"
    quem = [v for k, v in CLASSES.items() if not uso & k]
    if n in FORA or not lugar or not quem or not any(l.txt(struct.unpack_from("<i", d, k)[0]) for k in (0x50, 0x54)):  # sem descricao = peca de criatura, nao tesouro
        return None
    oe, ini, nv = struct.unpack_from("<IHH", d, 0x6A)
    nome = l.txt(struct.unpack_from("<i", d, 12)[0]) or l.txt(struct.unpack_from("<i", d, 8)[0]) or ""
    return {"arq": n, "nome": nome.replace("\n", " "), "lugar": lugar, "quem": quem, "nivel": struct.unpack_from("<H", d, 0x24)[0], **juntar_efeitos(nada(), ler_efeitos(d, oe + 0x30 * ini, nv), l.ler)}


def somar(*itens):
    """o heroi com varios itens"""
    r = nada()
    for x in itens:
        for k in ("ca", "rm", "vida", "forca_mais", "des_mais", "acerto", "dano", "ataques"):
            r[k] += x[k]
        r["ca_base"] = min(r["ca_base"], x["ca_base"])
        r["dobra"] |= x["dobra"]
        r["salva"] = [a + b for a, b in zip(r["salva"], x["salva"])]
        for k in ("ca_tipo", "fis", "ele"):
            r[k] = {t: r[k][t] + x[k][t] for t in r[k]}
        for k in ("forca", "des"):
            r[k] = x[k] if x[k] is not None else r[k]
    return r


def medidas(x, nivel, t, forca, alvo, inimigo, pontos=5, destreza=16, vida=(7.5, 9, 3)):
    """(dano por rodada, rodadas de pancada que aguenta, % de magia de estado que pega, % de dano de elemento que passa)"""
    fo = min(25, max(0, (forca if x["forca"] is None else max(x["forca"], forca)) + x["forca_mais"]))
    de = min(25, max(0, (destreza if x["des"] is None else max(x["des"], destreza)) + x["des_mais"]))
    hit, dam, *_ = t["esp"][pontos]
    atq = max(0.5, min(5, 1 + x["ataques"] + ataques_da_tabela(t["atk"][pontos][min(nivel, 50) - 1]))) * (2 if x["dobra"] else 1)
    c = chance(t["thac0"][min(nivel, len(t["thac0"])) - 1] - hit - ENCANTO[nivel] - x["acerto"] - t["forca"][fo][0], alvo["ca"])
    bate = atq * c * max(0, 4.5 + ENCANTO[nivel] + dam + t["forca"][fo][1] + x["dano"]) * (1 - alvo["res"]["corte"] / 100)
    ca = x["ca_base"] - x["ca"] + t["des"][de][2]
    leva = statistics.mean(chance(inimigo, ca - x["ca_tipo"][k]) * (1 - min(100, x["fis"][k]) / 100) for k in TIPOS)
    vida = max(1, vida[0] * min(nivel, vida[1]) + vida[2] * max(0, nivel - vida[1]) + x["vida"])
    passa = 1 - min(100, max(0, x["rm"])) / 100
    pega = statistics.mean(max(0, min(1, (t["salva"][i][min(nivel, 50) - 1] - x["salva"][i] - 1) / 20)) for i in range(5))
    return bate, vida / max(leva, 0.01), 100 * passa * pega, 100 * passa * statistics.mean(1 - min(100, x["ele"][k]) / 100 for k in x["ele"])


def comparar(antes, depois):
    return {"BATE": round(100 * (depois[0] / antes[0] - 1)), "AGUENTA": round(100 * (depois[1] / antes[1] - 1)), "ESCAPA": round(antes[2] - depois[2]), "ELEMENTO": round(antes[3] - depois[3])}


def acerto_dos_fortes(v):
    """TAC0 mediano dos 10% que dao mais experiencia. O mediano de todos erra 95% das vezes contra armadura boa, e ai CA nenhuma parecia valer (29/12)"""
    if not v:
        raise SystemExit("SEM PROVA: nenhum inimigo lido")
    return round(statistics.median(th for _, th in sorted(v, key=lambda x: -x[0])[:max(1, len(v) // 10)]))


def inimigo_do_momento(l, alc, jogos):
    return acerto_dos_fortes([(xp, struct.unpack_from("<b", d, 0x52)[0]) for j in jogos for n in alc[j]["cre"] if (d := l.ler(n, "cre"))[:8] == b"CRE V1.0" and d[0x270] >= 200 and (xp := struct.unpack_from("<I", d, 0x14)[0])])


def do_meio(itens, quantos=5):
    """o item do meio entre os QUANTOS que mais protegem da pancada (nome diferente)"""
    v = {}
    for ca, x in itens:
        if x["nome"] not in v or ca > v[x["nome"]][0]:
            v[x["nome"]] = (ca, x)
    m = sorted(v.values(), key=lambda y: (-y[0], y[1]["arq"]))[:quantos]
    if not m:
        raise SystemExit("SEM PROVA: nenhuma armadura ou escudo alcancavel")
    return m[len(m) // 2][1]


def medir(jogo, forca=18):
    l = Leitor(jogo)
    longe.sem_luth(set(l.nomes("cre")))
    alc, t = alcance(l), tabelas(l)
    _, s = tabela(l, "savewar")
    t["salva"] = [[int(v) for v in s[k]] for k in ("DEATH", "WANDS", "POLY", "BREATH", "SPELL")]
    itens = {n: x for n in l.nomes("itm") if (x := ler_item(l, n, l.ler(n, "itm")))}
    alv, linhas, base = longe.alvos(l, alc), [], {}
    for nivel, jogos in MOMENTOS.items():
        ult = jogos[-2:] if nivel > 1 else jogos
        alvo = longe.juntar(alv, ult)
        inimigo = inimigo_do_momento(l, alc, ult)
        aqui = [itens[n] for n in sorted(set().union(*(alc[j]["itm"] for j in jogos)) & set(itens)) if itens[n]["nivel"] <= nivel]
        m = lambda *x: medidas(somar(*x), nivel, t, forca, alvo, inimigo)  # noqa: E731
        arm = do_meio([(m(x)[1], x) for x in aqui if x["lugar"] == "armadura" and "guerreiro" in x["quem"]])
        esc = do_meio([(m(arm, x)[1], x) for x in aqui if x["lugar"] == "escudo" and "guerreiro" in x["quem"]])
        base[nivel] = {"armadura": arm["arq"], "escudo": esc["arq"], "acerto_inimigo": inimigo, "medidas": [round(v, 1) for v in m(arm, esc)]}
        for x in aqui:
            resto = [y for y in (arm, esc) if y["lugar"] != x["lugar"] and not (y is esc and x["lugar"] == "arma de duas maos")]
            r = comparar(m(*resto), m(*resto, x))
            if x["lugar"].startswith("arma "):
                r["BATE"] = 0  # o dano da arma esta em armas_de_mao.py
            linhas.append({"nivel": nivel, "arq": x["arq"], "nome": x["nome"], "lugar": x["lugar"], "quem": x["quem"], **r, "IMUNE": sorted(x["imune"]), "especial": sorted(x["especial"])})
    return {"linhas": linhas, "base": base}


MEDIDAS = ("BATE", "AGUENTA", "ESCAPA", "ELEMENTO", "IMUNE")


def valor(x, k):
    return len(x[k]) if k == "IMUNE" else x[k]


def referencias(linhas, quantos=5):
    """{(nivel, lugar): {medida: mediana dos QUANTOS melhores de nome diferente}}"""
    d = {}
    for x in linhas:
        for k in MEDIDAS:
            v = d.setdefault((x["nivel"], x["lugar"]), {}).setdefault(k, {})
            v[x["nome"]] = max(v.get(x["nome"], 0), valor(x, k))
    return {c: {k: statistics.median(sorted(v.values())[-quantos:]) for k, v in m.items()} for c, m in d.items()}


def acima(linhas, ref, limite, pontos, imunes):
    """itens que passam a referencia do lugar; o mesmo nome conta uma vez por momento e lugar"""
    out = {}
    for x in linhas:
        r, por = ref[x["nivel"], x["lugar"]], {}
        for k in MEDIDAS:
            v = valor(x, k)
            if k in ("BATE", "AGUENTA"):
                mais = 100 * ((100 + v) / (100 + r[k]) - 1)
                if mais > limite:
                    por[k] = round(mais)
            elif v - r[k] > (imunes if k == "IMUNE" else pontos):
                por[k] = round(v - r[k])
        if por:
            c = x["nivel"], x["lugar"], x["nome"]
            if c not in out or sum(por.values()) > sum(out[c]["por"].values()):
                out[c] = {**x, "por": por}
    return sorted(out.values(), key=lambda x: (x["nivel"], LUGARES.index(x["lugar"]), -sum(x["por"].values())))


def linha(x):
    return (f"  {x['lugar'][:17]:18}{x['arq']:9}{x['nome'][:36]:37}bate {x['BATE']:+4}% aguenta {x['AGUENTA']:+4}% escapa {x['ESCAPA']:+3} elemento {x['ELEMENTO']:+3} imune {len(x['IMUNE'])}"
            + (f"  ACIMA: {', '.join(f'{k} +{v}' for k, v in x['por'].items())}" if x.get("por") else "") + (f"  [{'; '.join(x['especial'])}]" if x["especial"] else "") + ("" if "guerreiro" in x["quem"] else f" ({'/'.join(x['quem'])})"))


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--forca", type=int, default=18)
    a.add_argument("--limite", type=float, default=40)
    a.add_argument("--pontos-limite", type=float, default=25)
    a.add_argument("--imunes", type=int, default=4)
    a.add_argument("--lugar", choices=LUGARES, help="os 12 melhores de um lugar por momento")
    a.add_argument("--json", type=Path)
    a = a.parse_args(argv)
    m = medir(a.jogo.expanduser(), a.forca)
    if a.json:
        a.json.write_text(json.dumps({**m, "base": {str(k): v for k, v in m["base"].items()}}, ensure_ascii=False))
    ref = referencias(m["linhas"])
    fora = acima(m["linhas"], ref, a.limite, a.pontos_limite, a.imunes)
    for nv in MOMENTOS:
        v = [x for x in m["linhas"] if x["nivel"] == nv]
        print(f"\n== nivel {nv}: {len(v)} itens; base {m['base'][nv]}")
        for g in LUGARES:
            if (nv, g) in ref and not a.lugar:
                print(f"  ref {g:18}" + " ".join(f"{k} {ref[nv, g][k]:g}" for k in MEDIDAS) + f"  ({sum(x['lugar'] == g for x in v)} itens)")
        for x in [x for x in fora if x["nivel"] == nv] if not a.lugar else sorted((x for x in v if x["lugar"] == a.lugar), key=lambda x: -(x["BATE"] + x["AGUENTA"] + x["ESCAPA"] + x["ELEMENTO"]))[:12]:
            print(linha(x))
    return int(bool(fora))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit as e:
        if isinstance(e.code, str):
            print(e.code, file=sys.stderr)
            sys.exit(2)
        raise
