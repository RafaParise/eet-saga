#!/usr/bin/env python3
"""provar_univo_eet.py - instala o nosso mod (mods/univo_eet) numa COPIA do jogo, confere e desinstala. Nunca toca no original.

A copia e por reflink (btrfs: quase zero de espaco) e some no fim (--manter deixa). Confere, lendo os arquivos do jogo:
  1. toda loja (tipo 0, que vende, com itens) tem adaga, machado, martelo e lanca de arremesso SEM FIM, sem linha repetida;
  2. o que cada loja ja tinha continua la, na mesma ordem, e as outras tabelas dela (compra, bebidas, curas) nao mudaram;
  3. itens +1 e +2 so onde a loja ja vendia arma com esse encantamento; machado de duas maos so em loja de arma;
  4. os itens novos: encantamento, ataque, dano, duas maos, nome e descricao;
  5. os 3 scripts globais ganham no topo um bloco por unico repetido (todos com Continue) e o resto deles nao muda; cada
     loja da tabela vende mesmo o item, 1 exemplar;
  6. em baldur.gam mudam SO a area e a posicao dos recrutaveis da nossa tabela, e cada um cai em chao livre da estalagem;
  7. os .cre da tabela de equipamento (e so eles) mudam: cada posicao com o item certo e usavel pela classe, proficiencias exatas, nenhum
     item magico ou proprio perdido, e nada mais (XP, atributos, magias, outros efeitos) diferente;
  8. sub-racas (600): cada .cre da tabela ganha SO o icone, os bonus e a variavel SUBRACE; os drow ganham os poderes e as magias;
     toda ficha com o nome interno de um recrutavel esta na tabela; a tela (rodada no luajit) e os 3 scripts conhecem as 11 novas;
     (610) as tres magias drow saem das escondidas, e so elas;
     (620) as falas da tabela de gerar_espera.py levam a estalagem, e so os dialogos dela mudam, sem texto novo;
  9. desinstalar devolve o override identico ao de antes.
Uso: python3 ferramentas/provar_univo_eet.py [PASTA_DO_JOGO] [--so 500 ...] [--manter]
  padrao: a foto mais nova de ~/Jogos/EET-ptBR/_fotos, com os componentes em GRUPOS, cada grupo numa copia, ao mesmo tempo.
  O 620 usa a foto eet-PRONTA mais nova: as falas da tabela so tem esses numeros depois do EET_end.
  --quem: prova so alguns personagens do 500 (o arquivo .cre de cada um), para achar um defeito depressa.
  --so: prova so esses componentes, juntos numa copia.
Saida 0 = tudo certo; 1 = algo reprovado; 2 = nao deu para provar.
"""
import argparse
import hashlib
import os
import re
import shutil
import struct
import subprocess
import tempfile
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_espera
import posicoes_livres as pl  # noqa: E402
from gerar_equipamento import WEIDU  # noqa: E402
from lojas_itens import Leitor, ler_itm, res  # noqa: E402
from molde_personagens import POSICOES, ler_cre  # noqa: E402

MOD = Path(__file__).resolve().parent.parent / "mods" / "univo_eet"
GRUPOS = (("100", "200"), ("300", "400"), ("500",), ("600", "610"), ("620",))  # um grupo nao depende do outro
PARTES = 4  # o 500 (106 fichas) e provado em 4 copias, cada uma com um quarto dos personagens
COMUM = ("dagg05", "ax1h04", "bdhamm03", "sper04")
MAIS = {1: ("bddagg04", "bdax1h04", "bdhamm04", "uvsper1"), 2: ("uvdagg2", "uvaxe2", "uvhamm2", "uvsper2")}
ARMAS = (set(range(0x0F, 0x1F)) - {0x1C}) | {0x45, 0x39}
# item: (encantamento, duas maos, [(tipo do ataque, bonus de ataque, dados, faces, bonus de dano)])
NOVOS = {"uvdagg2": (2, False, [(2, 2, 1, 4, 2), (1, 2, 1, 3, 2)]), "uvaxe2": (2, False, [(2, 2, 1, 6, 3), (1, 2, 1, 6, 2)]),
         "uvhamm2": (2, False, [(2, 2, 1, 4, 3), (1, 2, 1, 3, 3)]),
         "uvsper1": (1, True, [(2, 1, 1, 6, 1), (1, 1, 1, 6, 1)]), "uvsper2": (2, True, [(2, 2, 1, 6, 2), (1, 2, 1, 6, 2)]),
         **{f"uvaxd{n}": (n, True, [(1, n, 1, 12, n)]) for n in range(4)}}


def loja(d):
    """Partes de um .sto que o mod nao pode estragar, e os itens a venda."""
    v = lambda o: struct.unpack_from("<II", d, o)  # noqa: E731
    (co, cq), (io, iq), (bo, bq), (uo, uq) = v(0x2C), v(0x34), v(0x4C), v(0x70)
    itens = [(res(d[io + 28 * i:io + 28 * i + 8]), d[io + 28 * i + 8:io + 28 * i + 28]) for i in range(iq)]
    return {"compra": d[co:co + 4 * cq], "bebidas": d[bo:bo + 20 * bq], "curas": d[uo:uo + 12 * uq],
            "cabecalho": d[:0x2C] + d[0x30:0x34] + d[0x3C:0x4C] + d[0x50:0x70] + d[0x74:0x9C], "itens": itens}


def lojas(l):
    out = {}
    for n in l.nomes("sto"):
        d = l.ler(n, "sto")
        if d[:8] == b"STORV1.0" and len(d) >= 0x9C:
            out[n] = (struct.unpack_from("<I", d, 8)[0] == 0 and bool(d[0x10] & 1), loja(d))
    return out


def comparar(antes, depois, item):
    """Erros entre as lojas de antes e as de depois. item(nome) = ler_itm ou None, dos itens do jogo original."""
    erros = []
    for n, (vende, a) in antes.items():
        d = depois[n][1]
        nomes, velhos = [x for x, _ in d["itens"]], [x for x, _ in a["itens"]]
        for parte in ("compra", "bebidas", "curas", "cabecalho"):
            if a[parte] != d[parte]:
                erros.append(f"{n}: {parte} mudou")
        if nomes[:len(velhos)] != velhos:
            erros.append(f"{n}: os itens de antes mudaram de lugar ou sumiram")
        for (x, dados), (_y, novos) in zip(a["itens"], d["itens"]):
            if dados != novos and not (x in COMUM and dados[:16] == novos[:16]):
                erros.append(f"{n}: a linha de {x} mudou")
        postos = nomes[len(velhos):]
        if len(set(postos)) != len(postos) or set(postos) & set(velhos):
            erros.append(f"{n}: item repetido")
        if not (vende and velhos):
            if postos:
                erros.append(f"{n}: nao e loja e recebeu {postos}")
            continue
        for c in COMUM:
            if not any(x == c and struct.unpack_from("<I", y, 16)[0] == 1 for x, y in d["itens"]):
                erros.append(f"{n}: falta {c} sem fim")
        armas = [i for i in map(item, velhos) if i and i["cat"] in ARMAS]
        melhor = max((i["enc"] for i in armas), default=0)
        for k, lista in MAIS.items():
            for x in lista:
                if (x in nomes) != (melhor >= k or x in velhos):
                    erros.append(f"{n}: {x} com melhor arma +{melhor}")
        de_arma = any(i for v, i in zip(velhos, map(item, velhos)) if i and i["cat"] in ARMAS and v not in COMUM)
        for k in range(4):
            if (f"uvaxd{k}" in nomes) != (de_arma and melhor >= k):
                erros.append(f"{n}: uvaxd{k} (vende arma: {de_arma}, melhor +{melhor})")
    return erros


def conferir_novos(l):
    erros = []
    for n, (enc, duas, ataques) in NOVOS.items():
        d = l.ler(n, "itm")
        if d[:4] != b"ITM ":
            erros.append(f"{n}: nao existe")
            continue
        i = ler_itm(d)
        o, q = struct.unpack_from("<IH", d, 0x64)
        lidos = [(d[p], struct.unpack_from("<h", d, p + 0x14)[0], d[p + 0x18], d[p + 0x16], struct.unpack_from("<h", d, p + 0x1A)[0])
                 for p in (o + 56 * k for k in range(q))]
        if (i["enc"], i["duas_maos"], lidos) != (enc, duas, ataques):
            erros.append(f"{n}: {(i['enc'], i['duas_maos'], lidos)} != {(enc, duas, ataques)}")
        nome, desc = l.txt(i["ident"]), l.txt(struct.unpack_from("<i", d, 0x54 if enc else 0x50)[0])
        if (f"+{enc}" in nome) != bool(enc) or not nome or "ESTAT\u00cdSTICAS" not in desc or "\u00c3" in desc:
            erros.append(f"{n}: nome {nome!r} ou descricao errada")
    return erros


def tabela_unicos(baf):
    """[(variavel, itens que a equipe pode ter, [(loja, item)])] lida do nosso .baf."""
    out = []
    for b in re.split(r"^IF\b", baf, flags=re.M)[1:]:
        out.append((re.search(r'Global\("([^"]+)"', b)[1], re.findall(r'PartyHasItem\("([^"]+)"', b),
                    re.findall(r'RemoveStoreItem\("([^"]+)","([^"]+)",1\)', b)))
    return out


def conferir_scripts(antes, depois, tabela):
    """antes e depois = {script: texto compilado}. O nosso vai no topo; o do jogo fica igual, logo abaixo."""
    erros = []
    for n, a in antes.items():
        d, corpo = depois[n], a[a.index("CR\n"):]
        if not d.endswith(corpo):
            erros.append(f"{n}: o script do jogo mudou")
            continue
        novos = [b for b in d[:len(d) - len(corpo)].split("CR\nCO\n") if b.strip() not in ("", "SC")]
        if len(novos) != len(tabela):
            erros.append(f"{n}: {len(novos)} blocos novos, esperados {len(tabela)}")
        for b, (var, tem, tira) in zip(novos, tabela):
            # 362 = RemoveStoreItem; 36 = Continue, sem o qual o bloco seguraria o script do jogo
            lidos = re.findall(r'AC\n362OB\n.*?"([^"]*)" ?"([^"]*)" ?AC\n', b, re.S)
            if lidos != tira or not tira or "AC\n36OB" not in b or any(f'"{x}"' not in b for x in tem) or var not in b:
                erros.append(f"{n}: bloco de {var} errado: {lidos}")
    return erros


def conferir_vendas(lojas_antes, tabela):
    erros = []
    for var, _tem, tira in tabela:
        for s, it in tira:
            v = [struct.unpack_from("<II", y, 12) for x, y in (lojas_antes[s][1]["itens"] if s in lojas_antes else []) if x == it]
            if v != [(1, 0)]:
                erros.append(f"{var}: {s} deveria vender 1 {it}, tem {v}")
    return erros


def tabela_estalagem(tpa):
    """{nome em baldur.gam: (area, x, y)} lida do nosso .tpa"""
    return {n: (a, int(x), int(y)) for n, a, x, y in re.findall(r'^\s*(\w+) , (\w+) => "(\d+)\.(\d+)"', tpa, re.M)}


def conferir_gam(antes, depois, tabela):
    """refaz a mudanca aqui e exige o arquivo identico byte a byte"""
    d, vistos = bytearray(antes), []
    o, n = struct.unpack_from("<II", antes, 0x30)
    for i in range(n):
        b = o + 0x160 * i
        nome = res(antes[b + 12:b + 20])
        if nome in tabela:
            area, x, y = tabela[nome]
            d[b + 0x18:b + 0x20] = area.upper().encode().ljust(8, b"\0") if depois[b + 0x18:b + 0x1A] == b"BG" else area.encode().ljust(8, b"\0")
            struct.pack_into("<HH", d, b + 0x20, x, y)
            vistos.append(nome)
    erros = [] if tabela and sorted(vistos) == sorted(tabela) else [f"baldur.gam: esperados {sorted(tabela)}, achados {sorted(vistos)}"]
    return erros + ([] if bytes(d) == depois else ["baldur.gam: mudou algo alem da area e da posicao da tabela"])


def conferir_salas(salas, tabela):
    """salas = {area: (mapa de busca, area lida SEM os nossos)}: chao livre, longe um do outro e sem trancar ninguem"""
    erros = []
    for sala, (busca, area) in salas.items():
        postos = {n: (x, y) for n, (a, x, y) in tabela.items() if a == sala}
        cand, base, entradas = pl.candidatas(busca, area)
        casas = {n: (x // pl.LX, y // pl.LY) for n, (x, y) in postos.items()}
        erros += [f"{sala}: {n} em lugar ruim {postos[n]}" for n, c in casas.items() if c not in cand]
        nomes = sorted(postos)
        erros += [f"{sala}: {a} em cima de {b}" for i, a in enumerate(nomes) for b in nomes[i + 1:] if pl.dist(postos[a], postos[b]) < pl.ENTRE]
        resto = base - set().union(*(pl.corpo(c) for c in casas.values()))
        if pl.alcance(resto, entradas[:1]) != resto:
            erros.append(f"{sala}: alguem tranca a passagem")
    return erros


def ler_salas(l, tabela):
    gam, salas = l.ler("baldur", "gam"), {}
    for a in sorted({v[0] for v in tabela.values()}):
        area = pl.ler_area(l.ler(a, "are"))
        area["gente"] += pl.gente_do_gam(gam, a)
        salas[a] = pl.ler_busca(l.ler(a + "sr", "bmp")), area
    return salas


# classe do .cre -> bit de "nao pode usar" do item (+0x1e). 13 e 17 a 19 em diante: feiticeiro e xama seguem o mago e o druida
BIT_CLASSE = {1: 18, 2: 11, 3: 7, 4: 22, 5: 6, 6: 20, 7: 13, 8: 14, 9: 17, 10: 16, 11: 30, 12: 21, 13: 19, 14: 8, 15: 9, 16: 12, 17: 15,
              18: 10, 19: 18, 20: 29}


def tabela_equipamento(tpa):
    """{cre: (proficiencias, {posicao: (item, reserva, quantidade)})} lida do nosso .tpa"""
    lugar, out = {w: p for p, w in WEIDU.items()}, {}
    for b in tpa.split("ACTION_FOR_EACH uv_c IN ")[1:]:
        prof = {int(t): int(n) for t, n in re.findall(r"qual = (\d+) pontos = (\d+)", b)}
        itens = {lugar[w]: (i, r, int(q)) for q, w, i, r in re.findall(r"qtd = (\d+) STR_VAR lugar = ~(\w+)~ item = ~([^~]+)~ reserva = ~([^~]*)~", b)}
        for c in re.findall(r"~([^~]+)~", b.split("BEGIN")[0]):
            out[c] = (prof, itens)
    return out


def fatiar(tpa, parte, quem=()):
    """o .tpa so com os personagens da parte k de n (ou so os de quem); o comeco (indice dos itens) fica inteiro"""
    k, n = parte
    comeco, *blocos = tpa.split("ACTION_FOR_EACH uv_c IN ")
    return comeco + "".join("ACTION_FOR_EACH uv_c IN " + b for b in blocos[k::n] if not quem or any(f"~{c}~" in b.split("BEGIN")[0] for c in quem))


def resto_cre(d):
    """tudo o que o mod nao pode mudar num .cre: cabecalho sem os enderecos, magias e os efeitos que nao sao proficiencia"""
    v = struct.unpack_from("<12I", d, 0x2A0)  # conhecidas, memorizacao, memorizadas (endereco, quantos), posicoes, itens (e, q), efeitos (e, q)
    ko, kq, mo, mq, zo, zq, _so, _io, _iq, eo, eq = v[:11]
    tam = 264 if d[0x33] else 48
    efeitos = [d[eo + tam * i:eo + tam * (i + 1)] for i in range(eq)]
    fica = [e for e in efeitos if struct.unpack_from("<I" if d[0x33] else "<H", e, 8 if d[0x33] else 0)[0] != 233]
    # o WeiDU regrava o nome das magias em maiusculas; para o jogo e a mesma coisa
    guardadas = [d[zo + 12 * i:zo + 12 * i + 12].upper() for i in range(zq)]
    espacos = [(*e[:4], e[5], guardadas[e[4]:e[4] + e[5]]) for e in (struct.unpack_from("<4H2I", d, mo + 16 * i) for i in range(mq))]
    return d[:0x2A0], d[0x2CC:0x2D4], d[ko:ko + 12 * kq].upper(), espacos, fica


def mesmos_espacos(a, d):
    """iguais, a nao ser quando a ficha original declara mais magias do que traz (Viconia): ai o WeiDU completa a lista"""
    return len(a) == len(d) and all(x[:5] == y[:5] and y[5][:len(x[5])] == x[5] and len(y[5]) in (len(x[5]), x[4]) for x, y in zip(a, d))


def onde(p, q):
    if isinstance(p, list):
        return f" ({len(p)} -> {len(q)})"
    k = next((i for i, (a, b) in enumerate(zip(p, q)) if a != b), min(len(p), len(q)))
    return f" ({len(p)} -> {len(q)} bytes, em {k}: {p[k // 4 * 4:][:24]} -> {q[k // 4 * 4:][:24]})"


def conferir_cre(nome, antes, depois, prof, itens, item):
    """item(nome) = {"flags", "pilha", "nao_usa"} ou None se nao existe"""
    a, d = ler_cre(antes), ler_cre(depois)
    partes = ("cabecalho", "dialogo", "magias conhecidas", "magias memorizadas", "outros efeitos")
    erros = [f"{nome}: mudou {x}{onde(p, q)}" for x, p, q in zip(partes, resto_cre(antes), resto_cre(depois))
             if not (mesmos_espacos(p, q) if x == "magias memorizadas" else p == q)]
    if {t: n for t, n in d["prof"].items() if n} != prof:
        erros.append(f"{nome}: proficiencias {d['prof']} != {prof}")
    postos = []
    for p, (i, reserva, q) in itens.items():
        certo = i if item(i) or not reserva else reserva
        x = item(certo)
        if not x:
            erros.append(f"{nome}: {certo} nao existe")
            continue
        q = min(q, x["pilha"]) if x["pilha"] > 1 else q
        if d["itens"].get(p) != (certo, q):
            erros.append(f"{nome}: {p} = {d['itens'].get(p)}, esperado {(certo, q)}")
        bit = BIT_CLASSE.get(depois[0x273])
        if bit is not None and x["nao_usa"] >> bit & 1:
            erros.append(f"{nome}: a classe dele nao usa {certo}")
        postos.append(certo)
    ficou = [i for i, _ in d["itens"].values()]
    for i, _ in a["itens"].values():
        x = item(i)
        if i not in ficou and x and x["flags"] & 0x44 != 0x4:
            erros.append(f"{nome}: perdeu {i}")
    if len(d["itens"]) != struct.unpack_from("<I", depois, 0x2C0)[0]:
        erros.append(f"{nome}: ha item sem posicao")
    return erros


def conferir_equipamento(antes, depois, mudados, tabela, item):
    """antes e depois = {cre: bytes}; mudados = os .cre que o mod tocou"""
    erros = [] if tabela and mudados == set(tabela) else [f".cre a mais ou a menos: {sorted(mudados ^ set(tabela))[:10]}"]
    for n, (prof, itens) in tabela.items():
        erros += conferir_cre(n, antes[n], depois[n], prof, itens, item)
    return erros


DROW = ("viconi viconi4 viconi6 viconi6_ viconi7 viconi8 viconi9 viconi11 viconi13 viconi16 baeloth baelot7").split()
SEM_TABELA = {"aerbod01", "a", "cebear01", "cernd13b", "bdimdead", "bdshimoe", "imoendrm", "naldead", "sarev1", "sarevo", "sarevo2",
              "e31", "e32", "e33", "e34", "e35", "e36", "garrick", "quayle"}  # corpo, forma, sonho, inimigo, participacao que nao entra na equipe
NOVAS = {12: "uvs_sol", 13: "uvs_bosq", 14: "uvs_avar", 15: "uvs_escu", 16: "uvs_leve", 17: "uvs_roch", 18: "uvs_mlua", 19: "uvs_mbos",
         20: "uvs_mdro", 21: "uvs_omon", 22: "uvs_ocin"}
PASSIVOS = {11: [(59, 10), (275, 10)], 13: [(59, 5), (275, 5)], 19: [(59, 5), (275, 5)]}
RACA = {11: 2, 13: 2, 14: 2, 15: 4, 16: 5, 17: 6, 18: 3, 19: 3, 21: 7, 23: 1}


def tabela_subracas(tpa):
    """{ficha: numero da sub-raca} do bloco uv_quem"""
    bloco = tpa[tpa.index("ASSOCIATIVE_ARRAY uv_quem"):]
    bloco = bloco[:bloco.index("\nEND")]
    return {c: int(n) for n, cs in re.findall(r"(\d+) => ~([^~]*)~", bloco) for c in cs.split()}


def listas_cre(d):
    """(efeitos, magias conhecidas, magias memorizadas) como listas de bytes"""
    def v(o, tam):
        o, q = struct.unpack_from("<II", d, o)
        return [d[o + tam * i:o + tam * (i + 1)] for i in range(q)]
    return v(0x2C4, 264), v(0x2A0, 12), v(0x2B0, 12)


def efeito(e):
    return (*struct.unpack_from("<I", e, 8), *struct.unpack_from("<iI", e, 0x14), res(e[0xA0:0xC0]))


def fixo_cre(d):
    """cabecalho sem os 5 ponteiros e contagens que uma insercao muda, mais itens e posicoes"""
    so, io, iq = struct.unpack_from("<III", d, 0x2B8)
    return d[:0x2A0] + d[0x2CC:0x2D4] + d[io:io + 20 * iq] + d[so:so + 80]


def conferir_subraca(nome, antes, depois, n):
    """a ficha ganhou exatamente os efeitos da sub-raca n (None = drow: poderes e magias, efeitos do mod Subrace)"""
    erros = []
    ea, ca, ma = listas_cre(antes)
    ed, cd, md = listas_cre(depois)
    if fixo_cre(antes) != fixo_cre(depois):
        erros.append(f"{nome}: mudou algo alem de efeitos e magias")
    if ed[:len(ea)] != ea:
        erros.append(f"{nome}: efeitos antigos mudaram")
    novos = [efeito(e) for e in ed[len(ea):]]
    if n is None:
        ganhou = sorted(res(x[:8]) for x in cd if x not in ca)
        quer = ["spwi126", "spwi228", "uvdesc", "uvdluz"] if antes[0x273] == 19 else ["sppr116", "uvdesc", "uvdluz"]
        if ganhou != quer or not all(x in cd for x in ca) or novos:
            erros.append(f"{nome}: drow com magias {ganhou}, efeitos {novos}")
        nm = [res(x[:8]) for x in md]
        if nm.count("uvdluz") != 1 or nm.count("uvdesc") != 1 or nm.count("spwi126") != (nm.count("spwi112") if antes[0x273] == 19 else 0):
            erros.append(f"{nome}: cargas erradas")
        return erros
    if antes[0x272] != RACA[n] and not (antes[0x272] == 149 and nome.startswith("branwe")):  # petrificada; bg4900.bcs a volta humana
        erros.append(f"{nome}: raca {antes[0x272]} nao combina com a sub-raca {n}")
    if (ca, ma) != (cd, md):
        erros.append(f"{nome}: magias mudaram")
    corpo = [e[:2] for e in novos if e[0] not in (142, 187)]
    if corpo != PASSIVOS.get(n, []) or [e for e in novos if e[0] == 187] != [(187, n, 0, "subrace")]:
        erros.append(f"{nome}: efeitos {novos} para a sub-raca {n}")
    if len([e for e in novos if e[0] == 142]) != (n != 23):
        erros.append(f"{nome}: icone faltando ou sobrando")
    return erros


def conferir_600(antes, novo, mudados, tabela, l):
    """fichas, cobertura, tela e scripts do componente 600"""
    erros = []
    querem = set(tabela) | set(DROW)
    if mudados != querem:
        erros.append(f".cre fora da tabela: {sorted(mudados - querem)[:8]}; na tabela sem mudar: {sorted(querem - mudados)[:8]}")
    dv = lambda d: res(d[0x280:0x2A0])  # noqa: E731
    donos = {dv(antes[n]) for n in querem}
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0" and dv(d) in donos and n not in querem | SEM_TABELA:
            erros.append(f"{n}: recrutavel ({dv(d)}) sem sub-raca")
    for n in querem & mudados:
        erros += conferir_subraca(n, antes[n], novo.ler(n, "cre"), tabela.get(n))
    for b in ("baldur", "baldur25", "bdbaldur"):
        bcs = novo.ler(b, "bcs").lower()
        erros += [f"{b}.bcs sem o gancho de {m}" for m in NOVAS.values() if m.encode() not in bcs]
    erros += [f"{m}.spl nao existe" for m in NOVAS.values() if novo.ler(m, "spl")[:4] != b"SPL "]
    return erros + conferir_tela(novo.ler("m_zzsubr", "lua") or next(
        p.read_bytes() for k, p in novo.over.items() if k == "m_zzsubr.lua"))


def conferir_tela(lua):
    """roda a tela do mod no luajit com o jogo falso: cada raca lista as suas sub-racas e cada numero tem nome e descricao"""
    quer = {1: [10, 1, 2], 2: [12, 13, 14, 3, 4, 11], 3: [18, 19, 20], 4: [15, 5, 6], 5: [16, 7, 8], 6: [17, 9], 7: [21, 22]}
    prova = """Infinity_FetchString=function(x) return 'S'..tostring(x) end
t=function(x) return x end
assert(loadstring(io.read('*a')))()
for r=1,7 do createSubraceTable(r) local s={} for _,v in ipairs(sbSubraceData) do s[#s+1]=v[3] end print(table.concat(s,' ')) end
for i=1,22 do local v=sbSubraceDataEx[i] assert(v and v[3]==i,'ordem '..i) assert(i==10 or subt(i)~='','nome '..i) end
srText='X' assert(zzSubraceString({race=1,PC=0})=='S1 ( X )','ficha do recrutavel')"""
    r = subprocess.run(["luajit", "-e", prova], input=lua, capture_output=True, timeout=20)
    if r.returncode:
        return [f"tela: {r.stderr.decode(errors='replace')[:200]}"]
    tem = [[int(x) for x in li.split()] for li in r.stdout.decode().splitlines()]
    return [f"tela: raca {k} lista {tem[k - 1]}, esperado {v}" for k, v in quer.items() if tem[k - 1] != v]


def conferir_escondidas(antes, depois):
    """hidespl.2da: so SPWI126, SPWI228 e SPPR116 deixam de ser escondidas"""
    a, d = ([x.split() for x in t.decode("latin-1").splitlines() if x.strip()] for t in (antes, depois))
    alvo = {"SPWI126", "SPWI228", "SPPR116"}
    certo = [[x[0], "0", *x[2:]] if x[0].upper() in alvo else x for x in a]
    return [] if certo == d and {x[0].upper() for x in d} >= alvo else ["hidespl.2da: mudou o que nao devia, ou falta uma das tres"]


def scripts(l):
    return {n: l.ler(n, "bcs").decode("latin-1").replace("\r\n", "\n") for n in ("baldur", "baldur25", "bdbaldur")}


def resumo(pasta):
    return {p.name.lower(): hashlib.sha256(p.read_bytes()).hexdigest() for p in (pasta / "override").iterdir() if p.is_file()}


def weidu(pasta, *args):
    cmd = ["./weidu", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--language", "0", *args, "univo_eet/univo_eet.tp2"]
    r = subprocess.run(cmd, cwd=pasta, capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL, timeout=1800)
    return r.returncode, r.stdout + r.stderr


def vestidor(novo):
    ficha = {}

    def de_vestir(n):
        if n not in ficha:
            d = novo.ler(n, "itm")
            ficha[n] = dict(zip(("flags", "nao_usa", "pilha"), struct.unpack_from("<I", d, 0x18) + struct.unpack_from("<I", d, 0x1E)
                                + struct.unpack_from("<H", d, 0x38))) if d[:4] == b"ITM " else None
        return ficha[n]
    return de_vestir


def conferir_espera(copia, dlgs):
    tabela = {d.lower() for *_, falas in gerar_espera.TABELA.values() for d in falas}
    erros = [] if dlgs == tabela else [f"dialogos mudados fora da tabela ou faltando: {sorted(dlgs ^ tabela)}"]
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["./weidu", "--use-lang", "pt_BR", "--out", t, *(d + ".dlg" for d in sorted(tabela))],
                       cwd=copia, capture_output=True)
        return erros + gerar_espera.conferir(t, depois=True)


def provar(origem, comps, manter=False, parte=(0, 1), quem=()):
    """instala os componentes numa copia, confere cada um e desinstala. Devolve os erros."""
    copia, erros = Path.home() / "Jogos" / f"_prova-univo-eet-{'-'.join(comps)}-{parte[0]}-{os.getpid()}", []
    subprocess.run(["cp", "-a", "--reflink=always", str(origem), str(copia)], check=True)
    try:
        shutil.copytree(MOD, copia / "univo_eet", ignore=shutil.ignore_patterns("backup"))
        fatia = copia / "univo_eet/lib/equipamento.tpa"
        fatia.write_text(fatiar(fatia.read_text(encoding="utf-8"), parte, quem), encoding="utf-8")
        antes_arq, l = resumo(copia), Leitor(copia)
        antes, scr, gam = lojas(l), scripts(l), l.ler("baldur", "gam")
        tabela = tabela_unicos((MOD / "lib/unicos.baf").read_text())
        hospedes = tabela_estalagem((MOD / "lib/estalagem.tpa").read_text())
        trajes = tabela_equipamento(fatia.read_text(encoding="utf-8"))
        salas = ler_salas(l, hospedes) if "400" in comps else {}
        cre_antes = {n: l.ler(n, "cre") for n in trajes}
        subs = tabela_subracas((MOD / "lib/subracas.tpa").read_text(encoding="utf-8"))
        cre_600 = {n: l.ler(n, "cre") for n in (*subs, *DROW)} if "600" in comps else {}
        escondidas = l.ler("hidespl", "2da")
        cache = {}

        def item(n):
            if n not in cache:
                d = l.ler(n, "itm")
                cache[n] = ler_itm(d) if d[:4] == b"ITM " and len(d) >= 0x72 else None
            return cache[n]
        cod, saida = weidu(copia, *(x for c in comps for x in ("--force-install", c)))
        instalados = saida.count("SUCCESSFULLY INSTALLED") + saida.count("INSTALADO COM SUCESSO")
        if cod or "ERROR" in saida or instalados != len(comps):
            ruins = [x for x in saida.splitlines() if re.search(r"ERROR|FAIL|not found|Not_found|PARSE", x)]
            return [f"o WeiDU saiu com {cod}, {instalados} de {len(comps)} instalados", *ruins[:15]]
        novo = Leitor(copia)
        if "100" in comps and "200" in comps:
            erros += comparar(antes, lojas(novo), item) + conferir_novos(novo)
        if "300" in comps:
            erros += conferir_scripts(scr, scripts(novo), tabela) + conferir_vendas(antes, tabela)
        if "400" in comps:
            erros += conferir_gam(gam, novo.ler("baldur", "gam"), hospedes) + conferir_salas(salas, hospedes)
        agora = resumo(copia)
        mudados = {k[:-4] for k in set(agora) | set(antes_arq) if k.endswith(".cre") and agora.get(k) != antes_arq.get(k)}
        if "500" in comps:
            erros += conferir_equipamento(cre_antes, {n: novo.ler(n, "cre") for n in trajes}, mudados, trajes, vestidor(novo))
        elif "600" in comps:
            erros += conferir_600(cre_600, novo, mudados, subs, l)
        elif mudados:
            erros.append(f".cre mudados sem o componente 500 nem 600: {sorted(mudados)[:8]}")
        if "610" in comps:
            erros += conferir_escondidas(escondidas, novo.ler("hidespl", "2da"))
        if "620" in comps:
            dlgs = {k[:-4] for k in set(agora) | set(antes_arq) if k.endswith(".dlg") and agora.get(k) != antes_arq.get(k)}
            erros += conferir_espera(copia, dlgs)
        cod, _saida = weidu(copia, *(x for c in comps for x in ("--force-uninstall", c)))
        volta = resumo(copia)
        if cod or volta != antes_arq:
            dif = [k for k in set(volta) | set(antes_arq) if volta.get(k) != antes_arq.get(k)]
            erros.append(f"desinstalar (saida {cod}) deixou {len(dif)} arquivo(s) diferentes: {dif[:8]}")
        return erros
    finally:
        if not manter:
            shutil.rmtree(copia, ignore_errors=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta", nargs="?")
    ap.add_argument("--so", nargs="+", choices=[c for g in GRUPOS for c in g])
    ap.add_argument("--quem", nargs="+", default=(), help="so estes .cre do componente 500 (prova rapida)")
    ap.add_argument("--manter", action="store_true")
    a = ap.parse_args(argv)
    fotos = sorted((Path.home() / "Jogos/EET-ptBR/_fotos").glob("eet-ANTES-*"), key=lambda p: p.name[-15:])
    prontas = sorted((Path.home() / "Jogos/EET-ptBR/_fotos").glob("eet-PRONTA-*"), key=lambda p: p.name[-13:])

    def origem(g):
        if a.pasta:
            return Path(a.pasta).expanduser()
        lista = prontas if "620" in g else fotos
        return lista[-1] if lista else None
    grupos = [("500",)] if a.quem else [tuple(a.so)] if a.so else GRUPOS
    tarefas = [(g, (k, n)) for g in grupos for n in [PARTES if g == ("500",) and not a.quem else 1] for k in range(n)]
    for g in grupos:
        if not origem(g) or not (origem(g) / "chitin.key").exists():
            print("sem pasta de jogo para copiar:", "+".join(g))
            return 2
        print(f"{'+'.join(g)}: copia de {origem(g)}", flush=True)
    ruim = False
    with ProcessPoolExecutor(len(tarefas)) as ex:
        feitos = [(g, p, ex.submit(provar, origem(g), g, a.manter, p, a.quem)) for g, p in tarefas]
        for g, (k, n), f in feitos:
            erros = f.result()
            rotulo = "+".join(g) + (f" parte {k + 1}/{n}" if n > 1 else "")
            print(f"{rotulo}: {'REPROVADO, ' + str(len(erros)) + ' erro(s)' if erros else 'APROVADO'}", flush=True)
            for e in erros[:40]:
                print("  ERRO", e)
            ruim = ruim or bool(erros)
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main())
