#!/usr/bin/env python3
"""propor_vendas.py - P339: da fila do itens_a_venda.py, a PROPOSTA de venda de cada nome: jogo da saga, loja, preco e classe, ja passada pelas reguas do P341 (so le; univo-core, 30/12/2026)

E proposta: nada e instalado, e quem decide e a EET. As versoes por nivel de um mesmo nome viram uma linha so, a mais cara.
  UNICO    um so, pela variavel por item do componente 1970: o que a equipe ja pegou nao volta
  COMUM    sem nome proprio, ou que se empilha e se gasta: estoque de cinco
  PESSOAL  peca rara que sai com um companheiro que entra na equipe: vender um segundo e decisao
  DECIDIR  passa da regua ate no Trono, de vestir sem nenhum efeito, ou ninguem sabe o preco ou a loja: nao entra sem decisao
O jogo: nunca antes do que da o item (Icewind Dale 1 volta ao BG1; Icewind Dale 2, ao BG2).
  Equipamento: o primeiro em que a forca cabe (a regua do P289). O que so a arena vende, ou ninguem da, compara com o que ha de OUTRO nome no jogo, e com o segundo maior: um item so, posto cedo demais, nao abre a porta.
  O resto (pocao, varinha, diverso...): o primeiro jogo que ja vende algo do mesmo tipo por preco igual ou maior.
As reguas, no momento da venda (reprovou = tenta o jogo seguinte):
  arma     ate 1,5 vez a regua do momento (armas_fora_da_curva.py da EET, com a regua calculada sem as candidatas)
  vestido  vence em tudo no maximo 33,4% dos rivais (itens_fora_da_curva.py da EET) e nao deixa DOMINADO em todas as classes nenhum que hoje nao e, nem ja nasce dominado (itens_dominados.py); cada aceita entra na bancada da seguinte
A loja: a do P289 para arma, armadura e joia; o resto prefere uma delas que ja venda do tipo, depois a que mais vende.
O preco: o do arquivo. Zero, ou item magico por menos de 100, sugere a mediana dos vendidos de mesmo tipo, encanto e magia (3 ao menos; senao, a mao). "Diverso" e saco de gatos: sem preco, a mao.
NAO entra: capitulo em que a loja abre ou fecha, texto e desenho, os CITADOS, os MALDITOS e as VERSOES. As reguas sao conta, nao partida; pocao, amuleto-diverso e pergaminho nao tem regua.
Uso: python3 propor_vendas.py JOGO [--md ARQ] [--json ARQ]   (~1 min)     EET_REGUA=pasta do armas_fora_da_curva.py     o JSON leva nome de item do jogo comprado: fora do git
Saida 0 = todo nome com lugar; 1 = ha DECIDIR; 2 = falta dado
"""
import argparse
import collections
import json
import multiprocessing
import os
import statistics
import struct
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import itens_a_venda as iv

COMECO = {"BG1": 0, "Icewind Dale 1": 0, "Dragonspear": 1, "BG2": 2, "Icewind Dale 2": 2, "Trono de Bhaal": 3}
ORDEM = ["BG1", "SoD", "BG2", "ToB"]
MOMENTO = dict(zip(ORDEM, (1, 10, 20, 30)))  # itens_dominados.py
CURVA = dict(zip(ORDEM, (("BG1", 7), ("Dragonspear", 10), ("BG2", 20), ("Trono de Bhaal", 30))))  # armas_de_longe.MOMENTOS
ARMA_MAX, VENCE_MAX = 1.5, 0.334
MUNICAO = {5, 14, 31}
ENFEITE = {"amuleto", "anel", "bota", "cinto", "luva", "manto"}
REGUA = Path(os.environ.get("EET_REGUA") or next((p for p in (iv.FERRAMENTAS, Path.home() / ".cache/eet-trab3/ferramentas") if (p / "armas_fora_da_curva.py").is_file()), iv.FERRAMENTAS))


def comeco(saga):
    """a primeira posicao da ORDEM em que o item pode aparecer; o que so a arena ou ninguem da pode desde o inicio"""
    return COMECO.get(saga.replace(" (so sorteio)", ""), 0)


def preco_sugerido(preco, magico, vendidos):
    """(preco, nota). vendidos = precos dos vendidos de mesmo tipo, encanto e magia"""
    if preco and not (magico and preco < 100):
        return preco, ""
    v = [p for p in vendidos if p > 0]
    if len(v) < 3:
        return (preco, "") if preco else (0, "A MAO")
    m = int(statistics.median(v))
    return (m, f"era {preco}") if m > preco else (preco, "")


def jogo_pelo_preco(preco, inicio, teto):
    """primeiro jogo, do inicio em diante, que ja vende algo do tipo por este preco ou mais. teto = {jogo: maior preco vendido ate ele}"""
    return next((j for j in ORDEM[inicio:] if teto.get(j, 0) >= preco), "ToB")


def jogo_pela_forca(forca, nome, inicio, tem):
    """(jogo, por que nao antes) do que ainda nao se alcanca: cada efeito cabe no segundo maior valor, entre itens de outro nome. tem = {jogo: {efeito: {nome: valor}}}, acumulado"""
    motivo = ""
    for j in ORDEM[inicio:]:
        demais = []
        for k, x in forca.items():
            v = sorted((q for n, q in tem[j].get(k, {}).items() if n != nome), reverse=True)
            if x > (v[1] if len(v) > 1 else 0):
                demais.append(f"{k if isinstance(k, str) else ' '.join(map(str, k))} {x:g} > {v[1] if len(v) > 1 else 0:g}")
        if not demais:
            return j, motivo
        motivo = f"{j}: " + ", ".join(demais[:3])
    return "ToB", motivo


def classe(unico, fontes, gasta):
    raro = unico or len(fontes) < 5
    return "PESSOAL" if raro and any(f.startswith("recruta:") for f in fontes) else "UNICO" if unico and not gasta else "COMUM"


def loja_do_tipo(vendas, preferidas=()):
    """a preferida que mais vende do tipo; sem nenhuma, a que mais vende; empate pelo nome. vendas = {loja: quantos}"""
    v = {s: n for s, n in vendas.items() if s in preferidas} or vendas
    return min(v, key=lambda s: (-v[s], s)) if v else ""


def primeiro_que_passa(j, reprova):
    """(jogo, [motivos dos que reprovaram]); jogo vazio se nem o Trono passa. reprova(jogo) = texto ou vazio"""
    porque = []
    for k in ORDEM[ORDEM.index(j):]:
        if not (q := reprova(k)):
            return k, porque
        porque.append(f"{k}: {q}")
    return "", porque


def parte_fila(jogo):
    itens, vende, fonte, historia, lojas, arena = iv.medir(jogo)
    dec = iv.julgar(itens, vende, fonte, historia, iv.motivos_escritos(iv.FERRAMENTAS.parent / "docs"), arena)
    return itens, vende, fonte, lojas, arena, iv.nomes_na_fila(dec, itens)


def parte_forca(jogo):
    """o que o P289 mede: {jogo: maior}, {jogo: {(grupo, efeito): {nome: valor}}}, {item: (cat, encanto, forca, unico, cargas, empilha, magico)} e {loja: jogo}"""
    import itens_do_norte as n
    from lojas_itens import EQUIPAMENTO, Leitor, ler_itm, unico
    from matriz_mods import alcance
    from universo import encantamento, fontes
    l = Leitor(jogo)
    nivel = n.nivel_da_magia(l)
    tem = fontes(l, n.perto(l))
    ficha = {}
    for i in l.nomes("itm"):
        d = l.ler(i, "itm")
        if d[:4] == b"ITM " and len(d) >= 0x72:
            x = ler_itm(d)
            ident, geral = l.txt(x["ident"]), l.txt(x["geral"])
            veste = x["cat"] in EQUIPAMENTO
            ficha[i] = {"cat": x["cat"], "veste": veste, "nome": (ident or geral).lower(), "enc": encantamento(d, ident or geral), "forca": n.efeitos(d, nivel) if veste else {}, "unico": unico(geral, ident), "cargas": n.cargas(d),
                        "empilha": struct.unpack_from("<H", d, 0x38)[0] > 1, "larga": bool(x["flags"] & 4)}
    nomes, soma = {}, collections.defaultdict(dict)
    for j in ORDEM:
        for i in tem[j]:
            if (f := ficha.get(i)) and f["veste"] and f["larga"]:
                g = n.grupo(f["cat"])
                for k, v in f["forca"].items():
                    soma[g, k][f["nome"]] = max(v, soma[g, k].get(f["nome"], 0))
        nomes[j] = {k: dict(v) for k, v in soma.items()}
    perto2 = alcance(l, 2)  # quatro passos poem a ferraria de Kuldahar no BG1
    return n.medir(l, tem, nivel), nomes, ficha, {s: next((j for j in ORDEM if j in perto2.get((s, "sto"), ())), "") for s in l.nomes("sto")}


def parte_curva(jogo, candidatas):
    """{jogo: (regua sem as candidatas, {arma: dano por rodada})}, com as candidatas postas em todos os momentos"""
    sys.path.insert(0, str(REGUA))
    import armas_fora_da_curva as af
    de, tinha = af.al.carregar, {}

    def com_elas(pasta, sorteio=False):
        r = de(pasta, sorteio)
        for j, x in r[1].items():
            tinha.setdefault(j, set(x["itm"]))
            x["itm"].update(candidatas)
        return r
    af.al.carregar = com_elas
    out = {}
    for m in af.medir(jogo):
        melhor = {}
        for z in m["armas"]:
            if z[3] in tinha[m["jogo"]]:
                melhor[z[4]] = max(melhor.get(z[4], 0), z[0])
        out[m["jogo"], m["nivel"]] = statistics.median(melhor.values()), {z[3]: z[0] for z in m["armas"]}
    return out


def dominados():
    """o nosso itens_dominados.py, com o armas_de_longe.py DAQUI: o da EET tem o mesmo nome e outra versao"""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import itens_dominados
    return itens_dominados


def parte_vestidos(jogo, candidatas):
    dm = dominados()
    itens = dm.medir(jogo)
    l = dm.Leitor(jogo)
    sozinhos = {z.split()[0].lower() for z in (l.ler("itemexcl", "2da") or b"").decode("latin-1").splitlines()[3:] if z.split()}
    magias = set(l.nomes("spl"))
    novos = {}
    for n in candidatas:
        x = dm.ler_item(l, n, l.ler(n, "itm"), sozinhos, lambda z: z.lower() in magias)
        if x and x["classes"]:
            novos[n] = x
    return itens, novos


class Vestidos:
    """as duas perguntas do vestido, da municao e da varinha: vence demais? deixa alguem dominado?"""
    def __init__(self, itens, novos):
        dm = dominados()
        self.dm, self.novos, self.lugar = dm, novos, collections.defaultdict(list)
        for x in itens:
            if x["magico"] and not x["maldito"] and not dm.sem_efeito(x):
                self.lugar[x["lugar"]].append(x)

    def posto(self, n, jogo, preco):
        """a candidata como ficaria a venda ali; None = nada a comparar"""
        x = self.novos.get(n)
        if not x or self.dm.sem_efeito(x):
            return None
        return {**x, "momento": max(MOMENTO[jogo], next((k for k in sorted(MOMENTO.values()) if k >= x["nivel"]), 30)), "preco": preco}

    def enfeite(self, n):
        """de vestir, e sem nenhum efeito: nao e mercadoria"""
        x = self.novos.get(n)
        return bool(x) and x["lugar"] in ENFEITE and self.dm.sem_efeito(x)

    def dominadores(self, a, mais=()):
        """{classe: nome de quem domina A}; mais = candidata que ainda nao esta na bancada"""
        dm = self.dm
        return {c: b["nome"] for c in a["classes"] for b in (*self.lugar[a["lugar"]], *mais) if b["arq"] != a["arq"] and b["nome"] != a["nome"] and dm.cabe(a, b, 2) and dm.melhor(a, b, c)}

    def reprova(self, n, jogo, preco, novo=True):
        """novo = hoje ninguem o alcanca: se ja nasce dominado, tambem nao serve"""
        dm, b = self.dm, self.posto(n, jogo, preco)
        if not b:
            return ""
        rivais, vence, presos = set(), set(), set()
        for a in self.lugar[b["lugar"]]:
            if a["nome"] == b["nome"]:
                continue
            ganha = [c for c in a["classes"] if c in b["classes"] and dm.melhor(a, b, c)]
            if a["momento"] <= b["momento"] and a["classes"].keys() & b["classes"].keys():
                rivais.add(a["nome"])
                if ganha:
                    vence.add(a["nome"])
            if ganha and dm.cabe(a, b, 2) and not dm.GENERICO.search(a["nome"]) and len(self.dominadores(a)) < len(a["classes"]) and len(self.dominadores(a, (b,))) == len(a["classes"]):
                presos.add(a["nome"])
        if len(vence) > VENCE_MAX * max(1, len(rivais)):
            return f"vence {len(vence)} de {len(rivais)}"
        if presos:
            return f"deixa dominado {', '.join(sorted(presos)[:2])}"
        if novo and not dm.GENERICO.search(b["nome"]) and len(d := self.dominadores(b)) == len(b["classes"]):
            return f"ja nasce dominado por {', '.join(sorted(set(d.values()))[:2])}"
        return ""

    def aceita(self, n, jogo, preco):
        """a proxima candidata se mede tambem contra esta"""
        b = self.posto(n, jogo, preco)
        if b and b["magico"] and not b["maldito"] and not any(a["arq"] == n and a["momento"] <= b["momento"] for a in self.lugar[b["lugar"]]):
            self.lugar[b["lugar"]] = [a for a in self.lugar[b["lugar"]] if a["arq"] != n] + [b]


def tabela(linhas, nomes):
    conta = collections.Counter(x["classe"] for x in linhas)
    m = ["# Proposta de venda dos itens sem loja (P339)", "", "Gerado por `propor_vendas.py JOGO --md`. Não editar à mão. É proposta: quem decide é a EET. Já passou pelas réguas do P341 (conta, não partida).", "",
         f"{len(linhas)} nomes: " + ", ".join(f"{c.lower()} {n}" for c, n in conta.most_common()) + ".", ""]
    por = collections.defaultdict(list)
    for x in linhas:
        por[(9, "", "") if x["classe"] == "DECIDIR" else (ORDEM.index(x["vende"]), x["vende"], x["loja"])].append(x)
    for k in sorted(por):
        m += [f"## {'A decidir' if k[0] == 9 else f'{k[1]}, {nomes.get(k[2], k[2])} ({k[2]})'}: {len(por[k])}", "", "| Tipo | Item | Arquivo | Preço | Classe | Por quê | De onde sai hoje |", "|---|---|---|---|---|---|---|"]
        m += [f"| {x['tipo']} | {x['nome'].replace('|', '/')} | {x['arquivo']} | {x['preco']}{' (' + x['nota'].replace('A MAO', 'à mão') + ')' if x['nota'] else ''} | {x['classe'].lower()} | {x['motivo'].replace('|', '/')} | {', '.join(x['sai'][:3]) or 'ninguém entrega'} |"
              for x in sorted(por[k], key=lambda x: (x["tipo"], x["nome"]))] + [""]
    return "\n".join(m)


def medir(jogo):
    """tudo o que se le do jogo; duas partes por vez, cada uma no seu processo"""
    t0 = time.time()
    passo = lambda q: print(f"{time.time() - t0:5.0f} s  {q}", file=sys.stderr)  # noqa: E731
    with ProcessPoolExecutor(2, mp_context=multiprocessing.get_context("spawn"), max_tasks_per_child=1) as ex:
        a, b = ex.submit(parte_fila, jogo), ex.submit(parte_forca, jogo)
        itens, vende, fonte, lojas, arena, fila = a.result()
        maior, tem, ficha, onde = b.result()
        passo("fila e forca")
        rep = {k: max(v, key=lambda i: (itens[i]["preco"], i)) for k, v in fila.items()}
        c = ex.submit(parte_curva, jogo, [n for n in rep.values() if ficha[n]["cat"] not in MUNICAO])
        d = ex.submit(parte_vestidos, jogo, list(rep.values()))
        curva, vestidos = c.result(), d.result()
        passo("reguas")
    return itens, vende, fonte, lojas, arena, fila, maior, tem, ficha, onde, rep, curva, vestidos


def montar(itens, vende, fonte, lojas, arena, fila, maior, tem, ficha, onde, rep, curva, vestidos):
    regua = Vestidos(*vestidos)
    import itens_do_norte as norte
    from universo import TETO
    novos = vestidos[1]
    if faltam := {s for g in norte.LOJAS.values() for v in g.values() for s in v} - lojas.keys():
        raise LookupError(f"loja do P289 que ninguem abre neste jogo: {sorted(faltam)}")
    precos, do_tipo, teto = collections.defaultdict(list), collections.defaultdict(collections.Counter), collections.defaultdict(dict)
    for i, ss in vende.items():
        x = itens.get(i)
        if not x or not ss - arena:
            continue
        precos[x["tipo"], x["enc"], x["magico"]].append(x["preco"])
        for s in ss - arena:
            if onde.get(s):
                do_tipo[onde[s], x["tipo"]][s] += 1
                teto[x["tipo"]][onde[s]] = max(teto[x["tipo"]].get(onde[s], 0), x["preco"])
    for t in teto.values():
        for p, q in zip(ORDEM, ORDEM[1:]):
            t[q] = max(t.get(p, 0), t.get(q, 0))
    linhas, vez = [], collections.Counter()
    for k in sorted(fila):
        v, n = fila[k], rep[k]
        x, f = itens[n], ficha[n]
        sagas = [itens[i]["saga"] for i in v if itens[i]["saga"] and not itens[i]["saga"].startswith("Black Pits")]
        inicio, alcanca = min(map(comeco, sagas), default=0), bool(sagas)
        preco, nota = preco_sugerido(x["preco"], x["magico"], precos[x["tipo"], x["enc"], x["magico"]] if x["tipo"] != "diverso" else ())
        g = norte.grupo(f["cat"]) if f["veste"] else ""
        if not f["veste"]:
            j, motivo = jogo_pelo_preco(preco, inicio, teto[x["tipo"]]), ""
        elif alcanca:
            forca = lambda j: [f"+{f['enc']}"] * (f["enc"] > TETO.get(j, 99)) + [str(q) for q, z in f["forca"].items() if z > maior[j].get((g, q), 0)]  # noqa: B023,E731
            j = next((j for j in ORDEM[inicio:] if not forca(j)), "ToB")
            motivo = f"{ORDEM[ORDEM.index(j) - 1]} nao comporta a forca" if ORDEM.index(j) > inicio else ""
        else:
            j, motivo = jogo_pela_forca({(g, q): z for q, z in f["forca"].items()}, k, next((i for i, j in enumerate(ORDEM) if f["enc"] <= TETO.get(j, 99)), 3), tem)

        def reprova(j):
            if regua.enfeite(n):  # noqa: B023
                return "nao tem efeito nenhum"
            r, danos = curva[CURVA[j]]
            if n in danos and danos[n] > ARMA_MAX * r:  # noqa: B023
                return f"{danos[n] / r:.2f}x a regua das armas"  # noqa: B023
            return regua.reprova(n, j, preco, not alcanca)  # noqa: B023
        certo, porque = primeiro_que_passa(j, reprova)
        motivo = "nao tem efeito nenhum" if regua.enfeite(n) else "; ".join([motivo] * bool(motivo) + porque)
        tipo = classe(f["unico"], set().union(*(fonte.get(i, set()) for i in v)), f["empilha"])
        j = certo or "ToB"
        if certo:
            regua.aceita(n, j, preco)
        if f["veste"]:
            ls = norte.LOJAS[j][g]
            loja = ls[vez[j, g] % len(ls)]
            vez[j, g] += bool(certo)
        else:
            loja = loja_do_tipo(do_tipo[j, x["tipo"]], {s for w in norte.LOJAS[j].values() for s in w})
        if not certo or not loja or nota == "A MAO":
            tipo, motivo = "DECIDIR", "; ".join([motivo] * bool(motivo) + ["nenhuma loja do tipo"] * (not loja) + ["sem preco"] * (nota == "A MAO"))
        linhas.append({"nome": x["nome"], "arquivo": n, "outros": [i for i in v if i != n], "tipo": x["tipo"], "vende": j, "loja": loja, "preco": preco, "nota": nota, "motivo": motivo, "classe": tipo, "cargas": f["cargas"],
                       "sai": sorted(set().union(*(fonte.get(i, set()) for i in v)))[:6], "medido": n in curva[CURVA[j]][1] or n in novos, "alcanca": alcanca})
    return linhas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--json", type=Path)
    o = ap.parse_args(argv)
    if not (o.jogo / "chitin.key").is_file():
        print("falta dado: a pasta nao e um jogo")
        return 2
    if not (REGUA / "armas_fora_da_curva.py").is_file():
        print("falta dado: armas_fora_da_curva.py (EET_REGUA)")
        return 2
    medida = medir(o.jogo)
    linhas, nomes = montar(*medida), medida[3]
    ruins = [x for x in linhas if x["classe"] == "DECIDIR"]
    print(f"{len(linhas)} nomes: {dict(collections.Counter(x['classe'] for x in linhas))}; por jogo {dict(collections.Counter(x['vende'] for x in linhas if x not in ruins))}")
    print(f"passaram por alguma regua: {sum(x['medido'] for x in linhas)}; preco pela mediana: {sum(x['nota'].startswith('era') for x in linhas)}; adiados pela regua: {sum(' regua' in x['motivo'] or 'vence ' in x['motivo'] or 'dominado' in x['motivo'] for x in linhas)}")
    for (j, s), n in sorted(collections.Counter((x["vende"], x["loja"]) for x in linhas if x not in ruins).items(), key=lambda k: (ORDEM.index(k[0][0]), -k[1])):
        print(f"  {j:4} {s:9} {n:4} {nomes.get(s, '')}")
    for x in ruins:
        print(f"DECIDIR {x['arquivo']:9} {x['tipo']:12} {x['nome'][:40]:40} {x['motivo'][:150]}")
    if o.md:
        o.md.write_text(tabela(linhas, nomes), encoding="utf-8")
    if o.json:
        o.json.write_text(json.dumps(linhas, ensure_ascii=False, indent=1), encoding="utf-8")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
