#!/usr/bin/env python3
"""itens_dominados.py - P321: que item de vestir, varinha ou municao e dominado EM TUDO por outro, por classe que usa e por momento da saga (so le; pc-linux, 30/12/2026)

A e dominado por B na classe C quando, para C: mesmo lugar do corpo; B aparece no mesmo momento da saga ou antes; o encanto de B nao e maior; e B e igual ou melhor em CADA efeito, melhor em pelo menos um, sem prejuizo nem proibicao que A nao tenha.
DEFEITO = A dominado em TODAS as classes que o usam (cada uma pode ter o seu B). PARCIAL = so em algumas: e escolha, nao defeito.
A comparacao e efeito por efeito, nunca por nota. Efeito que o programa nao sabe se e bom ou ruim so passa se os dois tiverem igual: a duvida absolve A. Peso: 5 libras a menos ja e vantagem.
Encanto = o numero do nome (+2), ou o do arquivo; sem nenhum dos dois, nao se sabe e nao absolve. B so conta se custar ate --preco vezes o que A custa: acima disso e progressao dentro do mesmo jogo.
O mesmo nome conta uma vez: so e defeito se TODAS as copias dele forem dominadas. B de mesmo nome e outra versao do mesmo item: sai na lista VERSAO.
Listas a parte, que nao sao defeito: GENERICO (o "+N" e o "CA N" dos livros, que se acha aos montes) e SEM EFEITO (enfeite ou item de historia; e do P338). Fora: item comum (nao magico) e item maldito.
NAO entra: quantos existem, cor, atributo minimo. Dom que so vale contra um tipo de criatura entra como duvida.
Uso: python3 itens_dominados.py JOGO [--lugar NOME] [--preco 2] [--tudo] [--json ARQ]
Saida 0 = nenhum dominado; 1 = ha dominado; 2 = falta dado
"""
import argparse
import json
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path

import armas_de_longe as longe
from armas_de_longe import MOMENTOS, Leitor, alcance
from armas_de_mao import ler_eff, ler_efeitos
from itens_vestidos import FORA, LUGAR

LUGARES = {**LUGAR, 35: "varinha", 5: "flecha", 14: "bala de funda", 31: "virote"}
MUNICAO = ("flecha", "bala de funda", "virote")
# classe: (bit que a proibe, numero no class.ids)
CLASSES = {"guerreiro": (0x800, 2), "paladino": (0x100000, 6), "patrulheiro": (0x200000, 12), "clerigo": (0x80, 3), "druida": (0x40000000, 11), "ladrao": (0x400000, 4), "bardo": (0x40, 5), "mago": (0x40000, 1), "monge": (0x20000000, 20)}
DE_CLASSE = 0x7FFFC0 | 0x60000000  # bits de classe e multiclasse; o resto e tendencia e raca
RACAS = 0x9F800000 & ~DE_CLASSE
LEVE = 5
CRITICO = 0x2000000  # inverte a protecao contra golpe critico: o elmo a tem, o resto nao
GENERICO = re.compile(r"\+\d+(, \+\d+ contra .*)?$| CA \d$")
SO_DESENHO = {7, 8, 9, 50, 51, 52, 61, 65535, 66, 138, 139, 140, 141, 142, 169, 174, 215, 240, 267, 287, 291, 296, 327, 330, 338, 342}
# numero maior = melhor para quem veste. (6, 10, 15, 19, 44, 49, 97 atributos; 59, 90 a 92, 275 a 277 pericias)
MAIS = {1, 6, 10, 15, 18, 19, 21, 22, 23, 27, 28, 29, 30, 31, 33, 34, 35, 36, 37, 44, 49, 54, 59, 73, 84, 85, 86, 87, 88, 89, 90, 91, 92, 97, 126, 166, 167, 173, 176, 190, 191, 275, 276, 277, 278, 281, 282, 284, 285, 286, 288, 289, 305, 306, 325}
MENOS = {60, 93, 106}  # falha de magia, cansaco, moral em que foge: menor = melhor
TEM = {69, 83, 100, 102, 120, 163, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 212, 219, 292, 299, 318, 324, 20, 63, 119, 65, 129, 130, 133, 188, 193, 116}  # ter e bom; os dois iguais contam como iguais
RUIM = {144, 145, 180, 319}
CA_TIPO = {1: "esmagamento", 2: "projetil", 4: "perfuracao", 8: "corte"}


def vazio():
    return {"num": defaultdict(float), "tem": set(), "ruim": set(), "duvida": set()}


def por_efeito(v, e, existe):
    """soma um efeito de vestir em v = {num: maior e melhor, tem: ter e bom, ruim: ter e mau, duvida: nao sei}"""
    op, a, b = e["op"], e["p1"], e["p2"]
    if op in SO_DESENHO or op == 328 or (op == 101 and b in SO_DESENHO):  # 328 = so um sinal na ficha: o efeito de verdade vem ao lado
        return v
    if e["chance"] < 1:
        v["duvida"].add((op, a, b, e["res"], e["chance"]))
    elif op == 0 and b == 16:
        v["num"]["CA de base"] = max(v["num"].get("CA de base", 0), 10 - a)
    elif op == 0:
        for k, t in CA_TIPO.items():
            v["num"][f"CA {t}"] += a if b == 0 or b & k else 0
    elif op == 325 and b == 0:
        for k in range(33, 38):
            v["num"][k, 0] += a
    elif op in MAIS and b in (0, 1, 2, 3):
        b = 0 if (op, b) == (18, 3) else b
        a = a if op != 1 or a < 0 else longe.ataques_do_byte(a)
        v["num"][op, b] = v["num"][op, b] + a if b == 0 else a
    elif op in MENOS:
        v["num"][op, b] -= a
    elif op in (42, 62):
        dobra = b == 0 or b & 0x200
        for i in range(9):
            if (i < a if b == 0 else i + 1 == a) if dobra else b >> i & 1:
                v["num"][op, "dobra" if dobra else "mais", i + 1] += 1 if dobra else a
    elif op == 98 and b in (2, 3):
        v["num"]["cura por rodada"] += a * 6 if b == 2 else 6 / max(1, a)
    elif op == 101:
        v["tem"].add((101, b))
    elif op in (206, 318, 207) and e["res"] and not existe(e["res"]):
        pass  # barra magia que nao existe no jogo
    elif op in TEM:
        v["tem"].add((op, a if op in (100, 102, 219, 120, 205, 324) else 0, b if op not in (206, 318, 207) else 0, e["res"]))
    elif op in RUIM:
        v["ruim"].add((op, a, b))
    else:
        v["duvida"].add((op, a, b, e["res"]))
    return v


def efeitos_da_classe(efs, ler, numero, fundo=0):
    """os efeitos com o que ha dentro dos .eff (177); o que e de outra classe sai"""
    for e in efs:
        if e["op"] != 177 or fundo > 2:
            yield e
        elif y := ler_eff(ler(e["res"], "eff")):
            if e["p1"] == 0 or e["p2"] == 2 or (e["p2"], e["p1"]) in ((5, numero), (3, 1)):
                yield from efeitos_da_classe([{**y, "chance": min(e["chance"], y["chance"])}], ler, numero, fundo + 1)
            elif e["p2"] != 5:
                yield {**e, "op": 177}


def botoes(d):
    """{(o que faz): (cargas, volta todo dia)} de cada poder que se usa"""
    o, n, oe = struct.unpack_from("<IHI", d, 0x64)
    out = {}
    for i in range(n):
        p = o + 0x38 * i
        if d[p] != 3 and not (d[p] and struct.unpack_from("<H", d, 0x1C)[0] == 35):
            continue
        q, k, cargas, gasta = struct.unpack_from("<4H", d, p + 0x1E)
        faz = frozenset((e["op"], e["p1"], e["p2"], e["res"], e["n"], e["lados"], e["dur"], e["salva"], e["bs"]) for e in ler_efeitos(d, oe + 0x30 * k, q) if e["op"] not in SO_DESENHO)
        c = d[p + 0xC], struct.unpack_from("<H", d, p + 0x2A)[0], faz  # alvo, projetil (a area), efeitos
        out[c] = max(out.get(c, (0, 0)), (cargas or 999, gasta))
    return out


def tiro(d):
    """a municao: dano medio, acerto, tipo de dano e o que faz no alvo"""
    v = vazio()
    o, n, oe = struct.unpack_from("<IHI", d, 0x64)
    if not n:
        return v
    acerto, = struct.unpack_from("<h", d, o + 0x14)
    lados, dados = d[o + 0x16], d[o + 0x18]
    mais, tipo, q, k = struct.unpack_from("<h", d, o + 0x1A)[0], *struct.unpack_from("<HHH", d, o + 0x1C)
    v["num"]["fere como +"] = struct.unpack_from("<I", d, 0x60)[0]  # quem so arma magica fere (29/12: sem isto a Flecha do Golpe Certo, que vale +5, saia dominada pela comum)
    v["num"]["acerto"] = acerto
    v["num"]["dano"] = dados * (lados + 1) / 2 + mais
    v["duvida"].add(("tipo de dano", tipo))
    for e in ler_efeitos(d, oe + 0x30 * k, q):
        if e["op"] in SO_DESENHO:
            continue
        if e["op"] == 12 and e["p2"] & 0xFFFF == 0:
            v["num"]["dano", e["p2"] >> 16, e["salva"], e["bs"]] += e["chance"] * (e["p1"] + e["n"] * (e["lados"] + 1) / 2)
        else:
            v["duvida"].add((e["op"], e["alvo"], e["p1"], e["p2"], e["res"], e["n"], e["lados"], e["dur"], e["chance"], e["salva"], e["bs"]))
    return v


def encanto(nome, d):
    """o do nome; senao o do arquivo; None = nao se sabe"""
    m = re.search(r"\+(\d+)", nome)
    return int(m[1]) if m else struct.unpack_from("<I", d, 0x60)[0] or None


def ler_item(l, n, d, sozinhos=(), existe=lambda n: True):
    if d[:4] != b"ITM " or len(d) < 0x72 or n in FORA or n.startswith("uvbau"):
        return None
    marcas, cat, uso = struct.unpack_from("<IHI", d, 0x18)
    lugar = LUGARES.get(cat)
    texto = [l.txt(struct.unpack_from("<i", d, k)[0]) for k in (0x50, 0x54)]
    if not lugar or not marcas & 4 or not any(texto):  # nao se larga, ou sem descricao: peca de criatura
        return None
    nome = l.txt(struct.unpack_from("<i", d, 12)[0]) or l.txt(struct.unpack_from("<i", d, 8)[0]) or ""
    oe, ini, nv = struct.unpack_from("<IHH", d, 0x6A)
    efs, classes = list(ler_efeitos(d, oe + 0x30 * ini, nv)), {}
    for c, (bit, numero) in CLASSES.items():
        if uso & bit:
            continue
        v = tiro(d) if lugar in MUNICAO else vazio()
        for e in efeitos_da_classe(efs, l.ler, numero):
            por_efeito(v, e, existe)
        if lugar == "armadura":  # na armadura a CA de base e o bonus se somam
            base = v["num"].pop("CA de base", 0)
            for t in CA_TIPO.values():
                v["num"][f"CA {t}"] += base
        if lugar not in MUNICAO and lugar != "varinha" and (cat == 7) != bool(marcas & CRITICO):
            v["tem"].add("protege de golpe critico")
        v["num"] = {k: x for k, x in v["num"].items() if x}
        classes[c] = v
    proibe = {f"bit {i}" for i in range(32) if (uso & ~DE_CLASSE) >> i & 1} | {f"kit {k}.{i}" for k in (0x29, 0x2B, 0x2D, 0x2F) for i in range(8) if d[k] >> i & 1}
    if n in sozinhos:
        proibe.add("nao soma com outra protecao magica")
    return {"arq": n, "nome": nome.replace("\n", " "), "lugar": lugar, "magico": bool(marcas & 0x40), "maldito": bool(marcas & 0x10), "duas_maos": bool(marcas & 2), "nivel": struct.unpack_from("<H", d, 0x24)[0], "encanto": encanto(nome, d), "preco": struct.unpack_from("<I", d, 0x34)[0],
            "peso": struct.unpack_from("<I", d, 0x4C)[0], "proibe": proibe, "botoes": botoes(d), "classes": classes}


def melhor(a, b, classe):
    """None se B nao domina A na classe; senao a lista do que B tem a mais ([] = iguais em tudo)"""
    x, y = a["classes"][classe], b["classes"].get(classe)
    if y is None or b["proibe"] - a["proibe"] or b["maldito"] and not a["maldito"] or x["duvida"] != y["duvida"] or y["ruim"] - x["ruim"] or x["tem"] - y["tem"]:
        return None
    if a["peso"] + LEVE <= b["peso"]:
        return None
    mais = []
    for k in {*x["num"], *y["num"]}:
        p, q = x["num"].get(k, 0), y["num"].get(k, 0)
        if isinstance(k, tuple) and len(k) == 2 and k[1] in (1, 2) and k[0] in MAIS and (k in x["num"]) != (k in y["num"]):
            return None  # fixa o valor num e no outro nao: depende da ficha
        if q < p:
            return None
        if q > p:
            mais.append(f"{dito(k)} {p:g} para {q:g}")
    for k, v in a["botoes"].items():
        if k not in b["botoes"] or b["botoes"][k][0] < v[0] or b["botoes"][k][1] != v[1]:
            return None
        if b["botoes"][k][0] > v[0]:
            mais.append("mais cargas")
    mais += [f"mais: {dito(k)}" for k in sorted(y["tem"] - x["tem"], key=str)] + [f"sem o prejuizo: {dito(k)}" for k in sorted(x["ruim"] - y["ruim"], key=str)] + ["um poder de usar a mais"] * len(b["botoes"].keys() - a["botoes"].keys())
    if solto := a["proibe"] - b["proibe"]:
        mais.append(f"{len(solto)} proibicao a menos")
    return sorted(mais)


NOMES = {1: "ataques", 6: "Carisma", 10: "Constituicao", 15: "Destreza", 18: "vida", 19: "Inteligencia", 21: "saber", 22: "sorte", 23: "moral", 27: "acido", 28: "frio", 29: "raio", 30: "fogo", 31: "dano magico", 33: "salva morte", 34: "salva varinha", 35: "salva polimorfia", 36: "salva sopro",
         37: "salva magia", 42: "magia de mago", 44: "Forca", 49: "Sabedoria", 54: "acerto", 59: "furtividade", 62: "magia de clerigo", 73: "dano", 84: "fogo magico", 85: "frio magico", 86: "corte", 87: "esmagamento", 88: "perfuracao", 89: "projetil", 90: "abrir fechadura", 91: "achar armadilha", 92: "punga",
         101: "imune ao efeito", 126: "velocidade", 166: "resistencia a magia", 176: "velocidade", 206: "barra a magia", 318: "barra a magia", 275: "esconder-se", 276: "achar ilusao", 277: "armar armadilha", 278: "acerto", 325: "salvaguardas", 144: "botao proibido", 145: "nao conjura"}


def dito(k):
    if not isinstance(k, tuple):
        return str(k)
    return " ".join([NOMES.get(k[0], f"efeito {k[0]}"), *(str(z) for z in k[1:] if z not in (0, ""))])


def sem_efeito(x):
    return not x["botoes"] and not any(v["num"] or v["tem"] - {"protege de golpe critico"} or v["ruim"] or v["duvida"] for v in x["classes"].values())


def cabe(a, b, preco):
    """B chega ao jogador a tempo, no mesmo encanto e por preco parecido"""
    return b["momento"] <= a["momento"] and (a["encanto"] is None or b["encanto"] is None or b["encanto"] <= a["encanto"]) and (not a["preco"] or b["preco"] <= preco * a["preco"])


LISTAS = ("defeito", "generico", "parcial", "versao", "sem_efeito")


def julgar(itens, preco=2):
    """{lista: [{a, copias, por: {classe: [(arq, nome, o que B tem a mais)]}}]}. itens com 'momento' (1, 10, 20, 30)"""
    grupos, out = defaultdict(list), {k: [] for k in LISTAS}
    for x in itens:
        grupos[x["lugar"]].append(x)
    for g in grupos.values():
        nomes = defaultdict(list)
        for a in g:
            if a["magico"] and not a["maldito"]:
                nomes[a["nome"]].append(a)
        for nome, copias in nomes.items():
            if all(map(sem_efeito, copias)):
                out["sem_efeito"].append({"a": copias[0], "copias": [x["arq"] for x in copias], "por": {}})
                continue
            res = []
            for a in copias:
                por, outra = {}, {}
                for c in a["classes"]:
                    for b in g:
                        if b is not a and cabe(a, b, preco) and (m := melhor(a, b, c)):
                            (outra if b["nome"] == nome else por).setdefault(c, []).append((b["arq"], b["nome"], m))
                res.append((a, por, outra))
                if outra and set(outra) == set(a["classes"]):
                    out["versao"].append({"a": a, "copias": [a["arq"]], "por": outra})
            presas = [z for z in res if set(z[1]) == set(z[0]["classes"])]
            z = {"a": res[0][0], "copias": [x["arq"] for x in copias], "por": res[0][1]}
            if len(presas) == len(res):
                out["generico" if GENERICO.search(nome) else "defeito"].append(z)
            elif algum := [y for y in res if y[1]]:
                out["parcial"].append({**z, "a": algum[0][0], "por": algum[0][1]})
    for v in out.values():
        v.sort(key=lambda z: (z["a"]["lugar"], z["a"]["momento"], z["a"]["nome"], z["a"]["arq"]))
    return out


def medir(jogo):
    l = Leitor(jogo)
    longe.sem_luth(set(l.nomes("cre")))
    alc = alcance(l)
    sozinhos = {z.split()[0].lower() for z in (l.ler("itemexcl", "2da") or b"").decode("latin-1").splitlines()[3:] if z.split()}
    magias, onde = set(l.nomes("spl")), {}
    for nivel, jogos in MOMENTOS.items():
        for n in set().union(*(alc[j]["itm"] for j in jogos)):
            onde.setdefault(n, nivel)
    itens = []
    for n in sorted(onde):
        if (d := l.ler(n, "itm")) and (x := ler_item(l, n, d, sozinhos, lambda z: z.lower() in magias)) and x["classes"]:
            itens.append({**x, "momento": max(onde[n], next((k for k in MOMENTOS if k >= x["nivel"]), 30))})
    if not itens:
        raise SystemExit("SEM PROVA: nenhum item lido")
    return itens


def resumo(z):
    """por quem: o B que serve a mais classes, e o que ele tem a mais"""
    a, conta = z["a"], defaultdict(list)
    frente = f"  {a['lugar']:14}{a['momento']:3} {a['arq']:9}{a['nome'][:38]:39}"
    for c, bs in z["por"].items():
        for arq, nome, mais in bs:
            conta[arq, nome].append((c, mais))
    if not conta:
        return frente.rstrip()
    (arq, nome), v = max(conta.items(), key=lambda t: (len(t[1]), -len(t[1][0][1]), t[0]))
    return f"{frente}< {arq:9}{nome[:38]:39}{'; '.join(v[0][1][:5])}{' ...' if len(v[0][1]) > 5 else ''} [{'todas' if len(v) == len(a['classes']) else '/'.join(c for c, _ in v)}; {len(conta)} no total]"


TITULOS = {"defeito": "DOMINADO em todas as classes que o usam", "generico": "GENERICO dominado (o +N dos livros)", "parcial": "PARCIAL (so em algumas classes, ou so numa das copias)", "versao": "VERSAO pior de um item de mesmo nome", "sem_efeito": "SEM EFEITO nenhum"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--lugar", choices=sorted(set(LUGARES.values())))
    ap.add_argument("--preco", type=float, default=2)
    ap.add_argument("--tudo", action="store_true", help="mostra tambem as listas que nao sao defeito")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    itens = [x for x in medir(a.jogo) if a.lugar in (None, x["lugar"])]
    tudo = julgar(itens, a.preco)
    for k, v in tudo.items():
        print(f"{TITULOS[k]}: {len(v)}", *(map(resumo, v) if a.tudo or k in ("defeito", "versao") else ()), sep="\n")
    por = defaultdict(int)
    for x in itens:
        por[x["lugar"]] += 1
    print("lidos:", ", ".join(f"{k} {v}" for k, v in sorted(por.items())))
    if a.json:
        a.json.write_text(json.dumps({k: [{"arq": z["a"]["arq"], "copias": z["copias"], "nome": z["a"]["nome"], "lugar": z["a"]["lugar"], "momento": z["a"]["momento"], "preco": z["a"]["preco"], "por": z["por"]} for z in v] for k, v in tudo.items()}, ensure_ascii=False, indent=1), encoding="utf-8")
    return 1 if tudo["defeito"] else 0


if __name__ == "__main__":
    sys.exit(main())
