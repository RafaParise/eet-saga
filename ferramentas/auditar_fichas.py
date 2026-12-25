#!/usr/bin/env python3
"""auditar_fichas.py - magias, equipamento e visual de TODAS as fichas do jogo (so le, nunca escreve no jogo).

Pedidos P58, P59 e P60 do Rafael (23/12/2026). So conta ficha USADA: citada por area, roteiro, dialogo ou tabela.
- P59: classe de magia sem magia nenhuma (nem conhecida nem memorizada). Bardo so do nivel 2; paladino e patrulheiro tem numero a parte.
- P60: item vestido que a classe, o kit, a raca, a tendencia ou o efeito 319 do item (so fulano usa, fulano nao usa) proibe a pessoa de usar; arco, besta ou funda sem municao; guerreiro de armadura ou hostil sem arma.
  Item sem icone e arma natural de criatura: fora. Do 319 nao se ve o que depende de lado (EA) e tipo (GENERAL).
- P58: quantas fichas usam cada capacete e cada escudo, por arquivo e pelo desenho no boneco (codigo de animacao do item).
Cada caso e hipotese: ler a ficha antes de mexer (ha quem esteja sem arma de proposito).
Uso: python3 ferramentas/auditar_fichas.py JOGO [--json ARQUIVO] [--maximo 25]
Saida 1 se houver ficha a corrigir ou se um capacete ou escudo passar de --maximo por cento.
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402
from molde_personagens import POSICOES  # noqa: E402
from unicos_repetidos import RE_ASPAS, atores_are, campanha  # noqa: E402

CLASSES = {1: "mago", 2: "guerreiro", 3: "clerigo", 4: "ladrao", 5: "bardo", 6: "paladino", 7: "guerreiro/mago", 8: "guerreiro/clerigo",
           9: "guerreiro/ladrao", 10: "guerreiro/mago/ladrao", 11: "druida", 12: "patrulheiro", 13: "mago/ladrao", 14: "clerigo/mago",
           15: "clerigo/ladrao", 16: "guerreiro/druida", 17: "guerreiro/mago/clerigo", 18: "clerigo/patrulheiro", 19: "feiticeiro",
           20: "monge", 21: "xama"}
# bit do campo "nao pode usar" (ITM 0x1E); feiticeiro segue o mago e xama segue o druida
BIT_CLASSE = {5: 6, 3: 7, 14: 8, 15: 9, 18: 10, 2: 11, 16: 12, 7: 13, 8: 14, 17: 15, 10: 16, 9: 17, 1: 18, 19: 18, 13: 19, 6: 20, 12: 21, 4: 22,
              20: 29, 11: 30, 21: 30}
BIT_RACA = {2: 23, 4: 24, 3: 25, 5: 26, 1: 27, 6: 28, 7: 31}
BIT_ORDEM, BIT_MORAL = {1: 4, 2: 5, 3: 0}, {1: 2, 2: 3, 3: 1}
MAGICAS = {1, 3, 7, 8, 10, 11, 13, 14, 15, 16, 17, 18, 19, 21}
GUERREIROS = {2, 6, 7, 8, 9, 10, 12, 16, 17, 18}
MUNICAO = {0x0F: 0x05, 0x1B: 0x1F, 0x12: 0x0E}  # arco/flecha, besta/virote, funda/bala
ESCUDOS = {0x0C, 0x29, 0x2F, 0x31, 0x35}
VESTIDO = POSICOES[:18]


# Excecoes ESCRITAS: (defeito, regex do arquivo da pessoa, regex do item ou "", motivo). O que nao esta aqui e defeito.
EXCECOES = [
    ("*", r"corpse\d|bddeadth|dkhalid|acoldead|talodead|62sarald|eldotd|tiaxd|yeslid|shaava01|alpheusd", "", "cadaver ou estatua"),
    ("sem magia", r"dream1|drim0\d|csimoen|ttimoen|dreampc|hgwra01|kiel2|drshsp01", "", "sonho, aparicao ou Imoen em cena da historia"),
    ("sem magia", r"bdccire|bdireni|garkid02|riftm01|41priso\d", "", "homem encapuzado (surpresa da historia), crianca, doente e prisioneiros sem magia"),
    ("nao pode usar", ".*", r"lich02", "toque de morto-vivo: e o corpo dele, nao arma"),
    ("nao pode usar", r"elearb\d+", "clck16", "Aparicao: o traje e so a aparencia do fantasma"),
    ("nao pode usar", ".*", r"z4ax1hai|z6daggxf|ax1h13|z0ax1h79", "arma do deus do clerigo (Auril e Xvim), regra do Icewind Dale 2"),
    ("nao pode usar", ".*", r"dwchan01", "mago drow de cota drow: desenho e forca do original"),
    ("nao pode usar", r"c6drizz\d|c6elhan|suelhan|arnwar07|60jerms.|emmerich|emmrchh|ohb2phar|sendai|c6regis2?|sarvie01|viekang|raelis|zeela|673skxvm|bdashati|67trmal|nimbul|53kadres|daitel",
     "", "personagem da historia com o objeto que e a marca dele"),
    # 23/12, com o kit e o efeito 319: conferido que ja era assim antes dos nossos mods
    ("nao pode usar", r"bdschae\w?|c#stcorw|bdcccae|hprelate|ohb1keld|ohb1rasd|rsgamaz|ohb1neer", r"bdchan05|bdbow06|bdhelmca|bdchanca|bdshldca|bdsw1hca|npplat|rsbrac|rsboot|stafn1",
     "o dono com a reliquia que e dele, em outra ficha da mesma pessoa (ou de gente ligada a ela: Gamaz, irmao do Rasaad, e Wessalen, chefe da Ordem do Keldorn)"),
    ("nao pode usar", r"chtaz02|fsspir1|gorwom02|gromnir|hlkoshi|nestor", r"tamchain|chan01|plat16|plat23|helm\d+|sper01", "inimigo do original com o objeto que o proprio original lhe deu apesar do kit"),
    ("guerreiro sem arma", r"perdue", "", "a missao dele e recuperar a espada perdida"),
    ("guerreiro sem arma", r"50ghohu|sarfak.*", "", "fantasma e gigante que so aparecem em cena"),
]


def excecao(nome, tipo, detalhe):
    """Motivo escrito para este caso, ou None."""
    m = re.match(r"\w+: (\S+)", detalhe)
    item = m.group(1) if m else detalhe
    for t, quem, qual, motivo in EXCECOES:
        if t in ("*", tipo) and re.fullmatch(quem, nome) and (not qual or re.fullmatch(qual, item)):
            return motivo
    return None


def ler_ficha(d):
    oslot, oitem, n = struct.unpack_from("<3I", d, 0x2B8)
    itens = [res(d[oitem + 20 * i:oitem + 20 * i + 8]) for i in range(n)]
    pos = {}
    for i, p in enumerate(POSICOES):
        k, = struct.unpack_from("<h", d, oslot + 2 * i)
        if 0 <= k < n and itens[k]:
            pos[p] = itens[k]
    return {"nome": struct.unpack_from("<i", d, 8)[0], "anim": struct.unpack_from("<I", d, 0x28)[0], "nivel": max(d[0x234:0x237]), "niveis": list(d[0x234:0x237]), "ea": d[0x270],
            "raca": d[0x272], "classe": d[0x273], "kit": struct.unpack_from("<I", d, 0x244)[0], "genero": d[0x275], "interno": d[0x280:0x2A0].split(b"\0")[0].decode("latin-1").lower(), "tend": d[0x27B], "magias": struct.unpack_from("<I", d, 0x2A4)[0] + struct.unpack_from("<I", d, 0x2B4)[0],
            "pos": pos, "itens": itens}


def ler_item(d):
    o, n = struct.unpack_from("<IH", d, 0x64)
    eo, primeiro, quantos = struct.unpack_from("<IHH", d, 0x6A)
    so = []
    for i in range(primeiro, primeiro + quantos):
        e = d[eo + 48 * i:eo + 48 * (i + 1)]
        if len(e) == 48 and struct.unpack_from("<H", e)[0] == 319:
            so.append((e[3], *struct.unpack_from("<iI", e, 4), res(e[0x14:0x1C])))  # potencia, valor, tabela, nome interno
    return {"cat": struct.unpack_from("<H", d, 0x1C)[0], "nao": struct.unpack_from("<I", d, 0x1E)[0], "nao_kit": d[0x29] << 24 | d[0x2B] << 16 | d[0x2D] << 8 | d[0x2F], "so": so, "desenho": d[0x22:0x24].decode("latin-1").strip("\0 "),
            "icone": res(d[0x3A:0x42]), "nome": struct.unpack_from("<ii", d, 8), "ataques": [d[o + 0x38 * i] for i in range(n) if o + 0x38 * i < len(d)]}


def gente(f):
    """Boneco de gente (o unico em que capacete e escudo aparecem) com classe de jogador."""
    return f["classe"] in CLASSES and 0x5000 <= f["anim"] < 0x7000


KITS = {}  # linha da kitlist.2da: bits do "nao pode usar" por kit (preenchido pelo levantar)


def kit_da(f):
    """(numero do kit como o jogo o le, bits dele no item). Na ficha as duas metades vem trocadas; 0x4000 + linha = kit da tabela; o resto ja e o bit."""
    k = (f.get("kit", 0) >> 16 | f.get("kit", 0) << 16) & 0xFFFFFFFF
    linha = k & 0xFFF
    return k, KITS.get(linha, 0) if k >> 12 == 4 and linha else 0 if k == 0x4000 else k


def casa_319(f, valor, tabela, nome):
    """A pessoa e quem o efeito 319 cita? None = nao da para saber pela ficha."""
    if tabela == 8:
        return all(not m or m == a for m, a in ((valor >> 4, f["tend"] >> 4), (valor & 15, f["tend"] & 15)))
    if tabela == 9:
        return valor & 0xFFFFFFFF in (f["kit"], kit_da(f)[0])
    if tabela == 5 and valor not in CLASSES:  # grupos de classes (MAGE_ALL etc.)
        return None
    return {4: f["raca"] == valor, 5: f["classe"] == valor, 7: f["genero"] == valor, 10: f["nome"] == valor, 11: f["interno"] == (nome or "none")}.get(tabela)


def proibido(f, item):
    """Por que esta pessoa nao pode usar o item: lista com classe, kit, raca, tendencia e efeito 319."""
    t = f["tend"]
    casos = (("classe", BIT_CLASSE.get(f["classe"])), ("raca", BIT_RACA.get(f["raca"])), ("tendencia", BIT_ORDEM.get(t >> 4)), ("tendencia", BIT_MORAL.get(t & 15)))
    out = {nome for nome, bit in casos if bit is not None and item["nao"] >> bit & 1}
    if item.get("nao_kit", 0) & kit_da(f)[1]:
        out.add("kit")
    for potencia, valor, tabela, nome in item.get("so", ()):
        casa = casa_319(f, valor, tabela, nome)
        if casa is not None and casa != (potencia == 1):
            out.add("so para outra pessoa" if potencia == 1 else "proibido a esta pessoa")
    return sorted(out)


def defeitos(f, itens):
    """[(tipo, detalhe)] de uma ficha de gente."""
    out = []
    if not f["magias"] and (f["classe"] in MAGICAS or f["classe"] == 5 and f["nivel"] > 1):
        out.append(("sem magia", CLASSES[f["classe"]]))
    for p in VESTIDO:
        i = f["pos"].get(p)
        if not i:
            continue
        if i not in itens:
            out.append(("item que nao existe", f"{p}: {i}"))
        elif itens[i]["icone"] and proibido(f, itens[i]):
            out.append(("nao pode usar", f"{p}: {i} ({', '.join(proibido(f, itens[i]))})"))
    armas = [f["pos"][p] for p in VESTIDO if p.startswith("arma") and p != "armadura" and p in f["pos"]]
    tem = {itens[i]["cat"] for i in f["itens"] if i in itens}
    for i in armas:
        x = itens.get(i)
        if x and x["cat"] in MUNICAO and 4 in x["ataques"] and 2 not in x["ataques"] and MUNICAO[x["cat"]] not in tem:
            out.append(("sem municao", i))
    if f["classe"] in GUERREIROS and not armas and ("armadura" in f["pos"] or f["ea"] >= 200):  # sem armadura e em paz = civil, preso, escravo ou monge
        out.append(("guerreiro sem arma", CLASSES[f["classe"]]))
    return out


def citados(l):
    c = set()
    for ext in ("bcs", "dlg"):
        for n in l.nomes(ext):
            c |= {x.lower() for x in RE_ASPAS.findall(l.ler(n, ext).decode("latin-1"))}
    for n in l.nomes("2da"):
        c |= set(l.ler(n, "2da").decode("latin-1").lower().split())
    for n in l.nomes("are"):
        d = l.ler(n, "are")
        if d[:8] == b"AREAV1.0":
            c |= atores_are(d)
    return c


def sorteios(texto):
    """linhas da rndtres.2da: o motor troca o nome da linha por um item dela quando a pessoa aparece; na ficha parece item que nao existe"""
    return {x.split()[0].lower() for x in texto.splitlines()[3:] if x.split()}


def levantar(l):
    itens = {}
    for x in map(str.split, l.ler("kitlist", "2da").decode("latin-1").splitlines()[3:]):
        if len(x) >= 10 and x[0].isdigit() and x[7].startswith("0x"):
            KITS[int(x[0])] = int(x[7], 16)
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if d[:4] == b"ITM " and len(d) >= 0x72:
            itens[n] = ler_item(d)
    usados, fichas = citados(l), {}
    for n in l.nomes("cre"):
        if n in usados:
            d = l.ler(n, "cre")
            if d[:8] == b"CRE V1.0" and len(d) >= 0x2D4:
                fichas[n] = ler_ficha(d)
    return itens, fichas


def visual(fichas, itens, posicao, categorias):
    """(fichas por arquivo, fichas por desenho) do que gente usa naquela posicao."""
    arq, des = collections.Counter(), collections.Counter()
    for f in fichas.values():
        i = f["pos"].get(posicao)
        if gente(f) and i in itens and itens[i]["cat"] in categorias and itens[i]["desenho"]:  # sem desenho = protecao invisivel do original
            arq[i] += 1
            des[itens[i]["desenho"].upper()] += 1
    return arq, des


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta")
    ap.add_argument("--json")
    ap.add_argument("--maximo", type=float, default=25)
    a = ap.parse_args(argv)
    l = Leitor(a.pasta)
    itens, fichas = levantar(l)
    pessoas = {n: f for n, f in fichas.items() if gente(f)}
    achados, exc = {}, collections.Counter()
    sorteio = sorteios(l.ler("rndtres", "2da").decode("latin-1"))
    for n, f in pessoas.items():
        for t, d in defeitos(f, itens):
            if t == "item que nao existe" and d.split(": ")[1] in sorteio:
                continue
            motivo = excecao(n, t, d)
            if motivo:
                exc[f"{t}: {motivo}"] += 1
            else:
                achados.setdefault(n, []).append((t, d))
    for m, q in exc.most_common():
        print(f"excecao escrita ({q}): {m}")
    magos = [f for f in pessoas.values() if f["classe"] in MAGICAS or f["classe"] == 5 and f["nivel"] > 1]
    print(f"fichas usadas: {len(fichas)}; gente com classe de jogador: {len(pessoas)}; classes de magia: {len(magos)}")
    print("paladino do 9 e patrulheiro do 8 em diante sem magia (a parte):",
          sum(not f["magias"] and (f["classe"], 1) in {(6, f["nivel"] >= 9), (12, f["nivel"] >= 8)} for f in pessoas.values()))
    print("monge, guerreiro e ladrao puros sem nenhum poder:", sum(not f["magias"] and f["classe"] in (2, 4, 9, 20) for f in pessoas.values()))
    por = collections.Counter(t for d in achados.values() for t in {x[0] for x in d})
    for t, q in por.most_common():
        nomes = [n for n, d in achados.items() if t in {x[0] for x in d}]
        print(f"{t}: {q} fichas ({sum(campanha(n) == 'blackpits' for n in nomes)} do Black Pits); ex.: {', '.join(nomes[:6])}")
    domina = False
    vis = {}
    for rotulo, p, cats in (("capacete", "elmo", {0x07}), ("escudo", "escudo", ESCUDOS)):
        arq, des = visual(fichas, itens, p, cats)
        total = sum(arq.values()) or 1
        vis[rotulo] = {"arquivo": dict(arq), "desenho": dict(des)}
        print(f"{rotulo}: {sum(arq.values())} em uso, {len(arq)} modelos, {len(des)} desenhos")
        for c in (arq, des):
            print("   " + ", ".join(f"{k} {v} ({100 * v / total:.0f}%)" for k, v in c.most_common(8)))
        domina |= any(c and 100 * max(c.values()) / total > a.maximo for c in (arq, des))
    if a.json:
        dados = {n: {"nome": l.txt(fichas[n]["nome"]), "classe": CLASSES[fichas[n]["classe"]], "nivel": fichas[n]["nivel"], "ea": fichas[n]["ea"], "defeitos": d}
                 for n, d in achados.items()}
        Path(a.json).write_text(json.dumps({"fichas": dados, "visual": vis}, ensure_ascii=False, indent=1), encoding="utf-8")
    return int(bool(achados) or domina)


if __name__ == "__main__":
    sys.exit(main())
