#!/usr/bin/env python3
"""vender_o_resto.py - P339, componente 2430: todo item bom da saga que nao tem loja passa a ter uma

De onde vem: a proposta do univo-core (docs/venda-proposta.json: item, primeiro jogo em que a forca cabe, preco, unico ou comum), ja medida nas reguas do P341. O que fica de fora, com o motivo, esta em
docs/venda-fora.json. Aqui se decide ONDE:
  comum  na loja do primeiro jogo em que a forca cabe, cinco de cada, sempre
  unico  so depois do ultimo jogo em que ainda se pode acha-lo (no chao, com alguem, numa conversa, num roteiro): vendido antes, a equipe compraria um e acharia o outro. No ultimo jogo, la mesmo.
         Quem ja o tem, ou o teve, nao o ve a venda: a trava e a dos outros unicos (uv_ja_*, gerar_unicos.py), a cada 20 s de jogo.
Uso: python3 ferramentas/vender_o_resto.py JOGO --gerar        grava lib/vender_o_resto.tph, lib/vender_o_resto.baf e docs/ITENS-A-VENDA.md (JOGO sem o 2430)
     python3 ferramentas/vender_o_resto.py JOGO                confere num jogo com o 2430: saida 0 = todo item da proposta esta na loja dele ou tem motivo, com preco, nome e descricao; todo unico tem trava
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gerar_unicos import baf, tratados  # noqa: E402
from itens_do_norte import LOJAS  # noqa: E402
from lojas_itens import Leitor, ler_sto, res  # noqa: E402
from unicos_repetidos import atores_are, entregas_bcs, entregas_dlg, itens_cre, textos_dlg  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
LIB, DOCS = RAIZ / "mods/univo_eet/lib", RAIZ / "docs"
# a ordem em que se joga; as viagens ao Norte saem do porto do BG1 e da Coroa de Cobre (BG2)
ORDEM = ["BG1", "IWD1", "SoD", "BG2", "IWD2", "ToB"]
AREAS = [(r"bg\d", "BG1"), (r"bd\d", "SoD"), (r"id\d", "IWD1"), (r"iw\d", "IWD2"), (r"ar(4|5|6)\d", "ToB"), (r"(ar|oh)\d", "BG2")]
CRIA = re.compile(rb'"([A-Za-z0-9_#\-!]{1,8})"')
TIPO = {**dict.fromkeys(("amuleto", "anel", "bota", "cinto", "bracal", "capa"), "joia"), **dict.fromkeys(("armadura", "escudo", "elmo"), "armadura")}
ESTOQUE = 5
# Trono de Bhaal, lido nas conversas (30/12): Karthis, na Floresta do Norte, reabre sempre (so foge de quem o ameaca); o Zefiro, taverna de Amkethran, abre sem condicao ate o fim; a Arvore das Canecas some com Saradush.
# Os contrabandistas de Amkethran ficam de fora: tem duas lojas conforme a trama e vao embora depois dela
SARADUSH, KARTHIS, ZEFIRO = TRONO = "sarbar01", "hgkar01", "ambar01"
DO_MAGO = ("amuleto", "anel", "bota", "cinto", "bracal", "capa", "bordao", "varinha", "pergaminho", "pocao", "diverso")
MUNICAO, TETO = ("flecha", "virote", "bala de funda", "dardo"), {"BG1": 1, "SoD": 2, "BG2": 3, "ToB": 4}  # P300: quem confere e o conferir_teto_arremesso.py (univo-core)
MESMO_NOME = {"scrlsd", "bdarow03"}  # tem o nome de outro item a venda e e outra coisa: Restauracao Maior, e nao Menor; bdarow03 e a flecha, e o outro o pergaminho
TEXTO = {"ohbptn11": 1634}  # item -> a descricao dele no setup.tra


def jogo_da_area(n):
    return next((j for r, j in AREAS if re.match(r, n)), None)


def grafo(l):
    """({no: itens que ele entrega}, {no: {jogo}}). Area -> quem esta nela -> o roteiro e a conversa dele -> quem eles criam; no = (extensao, nome)"""
    cres, dlgs, areas = set(l.nomes("cre")), set(l.nomes("dlg")), [n for n in l.nomes("are") if jogo_da_area(n)]
    scripts = set(l.nomes("bcs"))
    liga, da = collections.defaultdict(set), collections.defaultdict(set)
    for n in cres:
        d = l.ler(n, "cre")
        if d[:8] != b"CRE V1.0":
            continue
        no = "cre", n
        da[no] |= {i for i, cai in itens_cre(d)[0] if cai}
        liga[no] |= {("bcs", s) for k in range(5) if (s := res(d[0x248 + 8 * k:0x250 + 8 * k])) in scripts}
        if (c := res(d[0x2CC:0x2D4])) in dlgs:
            liga[no].add(("dlg", c))
    for ext, nomes, ler, texto in (("bcs", scripts, entregas_bcs, lambda d: d.decode("latin-1")), ("dlg", dlgs, entregas_dlg, textos_dlg)):
        for n in nomes:
            t = texto(l.ler(n, ext))
            da[ext, n] |= set(ler(t))
            liga[ext, n] |= {("cre", x) for x in {m.lower().decode() for m in CRIA.findall(t.encode("latin-1", "replace"))} & cres}
    jogos, fila = collections.defaultdict(set), []
    for n in areas:
        d, j = l.ler(n, "are"), jogo_da_area(n)
        if d[:8] != b"AREAV1.0":
            continue
        q, = struct.unpack_from("<H", d, 0x76)
        o, = struct.unpack_from("<I", d, 0x78)
        da["are", n] |= {res(d[o + 20 * k:o + 20 * k + 8]) for k in range(q)}
        liga["are", n] |= {("cre", x) for x in atores_are(d) & cres} | ({("bcs", s)} if (s := res(d[0x94:0x9C])) in scripts else set())
        fila.append((("are", n), j))
    while fila:
        no, j = fila.pop()
        if j not in jogos[no]:
            jogos[no].add(j)
            fila += [(x, j) for x in liga[no]]
    return da, jogos


def saidas(l, g=None):
    """{item: {jogo em que se acha}}; '?' = achado, sem se saber em que jogo. g = o grafo(l), se ja foi feito"""
    da, jogos = g or grafo(l)
    r = collections.defaultdict(set)
    for no, itens in da.items():
        for i in itens:
            r[i] |= jogos[no] or {"?"}
    # o grafo nao segue gatilho de area, magia, cena chamada por conversa, nem o roteiro global do Icewind Dale: estes foram achados um a um (telemetria, 30/12), com a corrente de cada um.
    # z0halb92, stout e bdsw1hx5 sao o mesmo objeto de outro arquivo que se acha; None = so nas arenas do Black Pits 2, fora da saga
    for i, j in json.loads((DOCS / "venda-origem.json").read_text(encoding="utf-8")).items():
        r[i] = (r[i] - {"?"}) | ({j} if j else set())
    return r


def lugar(x, onde, vez):
    """(jogo, loja) do item"""
    j = x["vende"]
    if x["classe"] != "COMUM":
        ultimo = max((ORDEM.index(k) for k in onde if k != "?"), default=-1)
        depois = [k for k in ("BG1", "SoD", "BG2", "ToB") if ORDEM.index(k) > ultimo]
        j = max(depois[0] if depois else "ToB", j, key=ORDEM.index)
    if j == "ToB":  # Saradush cai no meio da historia: la, so um em cinco do que ja nao se acha; o resto nas duas que ficam, armas e armaduras numa e o mais na outra
        vez[j] += "ToB" not in onde
        return j, SARADUSH if "ToB" not in onde and vez[j] % 5 == 0 else KARTHIS if x["tipo"] in DO_MAGO else ZEFIRO
    if j == x["vende"] and x["loja"]:
        return j, x["loja"]
    v = LOJAS[j][TIPO.get(x["tipo"], "arma" if x["medido"] else "joia")]
    vez[j, x["tipo"]] += 1
    return j, v[vez[j, x["tipo"]] % len(v)]


def cabe(x, encanto):
    """o primeiro jogo, do proposto em diante, cujo teto de municao (P300) aceita este encantamento"""
    if x["tipo"] not in MUNICAO:
        return x["vende"]
    j = next((k for k in list(TETO)[list(TETO).index(x["vende"]):] if encanto <= TETO[k]), None)
    if not j:
        raise SystemExit(f"{x['arquivo']}: municao +{encanto} nao cabe em jogo nenhum; por em docs/venda-fora.json")
    return j


def lista(l):
    fora = json.loads((DOCS / "venda-fora.json").read_text(encoding="utf-8"))
    tudo = json.loads((DOCS / "venda-proposta.json").read_text(encoding="utf-8"))
    onde, vez, r = saidas(l), collections.Counter(), []
    for x in sorted(tudo, key=lambda x: x["arquivo"]):
        if x["arquivo"] in fora:
            continue
        # as outras formas do mesmo objeto (campo outros) contam: a Vara do Poder Real vendia-se no BG1 e se achava no BG2 (30/12)
        x["onde"] = sorted(onde.get(x["arquivo"], set()).union(*(onde.get(o, set()) for o in x["outros"] or ())) if x["classe"] != "COMUM" else onde.get(x["arquivo"], ()), key=lambda k: ORDEM.index(k) if k in ORDEM else 9)
        if (j := cabe(x, struct.unpack_from("<I", l.ler(x["arquivo"], "itm"), 0x60)[0])) != x["vende"]:
            x["vende"], x["loja"] = j, None
        x["jogo"], x["sto"] = lugar(x, x["onde"], vez)
        r.append(x)
    return r, fora


def tph(venda):
    t = "// vender_o_resto.tph - P339 (Rafael, 29/12/2026): todo item bom que nao tinha loja passa a ter. GERADO por ferramentas/vender_o_resto.py; nao editar a mao. Lista: docs/ITENS-A-VENDA.md\n"
    sem_preco = [x for x in venda if x["nota"].startswith("era")]
    if sem_preco:
        t += "// preco 0 ou de enfeite: a mediana dos que se vendem e sao como ele\nACTION_FOR_EACH uv_l IN " + " ".join(f"~{x['arquivo']} {x['preco']}~" for x in sem_preco) + """ BEGIN
  OUTER_PATCH_SAVE uv_i ~%uv_l%~ BEGIN REPLACE_TEXTUALLY EVALUATE_REGEXP ~ .*~ ~~ END
  OUTER_PATCH_SAVE uv_p ~%uv_l%~ BEGIN REPLACE_TEXTUALLY EVALUATE_REGEXP ~.* ~ ~~ END
  COPY_EXISTING ~%uv_i%.itm~ ~override~ WRITE_LONG 0x34 uv_p BUT_ONLY
END
"""
    for i, n in sorted(TEXTO.items()):  # vinha so com o nome no lugar da descricao
        t += f"COPY_EXISTING ~{i}.itm~ ~override~ SAY 0x54 @{n} BUT_ONLY\n"
    por = collections.defaultdict(list)
    for x in venda:
        por[x["sto"]].append(x)
    for s, xs in sorted(por.items()):
        t += f"COPY_EXISTING ~{s}.sto~ ~override~\n"
        for x in xs:
            q = ESTOQUE if x["classe"] == "COMUM" else 1
            t += f"  PATCH_IF NOT FILE_EXISTS_IN_GAME ~{x['arquivo']}.itm~ BEGIN PATCH_FAIL ~falta {x['arquivo']}~ END\n  ADD_STORE_ITEM ~{x['arquivo']}~ LAST #{x['cargas'] if 0 < x['cargas'] < 1000 else 0} #0 #0 ~IDENTIFIED~ #{q}\n"
        t += "BUT_ONLY\n"
    for b in ("baldur", "baldur25", "bdbaldur"):  # antes do freio do 830, que tem de ser o ultimo
        t += f"ACTION_IF FILE_EXISTS_IN_GAME ~{b}.bcs~ BEGIN EXTEND_TOP ~{b}.bcs~ ~univo_eet/lib/vender_o_resto.baf~ END\n"
    return t


def travas(venda, ja):
    u = [x for x in venda if x["classe"] != "COMUM"]
    return baf([(x["nome"], sorted({x["arquivo"], *x["outros"]}), {x["sto"]: [x["arquivo"]]}) for x in u if x["arquivo"] not in ja], freio=False)


def documento(venda, fora):
    t = ["# Itens que não tinham loja e passam a ter (P339, componente 2430)", "", "Gerado por `ferramentas/vender_o_resto.py JOGO --gerar`. Não editar à mão.", "",
         "- **Comum:** na loja do primeiro jogo em que a força cabe, cinco de cada.",
         "- **Único:** só depois do último jogo em que ainda se pode achá-lo; quem já o teve não o vê à venda.",
         "- **Força e preço:** proposta do univo-core, medida nas réguas do P341 (conta, não partida).", ""]
    for j in ("BG1", "SoD", "BG2", "ToB"):
        xs = sorted((x for x in venda if x["jogo"] == j), key=lambda x: (x["sto"], x["tipo"], x["nome"]))
        t += [f"## {j}: {len(xs)}", "", "| Loja | Tipo | Item | Arquivo | Preço | Classe | Onde ainda se acha |", "|---|---|---|---|---|---|---|"]
        t += [f"| {x['sto']} | {x['tipo']} | {x['nome']} | {x['arquivo']} | {x['preco']} | {'comum' if x['classe'] == 'COMUM' else 'único'} | {', '.join(x['onde']) or 'em lugar nenhum'} |" for x in xs] + [""]
    t += [f"## Ficam de fora: {len(fora)}", "", "| Arquivo | Motivo |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(fora.items())]
    return "\n".join(t) + "\n"


def nome_de(l, i):
    d = l.ler(i, "itm") or b""
    return (l.txt(struct.unpack_from("<i", d, 0xC)[0]) or l.txt(struct.unpack_from("<i", d, 8)[0])).strip().lower() if d[:4] == b"ITM " else ""


def conferir_repetidos(l, venda, fora):
    """item da lista com o nome de outro que loja de verdade ja vende, e item que so se 'vende' dentro de bolsa (loja do tipo 5), sem estar na lista nem fora dela. Achado da telemetria, 30/12: dois iguais na mesma prateleira"""
    nosso, na_loja, na_bolsa = {x["arquivo"] for x in venda}, set(), set()
    for s in l.nomes("sto"):
        d = l.ler(s, "sto")
        if d[:8] == b"STORV1.0":
            (na_bolsa if struct.unpack_from("<I", d, 8)[0] == 5 else na_loja).update(a.lower() for a, *_ in ler_sto(d)[2])
    nomes = collections.defaultdict(set)
    for i in na_loja - nosso:
        nomes[nome_de(l, i)].add(i)
    nomes.pop("", None)
    ruim = [f"{i}: mesmo nome de {', '.join(sorted(nomes[nome_de(l, i)]))}, que ja se vende" for i in sorted(nosso - MESMO_NOME) if nome_de(l, i) in nomes]
    entre = collections.defaultdict(list)
    for i in sorted(nosso):
        entre[nome_de(l, i)].append(i)
    entre.pop("", None)
    ruim += [f"{', '.join(v)}: o mesmo nome duas vezes na nossa lista" for v in entre.values() if len(v) > 1]
    return ruim + [f"{i}: so esta a venda dentro de bolsa" for i in sorted(na_bolsa - na_loja - nosso - set(fora)) if nome_de(l, i)]


def conferir(l, venda, fora):
    ruim, lojas = [f"{x['arquivo']}: acha-se, e nao se sabe em que jogo; por em docs/venda-origem.json" for x in venda if x.get("onde") == ["?"]], {}
    trava = tratados((LIB / "vender_o_resto.baf").read_text(encoding="utf-8")) | tratados((LIB / "unicos.baf").read_text(encoding="utf-8")) | tratados((LIB / "unicos2.baf").read_text(encoding="utf-8"))
    doc = (DOCS / "ITENS-A-VENDA.md").read_text(encoding="utf-8")
    for x in venda:
        i = x["arquivo"]
        m = re.search(rf"(?m)^\| (\S+) \|[^|]*\|[^|]*\| {re.escape(i)} \| (\d+) ", doc)
        if not m:
            ruim.append(f"{i}: na proposta, e nem na lista nem fora dela")
            continue
        s = m[1]
        if s not in lojas:
            lojas[s] = {a.lower(): (q, inf) for a, q, inf in ler_sto(l.ler(s, "sto"))[2]}
        if i not in lojas[s]:
            ruim.append(f"{i}: nao esta em {s}")
        elif not lojas[s][i][0] and not lojas[s][i][1]:
            ruim.append(f"{i}: estoque 0 em {s}, e abrir a loja o tira")
        d = l.ler(i, "itm")
        if not struct.unpack_from("<I", d, 0x34)[0]:
            ruim.append(f"{i}: preco 0")
        nome, desc = (l.txt(struct.unpack_from("<i", d, o)[0]) or l.txt(struct.unpack_from("<i", d, o - 4)[0]) for o in (0xC, 0x54))
        if not nome or len(desc or "") < 20:
            ruim.append(f"{i}: sem nome ou sem descricao ({nome!r})")
        if x["classe"] != "COMUM" and i not in trava:
            ruim.append(f"{i}: unico sem trava")
    return ruim + conferir_repetidos(l, venda, fora)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--gerar", action="store_true")
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    if a.gerar:
        venda, fora = lista(l)
        ja = tratados((LIB / "unicos.baf").read_text(encoding="utf-8")) | tratados((LIB / "unicos2.baf").read_text(encoding="utf-8"))
        (LIB / "vender_o_resto.tph").write_text(tph(venda), encoding="utf-8")
        (LIB / "vender_o_resto.baf").write_text(travas(venda, ja), encoding="utf-8")
        (DOCS / "ITENS-A-VENDA.md").write_text(documento(venda, fora), encoding="utf-8")
        print(len(venda), "a venda,", len(fora), "fora;", dict(collections.Counter(x["jogo"] for x in venda)), "sem jogo sabido:", sum(x["onde"] == ["?"] for x in venda))
        return 0
    fora = json.loads((DOCS / "venda-fora.json").read_text(encoding="utf-8"))
    venda = [x for x in json.loads((DOCS / "venda-proposta.json").read_text(encoding="utf-8")) if x["arquivo"] not in fora]
    ruim = conferir(l, venda, fora)
    print("\n".join(ruim[:40]))
    print(f"{len(ruim)} falta(s) em {len(venda)} itens; {len(fora)} fora, com motivo")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
