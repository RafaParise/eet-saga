#!/usr/bin/env python3
"""universo.py - item comum de um jogo da saga existe nos outros? (so le o jogo; pedido P54 do Rafael, 23/12/2026)

Existe num jogo = loja que vende, chao ou bau de area, ou criatura que deixa cair, dentro do alcance das areas dele (matriz_mods.alcance),
mais a linha de sorteio que uma dessas fontes usa.
Comum = tem nome, tem preco, pode ser largado, NAO e unico (lojas_itens.unico) e tem o MINIMO de fontes na saga (abaixo disso e achado daquele lugar).
--gerar escreve mods/univo_eet/lib/universo.tpa (componente 790): em cada jogo, uma loja por tipo passa a vender o comum que falta. Ficam fora,
com o motivo impresso: item encantado acima do teto do jogo (TETO) e item ainda com nome em ingles (P19: nao espalhar o que falta traduzir).
Bolsa entra como copia propria (uvb...): duas bolsas do mesmo arquivo dividem o conteudo.
Uso: python3 ferramentas/universo.py JOGO [--json ARQ] [--lista] [--gerar ARQ.tpa] [--conferir]
  --conferir: saida 1 se um comum vendavel (fora das excecoes) ainda falta em algum jogo
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from itens_orfaos import SORTEIOS, espalhar, sorteios  # noqa: E402
from lojas_itens import EQUIPAMENTO, Leitor, ler_itm, ler_sto, res, unico  # noqa: E402
from matriz_mods import JOGOS, alcance, jogo_da_area  # noqa: E402
from unicos_repetidos import chave_nome, itens_cre  # noqa: E402

LOJAS = {"BP": {"": "bpding01"}, "BG1": {"": "highhedg", "municao": "taerum", "equipamento": "taerum"},
         "SoD": {"": "bdonoro", "municao": "bdwaizah", "equipamento": "bdwaizah"}, "BG2": {"": "ribald"},
         "ToB": {"": "25spell", "municao": "sarbar01", "equipamento": "sarbar01"},
         "IWD1": {"": "kuork1", "pocao": "kuoswald", "municao": "kusmith", "equipamento": "kusmith"},
         "IWD2": {"": "50nym2", "pergaminho": "50suoma"}}
TETO = {"BP": 2, "BG1": 2, "SoD": 2, "IWD1": 3}  # maior encantamento a venda; os outros, sem teto
VENDA = {"pergaminho": (1, 2), "pocao": (1, 5), "varinha": (10, 1), "municao": (20, 5), "equipamento": (1, 1), "bolsa": (1, 1)}  # lote (cargas), estoque
# fontes na saga inteira para ser mercadoria e nao achado (auditado pelos nomes em 24/12/2026); toda magia em pergaminho conta
MINIMO = {"pergaminho": 1, "pocao": 4, "varinha": 3, "municao": 5, "equipamento": 5, "bolsa": 5, "outro": 5}
COPIA = re.compile(r"uv[xyz]\d+$")  # ficha copiada pelos bandos, emboscadas e encontros do descanso (1660, 1720, 2570): nao e fonte nova; a flecha do rktskelr virou "comum" so pelas copias dele (26/12)
PRATELEIRA = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/vender_o_resto.tph"  # o que o 2430 pos numa loja nao vira "comum" por isso: a venda dele nao e fonte nova (leva 14, 30/12)
SEMPRE = {"rgwandc1"}  # estojo de varinhas: bolsa comum, de um mod que so a vende no BG2
NUNCA = {"colar", "anel", "botas velhas"}  # joia sem poder e sucata
RE_INGLES = re.compile(r"\b(of|the|potion|wand|arrows?|bolts?|bullets?|scroll|and|from|darts?|summon|cure|shield|sword|axe|bow|helm|helmet|armor|leather|"
                       r"masterwork|gloves|hat|spear|mace|hammer|flail|staff|dagger|robe|cloak|boots|belt|ring|amulet|mail|plate|club|sling|halberd|skin|oil|brew|sack|case|bag|wolf)\b", re.I)
TIPOS_NOME = {9: "pocao", 11: "pergaminho", 35: "varinha", 36: "bolsa", 14: "municao", 5: "municao", 31: "municao"}


def postos(texto):
    """{(loja, item)} que um .tph com COPY_EXISTING de loja e ADD_STORE_ITEM poe a venda"""
    r, s = set(), None
    for m in re.finditer(r"COPY_EXISTING ~([^~]+)\.sto~|ADD_STORE_ITEM ~([^~]+)~", texto):
        s = m[1] or s
        if m[2]:
            r.add((s.lower(), m[2].lower()))
    return r


def fontes(l, de):
    """{jogo: {item: {fontes}}} do que o jogador consegue em cada jogo."""
    linhas = collections.defaultdict(set)
    for t in SORTEIOS:
        for k, v in sorteios(l.ler(t, "2da").decode("latin-1")).items():
            linhas[k] |= v
    tem = {j: collections.defaultdict(set) for j in JOGOS}
    nossos = postos(PRATELEIRA.read_text(encoding="utf-8")) if PRATELEIRA.exists() else set()

    def dar(jogos, itens, quem):
        todos = espalhar(set(itens), linhas)
        for j in jogos:
            for i in todos:
                tem[j][i].add(quem)

    for n in l.nomes("are"):
        d, j = l.ler(n, "are"), jogo_da_area(n)
        if j and d[:8] == b"AREAV1.0":
            q, = struct.unpack_from("<H", d, 0x76)
            o, = struct.unpack_from("<I", d, 0x78)
            dar([j], {res(d[o + 20 * k:o + 20 * k + 8]) for k in range(q)}, "are:" + n)
    for (n, e), jogos in de.items():
        if e == "sto":
            d = l.ler(n, "sto")
            if d[:8] == b"STORV1.0":
                dar(jogos, {i for i, _q, _f in ler_sto(d)[2] if (n.lower(), i.lower()) not in nossos}, "sto:" + n)
        elif e == "cre" and not COPIA.match(n):
            d = l.ler(n, "cre")
            if d[:8] == b"CRE V1.0":
                dar(jogos, {i for i, cai in itens_cre(d)[0] if cai}, "cre:" + n)
    return tem


def ensina_ou_lanca(d):
    """Pergaminho de verdade: algum efeito aprende ou lanca magia (146, 147, 148). Carta de missao tambem e 'pergaminho'."""
    o, n, fx = struct.unpack_from("<IHI", d, 0x64)
    for k in range(n):
        q, i = struct.unpack_from("<HH", d, o + 56 * k + 0x1E)
        if any(struct.unpack_from("<H", d, fx + 48 * (i + z))[0] in (146, 147, 148) for z in range(q)):
            return True
    return False


def encantamento(d, nome):
    m = re.search(r"\+(\d)", nome)
    return max(int(m[1]) if m else 0, struct.unpack_from("<I", d, 0x60)[0])


def comuns(l, tem):
    """{nome: {'tipo', 'arquivos', 'jogos'}}: arquivos de mesmo nome contam como o mesmo item."""
    out = {}
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if d[:4] != b"ITM " or len(d) < 0x72:
            continue
        i = ler_itm(d)
        ident, geral = l.txt(i["ident"]), l.txt(i["geral"])
        nome = ident or geral
        marcas, = struct.unpack_from("<I", d, 0x18)
        preco, = struct.unpack_from("<I", d, 0x34)
        if not nome or not preco or not marcas & 4 or (i["cat"] in EQUIPAMENTO and unico(geral, ident)):
            continue
        jogos = {j for j in JOGOS if n in tem[j]}
        if jogos and not (i["cat"] == 11 and not ensina_ou_lanca(d)):
            x = out.setdefault(chave_nome(nome), {"nome": nome, "tipo": "", "arquivos": [], "jogos": set(), "fontes": set(), "enc": 0, "peso": {}})
            x["tipo"] = TIPOS_NOME.get(i["cat"], "equipamento" if i["cat"] in EQUIPAMENTO else "outro")
            x["arquivos"].append(n)
            x["jogos"] |= jogos
            f = {f for j in jogos for f in tem[j][n]}
            x["fontes"] |= f
            x["enc"], x["peso"][n] = max(x["enc"], encantamento(d, nome)), len(f)
    return {k: x for k, x in out.items() if k not in NUNCA and (len(x["fontes"]) >= MINIMO[x["tipo"]] or SEMPRE & set(x["arquivos"]))}


def planejar(l, c):
    """(vendas {loja: [(item, lote, estoque)]}, bolsas [(novo, origem, loja)], fora [(nome, jogo, motivo)])."""
    vendas, bolsas, fora = collections.defaultdict(list), [], []
    for _k, x in sorted(c.items()):
        if x["tipo"] not in VENDA:
            continue
        arq = max(sorted(x["peso"]), key=lambda a: x["peso"][a])
        for j in JOGOS:
            if j in x["jogos"]:
                continue
            if RE_INGLES.search(x["nome"]):
                fora.append((x["nome"], j, "falta traduzir"))
            elif x["enc"] > TETO.get(j, 99):
                fora.append((x["nome"], j, f"acima do teto +{TETO[j]}"))
            else:
                loja = LOJAS[j].get(x["tipo"], LOJAS[j][""])
                if x["tipo"] == "bolsa":
                    vazias = [a for a in sorted(x["arquivos"]) if (d := l.ler(a, "sto"))[:8] == b"STORV1.0" and not struct.unpack_from("<I", d, 0x38)[0]]
                    if not vazias:
                        fora.append((x["nome"], j, "sem bolsa vazia para copiar"))
                        continue
                    novo = f"uvb{JOGOS.index(j)}{sum(b[2] == loja for b in bolsas)}"
                    bolsas.append((novo, vazias[0], loja))
                    arq_j = novo
                else:
                    arq_j = arq
                vendas[loja].append((arq_j, *VENDA[x["tipo"]]))
    return vendas, bolsas, fora


def texto_tpa(vendas, bolsas):
    t = ["// Gerado por ferramentas/universo.py --gerar; nao editar a mao. O comum de um jogo da saga a venda nos outros (P54).",
         "INCLUDE ~univo_eet/lib/vender.tpa~", ""]
    for novo, origem, _loja in bolsas:
        t.append(f"ACTION_IF FILE_EXISTS_IN_GAME ~{origem}.sto~ BEGIN COPY_EXISTING ~{origem}.itm~ ~override/{novo}.itm~ ~{origem}.sto~ ~override/{novo}.sto~ END")
    for loja, itens in sorted(vendas.items()):
        t.append(f"\nACTION_IF FILE_EXISTS_IN_GAME ~{loja}.sto~ BEGIN\n  COPY_EXISTING ~{loja}.sto~ ~override~")
        grupos = collections.defaultdict(list)
        for i, lote, est in itens:
            grupos[lote, est].append(i)
        for (lote, est), nomes in sorted(grupos.items()):
            t.append("    PATCH_FOR_EACH item IN\n" + "\n".join("      " + " ".join(f"~{n}~" for n in nomes[k:k + 10]) for k in range(0, len(nomes), 10)))
            t.append(f"    BEGIN\n      PATCH_IF FILE_EXISTS_IN_GAME ~%item%.itm~ BEGIN LPF uv_vender INT_VAR lote = {lote} estoque = {est} STR_VAR item END END\n    END")
        t.append("  BUT_ONLY\nEND")
    return "\n".join(t) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--lista", action="store_true")
    ap.add_argument("--gerar", type=Path)
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    c = comuns(l, fontes(l, alcance(l)))
    por = collections.defaultdict(list)
    for x in c.values():
        por[x["tipo"]].append(x)
    print("tipo         total " + " ".join(f"{j:>5}" for j in JOGOS))
    for t, xs in sorted(por.items()):
        print(f"{t:<12} {len(xs):>5} " + " ".join(f"{sum(j in x['jogos'] for x in xs):>5}" for j in JOGOS))
    if a.json:
        a.json.write_text(json.dumps([{**x, "jogos": [j for j in JOGOS if j in x["jogos"]], "fontes": len(x["fontes"]), "peso": None}
                                      for x in c.values()], ensure_ascii=False, indent=1), encoding="utf-8")
    if a.lista:
        for x in sorted(c.values(), key=lambda x: (x["tipo"], x["nome"])):
            if f := [j for j in JOGOS if j not in x["jogos"]]:
                print(f"{x['tipo']:<11} {x['arquivos'][0]:<8} {x['nome'][:48]:<48} falta em {' '.join(f)}")
    vendas, bolsas, fora = planejar(l, c)
    falta = sum(map(len, vendas.values()))
    motivos = collections.Counter(re.sub(r" \+\d", "", m) for _n, _j, m in fora)
    print(f"faltam {falta} vendas em {len(vendas)} lojas ({len(bolsas)} bolsas); fora, com motivo: {dict(motivos)}")
    if a.gerar:
        a.gerar.write_text(texto_tpa(vendas, bolsas), encoding="utf-8")
    return 1 if a.conferir and falta else 0


if __name__ == "__main__":
    sys.exit(main())
