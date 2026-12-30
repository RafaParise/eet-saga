#!/usr/bin/env python3
"""armas_de_longe.py - P342: dano por rodada da melhor arma de longe de cada tipo, em cada jogo da saga, com 1, 2 e 5 pontos de pericia (so le).

A mesma ficha muda so a arma: guerreiro sem kit, Forca 18, Destreza 18. Atirador = arma + municao que serve nela; arremesso = a propria arma.
Quem so apanha de encanto maior (efeito 120 no que a criatura veste) conta como dano 0 para a arma fraca.
Municao: so a que o jogo vende sem fim ou em pilha de 20 ou mais (LOJA); --tudo aceita qualquer uma que se alcance. Nivel 1 = arma e municao sem magia.
Dano = dados + bonus dos dois + Forca (se a arma deixa) + pericia, com critico em dobro, mais o dano extra do golpe vezes a chance (metade se ha salvaguarda).
O dano fisico perde a resistencia media dos inimigos do jogo ao tipo dele; a armadura e a dos mais fortes (terco de cima em experiencia), ja com o que cada um veste e a Destreza dele.
A loja `test`, de depuracao, nao conta como loja: vende tudo sem fim e o jogador nunca a ve.
Escudo: quem usa uma mao so (funda e arremesso) leva menos pancada; a coluna "com escudo" soma metade disso, supondo que o atirador e atacado em metade das rodadas (suposicao nossa). Ela so socorre quem usa uma mao: o melhor do momento e medido sem escudo.
NAO conta: velocidade, efeito que nao e dano, bonus contra uma so raca. Conta, nao partida: quem confirma e o jogo.
Uso: python3 ferramentas/armas_de_longe.py JOGO [--forca 18|22] [--arqueiro] [--regra ...] [--tudo] [--limite 0.25] [--md ARQ] [--lista TIPO] [--resumo]
Saida 1 = algum tipo fica mais que o limite abaixo do melhor, com 5 pontos, em algum momento.
"""
import argparse
import struct
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from balanco_armas import LOJAS_DE_TESTE, RES, TIPO_DANO, alcance, resistencias  # noqa: E402
from estilos_conta import NIVEIS, chance, golpe  # noqa: E402
from lojas_itens import Leitor, ler_sto, res  # noqa: E402
from medir_classes import ATAQUES, ataques_por_estrela, ler_2da  # noqa: E402

# (jogo, nivel, so sem magia): os niveis do pedido sao 1, 10, 20 e 30; os Icewind Dale entram na altura em que a saga passa por eles
MOMENTOS = (("BG1", 1, True), ("BG1", 7, False), ("Dragonspear", 10, False), ("Icewind Dale 1", 12, False), ("Icewind Dale 2", 16, False), ("BG2", 20, False), ("Trono de Bhaal", 30, False))
PONTOS = (1, 2, 5)
ARCO, BESTA, FUNDA = 0x0F, 0x1B, 0x12  # categoria do item
FLECHA, SETA, BALA = 5, 0x1F, 14
MUNICAO = {ARCO: FLECHA, BESTA: SETA, FUNDA: BALA}
ARREMESSO = {106: "dardo", 92: "machado", 96: "faca", 97: "martelo", 98: "azagaia/lanca"}
FORCAS = {18: (1, 2), 22: (4, 10)}  # acerto e dano (strmod.2da)
DESTREZA = 2  # Destreza 18: +2 acerto de longe
COMPOSTO = 4  # o maximo que o arco feito para a Forca do dono deixa somar (numero nosso; o livro deixa cada arco ter o seu)
MIUDAS = {"dardo", "faca", "funda"}
UMA_MAO = {"funda", "dardo", "machado", "faca", "martelo", "azagaia/lanca"}
LOTE = 20
# PHB, tabela 35 (especialista, niveis 1-6, 7-12, 13+) menos a cadencia da tabela 45: o que o treino soma. Sem especializar, a cadencia nao muda com o nivel
LIVRO = {"arco longo": (0, 0, 0), "arco curto": (0, 0, 0), "besta leve": (0, .5, 1), "besta pesada": (-.5, 0, .5), "faca": (1, 2, 3), "dardo": (1, 2, 3), "outra": (.5, 1, 1.5)}
LIVRO1 = {"besta pesada": -.5}
# o arco tem duas tabelas oficiais: PHB 2, 2, 2 e Combat & Tactics (capitulo 4, que troca a do PHB) 2, 3, 4; o meio e 2, 2 1/2, 3
ARCO_MEIO = (0, .5, 1)
NORMAL = {"arco longo": 2, "arco curto": 2, "faca": 2, "dardo": 3}  # ataques da arma comum; o resto, 1
EXPLODE = {"arow06"}
VIGIA = {"UVFLVD": (3, 0), "UVFLVQ": (4, 0), "UVFLVF": (0, .5)}
SOMA = {"UVF3V": 2, "UVF3W": 4}  # componente 2600: a Forca mais uma vez no arremesso, ate tanto  # componente 2280: ate quanto a Forca soma ao dano, e o meio ataque da funda com 2 pontos
TREINO = {"UVARCP": 1.5, "UVARCT": 2.5}  # componente 2270: de quanto o arco parte para as classes guerreiras (a ficha daqui e guerreiro)


def efeitos_do_golpe(d, oe, k, n):
    """dano extra medio por acerto; metade se a vitima tem salvaguarda"""
    total = 0
    for i in range(k, k + n):
        p = oe + 0x30 * i
        if p + 0x30 > len(d) or struct.unpack_from("<H", d, p)[0] != 12 or d[p + 2] != 2:
            continue
        p1, p2 = struct.unpack_from("<iI", d, p + 4)
        if p2 & 0xFFFF:  # modo "fixa em" ou "por cento": nao e dano somado
            continue
        a, b, salva = struct.unpack_from("<III", d, p + 0x1C)
        total += (p1 + a * (b + 1) / 2) * min(100, max(0, d[p + 0x12] - d[p + 0x13] + 1)) / 100 * (0.5 if salva & 0x1F else 1)
    return total


def com_pressa(apr):
    """ataques por rodada com a pressa comum, medido em partida (nucleo, 29/12): metade de (ataques + 1), para baixo no meio ataque, em dobro: o meio ataque se perde"""
    return int(apr) + 1


def ler(d):
    """o que interessa de uma arma de longe ou municao; None se nao for"""
    if d[:4] != b"ITM " or len(d) < 0x72:
        return None
    flags, cat = struct.unpack_from("<IH", d, 0x18)
    enc, o, n, oe, ini, q = struct.unpack_from("<IIHIHH", d, 0x60)
    x = {"cat": cat, "pericia": d[0x31], "enc": enc, "larga": bool(flags & 4), "magica": bool(flags & 0x40) or enc > 0, "base": None, "mais": 0, "treinado": False, "limite": None, "soma": 0, "meio": 0, "hit": 0, "dano": 0, "tiros": []}
    for i in range(ini, ini + q):  # o que vale so de estar na mao
        p = oe + 0x30 * i
        op, = struct.unpack_from("<H", d, p)
        p1, p2 = struct.unpack_from("<iI", d, p + 4)
        if op == 1 and p2 == 1:
            x["base"] = ATAQUES.get(p1, p1)
        elif op == 177 and (v := TREINO.get(res(d[p + 0x14:p + 0x1C]).upper())):
            x["base"], x["treinado"] = v, True
        elif op == 272 and (v := VIGIA.get(res(d[p + 0x14:p + 0x1C]).upper())):
            x["limite"], x["meio"] = max(x["limite"] or 0, v[0]), x["meio"] or v[1]
        elif op == 272 and (v := SOMA.get(res(d[p + 0x14:p + 0x1C]).upper())):
            x["soma"] = v
        elif op == 1 and p2 == 0:
            x["mais"] += ATAQUES.get(p1, 0) if p1 >= 0 else -ATAQUES.get(-p1, 0)
        elif op in (54, 278, 284) and p2 == 0:
            x["hit"] += p1
        elif op in (73, 285) and p2 == 0:
            x["dano"] += p1
    for i in range(n):
        p = o + 0x38 * i
        if p + 0x38 > len(d) or d[p] not in (2, 4) or d[p + 2] not in (1, 0):  # 1 = casa de arma; magia do item (3) nao e golpe
            continue
        hit, = struct.unpack_from("<h", d, p + 0x14)
        bonus, tipo, nf, k = struct.unpack_from("<hHHH", d, p + 0x1A)
        if d[p] == 2 and not d[p + 0x18] and bonus <= 0:
            continue
        x["tiros"].append({"lancador": d[p] == 4, "hit": hit, "dado": d[p + 0x18] * (d[p + 0x16] + 1) / 2, "cheio": d[p + 0x18] * d[p + 0x16], "bonus": bonus, "tipo": TIPO_DANO.get(tipo, "-"),
                           "forca": struct.unpack_from("<I", d, p + 0x26)[0], "extra": efeitos_do_golpe(d, oe, k, nf), "alcance": struct.unpack_from("<H", d, p + 0x0E)[0]})
    return x if x["tiros"] else None


def tipo_da(x, nome):
    if x["cat"] == ARCO:
        return "arco longo" if x["pericia"] == 104 else "arco curto"
    if x["cat"] == BESTA:
        return "besta leve" if "leve" in nome.lower() or any(t["lancador"] and t["bonus"] < 2 + x["enc"] for t in x["tiros"]) else "besta pesada"
    if x["cat"] == FUNDA:
        return "funda"
    return ARREMESSO.get(x["pericia"])


def fisico(tipo, rs):
    """parte do dano que passa: arma de dois tipos usa o melhor"""
    v = [rs[t] for t in {"corte": ("corte",), "esm": ("esm",), "perf": ("perf",), "dist": ("dist",), "dist esm": ("esm",), "perf/esm": ("perf", "esm"), "perf/corte": ("perf", "corte"), "esm/corte": ("esm", "corte")}.get(tipo, ())]
    return 1 - min(v, default=0) / 100


def valor_do_escudo(nivel):
    """quantas vezes o escudo do momento alonga a vida do atirador atacado em metade das rodadas"""
    _, _, _, _, escudo, ca, (tac0, _, _, _, _) = NIVEIS[max(n for n in NIVEIS if n <= nivel)]
    return 1 + (chance(tac0, ca) / chance(tac0, ca - escudo) - 1) / 2


def por_rodada(arma, tiro, muni, nivel, pontos, tabs, ca, rs, regra=frozenset(), forca=(1, 2), mira=0):
    """dano medio por rodada; muni = (ficha, tiro) ou None; ca = numero, ou [(CA, quanto dela a besta ignora, parte dos inimigos)]; mira = o bonus do Arqueiro"""
    esp, atk = tabs["wspecial"][str(pontos)], tabs["wspatck"][str(pontos)]
    treino = ataques_por_estrela(int(atk["LEVEL1" if nivel == 1 else str(nivel)]))
    if "arco" in regra and arma["cat"] == ARCO:
        treino = 0
    if "meio" in regra and arma["cat"] == ARCO and not arma["treinado"]:
        treino = min(treino, ARCO_MEIO[(nivel > 6) + (nivel > 12)])
    if "livro" in regra:
        treino = LIVRO.get(arma["tipo"], LIVRO["outra"])[(nivel > 6) + (nivel > 12)] if pontos > 1 else LIVRO1.get(arma["tipo"], 0)
    cadencia = (arma["base"] or 1) + arma["mais"]
    if "teto" in regra:
        cadencia = min(cadencia, NORMAL.get(arma["tipo"], 1) + 1)
    if "funda" in regra and arma["tipo"] == "funda" and pontos > 1:
        treino += .5
    if arma["meio"] and pontos > 1 and "funda" not in regra:
        treino += arma["meio"]
    apr = min(5, cadencia + treino)
    if "pressa" in regra:
        apr = com_pressa(apr)
    fonte = muni[1] if muni else tiro
    hit = tiro["hit"] + (muni[1]["hit"] if muni else 0) + arma["hit"] + int(esp["HIT"]) + DESTREZA + mira
    dano = fonte["dado"] + tiro["bonus"] + (muni[1]["bonus"] if muni else 0) + arma["dano"] + int(esp["DAMAGE"]) + mira
    f = tiro["forca"]
    hit += forca[0] if f & 9 else 0
    forte = forca[1] if f & 5 else 0
    if forte and ("dado" in regra or "miudas" in regra and arma["tipo"] in MIUDAS):
        forte = min(forte, fonte["cheio"])
    if "composto" in regra and arma["cat"] == ARCO:
        forte = min(forca[1], COMPOSTO)
    if arma["limite"]:
        forte = min(forca[1], arma["limite"])
    if f & 5:
        forte += min(forca[1], arma["soma"])
    dano += forte
    extra = fonte["extra"] + (tiro["extra"] if muni else 0)
    tac0 = 21 - nivel - hit
    fura = "armadura" in regra and arma["cat"] == BESTA and (arma["base"] or 1) <= 1  # Combat & Tactics: a de repeticao nao tem
    dano *= fisico(fonte["tipo"], rs)
    return apr * sum(q * (golpe(tac0, c + (r if fura else 0), dano, 0) + chance(tac0, c + (r if fura else 0)) * extra) for c, r, q in (ca if isinstance(ca, list) else [(ca, 0, 1)]))


def imune_ate(l, d, cache):
    """o maior encanto que nao fere a criatura (efeito 120, modo 0, no que ela veste); -1 = apanha de tudo"""
    slots, itens = struct.unpack_from("<II", d, 0x2B8)
    pior = -1
    for s in range(21):
        if slots + 2 * s + 2 > len(d):
            break
        k, = struct.unpack_from("<h", d, slots + 2 * s)
        if k < 0 or itens + 20 * k + 8 > len(d):
            continue
        n = res(d[itens + 20 * k:itens + 20 * k + 8])
        if ("120", n) not in cache:
            b, v = l.ler(n, "itm"), -1
            if b[:4] == b"ITM " and len(b) >= 0x72:
                oe, ini, q = struct.unpack_from("<IHH", b, 0x6A)
                for i in range(ini, ini + q):
                    p = oe + 0x30 * i
                    if p + 0x30 <= len(b) and struct.unpack_from("<H", b, p)[0] == 120 and struct.unpack_from("<I", b, p + 8)[0] == 0:
                        v = max(v, struct.unpack_from("<i", b, p + 4)[0])
            cache["120", n] = v
        pior = max(pior, cache["120", n])
    return pior


def armadura(l, d, cache, dex):
    """(CA de verdade: a natural ou a da armadura, a melhor, mais o que veste e a Destreza; quanto dela o +5 da besta tira)"""
    slots, itens = struct.unpack_from("<II", d, 0x2B8)
    natural, = struct.unpack_from("<h", d, 0x46)
    base, mais, couro = natural, 0, 10
    for s in (*range(9), 17):
        if slots + 2 * s + 2 > len(d):
            break
        k, = struct.unpack_from("<h", d, slots + 2 * s)
        if k < 0 or itens + 20 * k + 8 > len(d):
            continue
        n = res(d[itens + 20 * k:itens + 20 * k + 8])
        if ("ca", n) not in cache:
            b, fixa, soma, cat = l.ler(n, "itm"), 10, 0, None
            if b[:4] == b"ITM " and len(b) >= 0x72:
                cat, = struct.unpack_from("<H", b, 0x1C)
                oe, ini, q = struct.unpack_from("<IHH", b, 0x6A)
                for i in range(ini, ini + q):
                    p = oe + 0x30 * i
                    if p + 0x30 <= len(b) and struct.unpack_from("<H", b, p)[0] == 0:
                        v, modo = struct.unpack_from("<iI", b, p + 4)
                        fixa, soma = (min(fixa, v), soma) if modo == 16 else (fixa, soma + (v if modo == 0 else 0))
            cache["ca", n] = fixa, soma, cat
        fixa, soma, cat = cache["ca", n]
        base, mais = min(base, fixa), mais + soma
        if cat == 2:
            couro = min(couro, fixa)
    return base - mais + dex.get(str(d[0x23C]), 0), min(5, max(0, 10 - couro)) if couro <= base else 0


def inimigos(l, criaturas, cache, dex):
    """([(CA, quanto dela a besta ignora, parte)], {tipo: resistencia media}, [encanto que nao fere cada um]) dos hostis do jogo"""
    v = []
    for n in sorted(criaturas):  # em ordem: no empate de experiencia, o corte do terco mudava a cada rodada
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0" and d[0x270] >= 200 and (xp := struct.unpack_from("<I", d, 0x14)[0]):
            v.append((xp, armadura(l, d, cache, dex), resistencias(l, d, cache), imune_ate(l, d, cache)))
    v.sort(key=lambda t: t[0])
    v = v[len(v) * 2 // 3:]
    return [(*ca, q / len(v)) for ca, q in Counter(x[1] for x in v).items()], {t: sum(x[2][t] for x in v) / len(v) for t in RES}, [x[3] for x in v]


@lru_cache(2)
def carregar(pasta, sorteio=False):
    """o que se le uma vez so: abrir o jogo leva segundos, a conta de um cenario nao"""
    l = Leitor(pasta)
    return l, alcance(l, sorteio), {}, {}, {}


def medir(pasta, tudo=False, regra=frozenset(), forca=18, arqueiro=False, lote=LOTE):
    l, alc, cache, fichas, vistos = carregar(pasta, "sorte" in regra)
    tabs = {t: ler_2da(l.ler(t, "2da").decode("latin-1"))[1] for t in ("wspecial", "wspatck")}
    dex = {k: int(v["AC"]) for k, v in ler_2da(l.ler("dexmod", "2da").decode("latin-1"))[1].items()}
    mira = [x for x in ler_2da(l.ler("clabrn02", "2da").decode("latin-1"))[1].values() if "AP_SPCL122" in x.values()]

    def ficha(n):
        if n not in fichas:
            d = l.ler(n, "itm")
            if x := ler(d):
                g, i = struct.unpack_from("<ii", d, 8)
                x["nome"] = l.txt(i) or l.txt(g) or n
                x["tipo"] = tipo_da(x, x["nome"])
            fichas[n] = x
        return fichas[n]

    out = []
    for jogo, nivel, simples in MOMENTOS:
        a = alc[jogo]
        if not a["cre"]:
            raise SystemExit(f"{jogo} nao esta nesta copia: a medida seria de meia saga")
        if jogo not in vistos:
            vistos[jogo] = inimigos(l, a["cre"], cache, dex)
        ca, rs, imunes = vistos[jogo]
        bonus = sum(x.get(str(n)) == "AP_SPCL122" for x in mira for n in range(1, nivel + 1)) if arqueiro else 0
        venda = {}
        for s in a["sto"] - LOJAS_DE_TESTE:
            d = l.ler(s, "sto")
            if d[:8] == b"STORV1.0":
                o, = struct.unpack_from("<I", d, 0x34)
                for k, (i, q, inf) in enumerate(ler_sto(d)[2]):
                    carga, = struct.unpack_from("<H", d, o + 28 * k + 10)  # quantas vem em cada pilha a venda
                    venda[i] = max(venda.get(i, 0), 9999 if inf else q * max(1, carga))
        serve = lambda n: tudo or venda.get(n, 0) >= lote  # noqa: E731
        munis = {n: x for n in a["itm"] if not ("detonacao" in regra and n in EXPLODE) and (x := ficha(n)) and x["cat"] in MUNICAO.values() and serve(n) and not (simples and (x["magica"] or any(z["extra"] for z in x["tiros"])))}
        melhores = {}
        for n in a["itm"]:
            x = ficha(n)
            if not x or not x["larga"] or x["cat"] in MUNICAO.values() or (simples and x["magica"]) or not (t := x["tipo"]):
                continue
            pilha = struct.unpack_from("<H", l.ler(n, "itm"), 0x38)[0] > 1
            if pilha and not serve(n):  # dardo e faca que se gastam sao a propria municao
                continue
            for tiro in x["tiros"]:
                pares = [(m, mx, mt) for m, mx in munis.items() if mx["cat"] == MUNICAO.get(x["cat"]) for mt in mx["tiros"]] if tiro["lancador"] else [(None, None, None)]
                for m, mx, mt in pares:
                    enc = mx["enc"] if m else x["enc"]
                    passa = sum(i < enc for i in imunes) / len(imunes)
                    v = tuple(passa * por_rodada(x, tiro, (mx, mt) if m else None, nivel, p, tabs, ca, rs, regra, FORCAS[forca], bonus) for p in PONTOS)
                    melhores.setdefault(t, []).append((v, n, m, enc))
        out.append({"jogo": jogo, "nivel": nivel, "ca": sum(c * q for c, _, q in ca), "cas": ca, "vestidos": sum(q for _, r, q in ca if r), "res": rs, "imunes": imunes, "tipos": {t: sorted(v, key=lambda z: -z[0][2]) for t, v in melhores.items()}, "nomes": lambda n: fichas[n]["nome"]})
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo")
    a.add_argument("--tudo", action="store_true", help="aceita municao que nao se compra em quantidade")
    a.add_argument("--forca", type=int, choices=FORCAS, default=18)
    a.add_argument("--arqueiro", action="store_true", help="soma a Mira do kit (vale para toda arma de longe)")
    a.add_argument("--resumo", action="store_true", help="uma linha por momento, so com 5 pontos: dano (parte do melhor; com escudo, para quem usa uma mao)")
    a.add_argument("--regra", default="", help="simula, separado por virgula: arco = o treino nao da ataque ao arco (PHB, tabela 35); meio = o arco no meio entre o PHB e o Combat & Tactics; detonacao = fora da conta a flecha que explode (so existe para arco); livro = a tabela 35 inteira do PHB; funda = meio ataque a mais com 2 pontos; armadura = +5 da besta comum contra quem veste armadura; dado = o dano da Forca nao passa do dado cheio da arma ou municao (Combat & Tactics, o caso do dardo); miudas = o mesmo so para dardo, faca e funda; composto = arco soma a Forca ate +4; teto = arma magica com no maximo 1 ataque acima do normal do tipo; pressa = todos com a pressa comum; sorte = conta tambem a arma que so sai do tesouro sorteado")
    a.add_argument("--mais", default="", help="simula arma posta a venda: 'Icewind Dale 1=ulxbw3b,uhxbw3b;BG2=xbow06'")
    a.add_argument("--limite", type=float, default=0.25)
    a.add_argument("--md")
    a.add_argument("--lista", help="as 8 melhores duplas de um tipo em cada momento")
    a.add_argument("--lote", type=int, default=LOTE, help="municao conta se as lojas do jogo vendem ao menos tantas (sem fim = 9999)")
    a.add_argument("--cenarios", nargs="+", metavar="FORCA:REGRAS", help="varios resumos numa carga so, ex.: 18: 22:meio,teto (junte +arqueiro a Forca: 18+arqueiro:meio)")
    a = a.parse_args(argv)
    for x in filter(None, a.mais.split(";")):
        j, itens = x.split("=")
        for so in {False, "sorte" in a.regra or "sorte" in "".join(a.cenarios or ())}:
            carregar(a.jogo, so)[1][j]["itm"].update(itens.split(","))
    if a.cenarios:
        ruins = 0
        for c in a.cenarios:
            quem, _, regra = c.partition(":")
            print(f"\n### Força {quem}, regra: {regra or 'hoje'}")
            ruins |= main([a.jogo, "--resumo", "--forca", quem.split("+")[0], "--regra", regra, "--limite", str(a.limite), "--lote", str(a.lote)] + ["--arqueiro"] * ("+" in quem) + ["--tudo"] * a.tudo)
        return ruins
    fora, md, ordem = 0, [], ["arco longo", "arco curto", "besta leve", "besta pesada", "funda", "dardo", "faca", "machado", "martelo", "azagaia/lanca"]
    if a.resumo:
        md = ["| Momento | " + " | ".join(ordem) + " |", "|---" * (len(ordem) + 1) + "|"]
    for m in medir(a.jogo, a.tudo, frozenset(a.regra.split(",")), a.forca, a.arqueiro, a.lote):
        n, esc = m["nomes"], valor_do_escudo(m["nivel"])
        topo = max(v[0][0][2] for v in m["tipos"].values())
        vale = {t: v[0][0][2] * (esc if t in UMA_MAO else 1) for t, v in m["tipos"].items()}
        fora += sum(x / topo < 1 - a.limite for x in vale.values())
        if a.resumo:
            md.append(f"| {m['jogo']}, nível {m['nivel']} | " + " | ".join(f"{m['tipos'][t][0][0][2]:.1f} ({100 * m['tipos'][t][0][0][2] / topo:.0f}%" + (f"; {100 * vale[t] / topo:.0f}%" if t in UMA_MAO else "") + ")" if t in vale else "-" for t in ordem) + " |")
            continue
        md += ["", f"## {m['jogo']}, nível {m['nivel']} (CA média {m['ca']:.1f}; de armadura: {100 * m['vestidos']:.0f}%; escudo vale {esc:.2f}; resistência média: " + ", ".join(f"{t} {r:.0f}%" for t, r in m["res"].items()) + "; imunes a +0, +1, +2, +3: " + ", ".join(f"{100 * sum(i >= e for i in m['imunes']) / len(m['imunes']):.0f}%" for e in range(4)) + ")", "",
               "| Tipo | 1 ponto | 2 pontos | 5 pontos | do melhor, com escudo | arma | munição | encanto |", "|---|---|---|---|---|---|---|---|"]
        for t, v in sorted(m["tipos"].items(), key=lambda z: -vale[z[0]]):
            for (d, i, mu, enc) in v[:8 if a.lista == t else 1]:
                md.append(f"| {t} | " + " | ".join(f"{x:.1f}" for x in d) + f" | {100 * d[2] * (esc if t in UMA_MAO else 1) / topo:.0f}% | {n(i)} ({i}) | {f'{n(mu)} ({mu})' if mu else 'a própria'} | +{enc} |")
    print("\n".join(md))
    if a.md:
        Path(a.md).write_text("\n".join(md) + "\n")
    return int(bool(fora))


if __name__ == "__main__":
    raise SystemExit(main())
