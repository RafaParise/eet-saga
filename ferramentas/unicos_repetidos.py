#!/usr/bin/env python3
"""unicos_repetidos.py - de quantos lugares DIFERENTES o jogador consegue o mesmo item unico (so le, nunca escreve no jogo).

Pedido do Rafael de 22/12/2026: docs/LOJAS-E-ITENS-UNICOS.md. Em relacao ao lojas_itens.py:
- junta copias do mesmo item com arquivo diferente (mesmo nome identificado, ex.: a do BG1 e a do BG2);
- le o que scripts (.bcs) e dialogos (.dlg) entregam ou poem em loja;
- criatura so conta se esta numa area ou se algum script, dialogo ou tabela a cita, e se o item PODE cair;
- versoes da mesma criatura e da mesma loja (mesmo nome na tela) contam uma vez: varios 'Guerreiro Drow' viram um so;
- fora: comeco avulso no Dragonspear ou no Trono, passagem entre jogos e forja (ver as constantes);
- Black Pits (bp*, ohb*) fica a parte: e outra partida.
Roteiro pode dar o MESMO exemplar por dois caminhos (recompensa ou roubo): cada caso se le antes de cortar.
Uso: python3 ferramentas/unicos_repetidos.py [PASTA_DO_JOGO] [--json ARQUIVO] [--minimo 2]
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import EQUIPAMENTO, Leitor, ler_itm, ler_sto, res, unico  # noqa: E402

# acao -> qual dos textos entre aspas e o item entregue
ACOES_BCS = {82: 0, 140: 0, 256: 1, 278: 0, 356: 1, 363: 1}
ACOES_DLG = {"createitem": 0, "giveitemcreate": 0, "createitemglobal": 2, "takeitemreplace": 0, "transformitem": 1, "addstoreitem": 1}
RE_ACAO_BCS = re.compile(r'AC\n(\d+)OB\n.*?"([^"]*)" ?"([^"]*)" ?AC\n', re.S)
RE_ACAO_DLG = re.compile(r"\b(" + "|".join(ACOES_DLG) + r")\s*\(([^)]*)", re.I)
# Nao sao copias (conferido nos scripts em 22/12/2026): bd0120/bdgear/bdintro so agem com SOD_fromimport = 0 (personagem criado direto
# no Dragonspear; o EET poe 1 na passagem, em bdsodtrn) e bag19..bag30 sao o kit de quem comeca direto no Trono de Bhaal.
COMECO_AVULSO = {"bd0120", "bdgear", "bdintro"}
RE_SACO_AVULSO = re.compile(r"bag(19|2\d|30)[a-e]?$")
# bdsodimp tira o item do Dragonspear da equipe e uma area do BG2 o devolve; ohimport tira da loja do Ribald o que veio do BG1.
RE_PASSAGEM = re.compile(r'"GLOBAL(BD_SOD_IMPORT|OH_IMPORT)', re.I)
FORJAS = {"botsmith", "kpforge"}  # o Cromwell e a forja montam o item a partir das partes, que tem o mesmo nome
RE_ASPAS = re.compile(r'"([^"]*)"')


def entregas_bcs(texto):
    """Itens que um .bcs compilado entrega. O fim da acao e a linha '... "a" "b" AC', depois dos 3 objetos."""
    out = set()
    for bloco in texto.split("CR\nCO\n"):
        if RE_PASSAGEM.search(bloco):
            continue
        for num, a, b in RE_ACAO_BCS.findall(bloco):
            if int(num) in ACOES_BCS and (a, b)[ACOES_BCS[int(num)]]:
                out.add((a, b)[ACOES_BCS[int(num)]].lower())
    return out


def entregas_dlg(texto):
    out = set()
    for acao, args in RE_ACAO_DLG.findall(texto):
        asp = RE_ASPAS.findall(args)
        k = ACOES_DLG[acao.lower()]
        if len(asp) > k and asp[k]:
            out.add(asp[k].lower())
    return out


def textos_dlg(d):
    """So a tabela de ACOES do .dlg (os gatilhos tambem citam itens, mas nao entregam)."""
    if d[:8] != b"DLG V1.0" or len(d) < 0x30:
        return ""
    o, n = struct.unpack_from("<II", d, 0x28)
    partes = []
    for i in range(n):
        p, t = struct.unpack_from("<II", d, o + 8 * i)
        partes.append(d[p:p + t].decode("latin-1"))
    return "\n".join(partes)


def itens_cre(d):
    """[(item, pode_cair)] e a variavel de morte."""
    o, q = struct.unpack_from("<II", d, 0x2BC)
    itens = [(res(d[p:p + 8]), not struct.unpack_from("<I", d, p + 0x10)[0] & 8) for p in range(o, o + 20 * q, 20)]
    return itens, res(d[0x280:0x2A0])


def atores_are(d):
    o, = struct.unpack_from("<I", d, 0x54)
    n, = struct.unpack_from("<H", d, 0x58)
    return {res(d[o + 0x110 * i + 0x80:o + 0x110 * i + 0x88]) for i in range(n)}


def campanha(nome):
    return "blackpits" if nome.startswith(("bp", "ohb")) else "saga"


def chave_nome(nome):
    return re.sub(r"\s+", " ", nome).strip().lower()


def levantar(l):
    itens, fontes = {}, collections.defaultdict(set)
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if d[:4] == b"ITM " and len(d) >= 0x72:
            i = ler_itm(d)
            nome = l.txt(i["ident"])
            if i["cat"] in EQUIPAMENTO and unico(l.txt(i["geral"]), nome) and i["flags"] & 4:
                itens[n] = {"nome": nome, "enc": i["enc"], "critico": bool(i["flags"] & 1)}
    citados = set()
    for ext, ler, texto in (("bcs", entregas_bcs, lambda d: d.decode("latin-1")), ("dlg", entregas_dlg, textos_dlg)):
        for n in l.nomes(ext):
            t = texto(l.ler(n, ext))
            citados |= {x.lower() for x in RE_ASPAS.findall(t)}
            if n in COMECO_AVULSO or n in FORJAS:
                continue
            for it in ler(t):
                fontes[it].add((campanha(n), ext, n))
    for n in l.nomes("2da"):
        citados |= set(l.ler(n, "2da").decode("latin-1").lower().split())
    for n in l.nomes("are"):
        d = l.ler(n, "are")
        if d[:8] == b"AREAV1.0":
            citados |= atores_are(d)
            q, = struct.unpack_from("<H", d, 0x76)
            o, = struct.unpack_from("<I", d, 0x78)
            for k in range(q):
                fontes[res(d[o + 20 * k:o + 20 * k + 8])].add((campanha(n), "chao", n))
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0" and n in citados:
            v, morte = itens_cre(d)
            quem = l.txt(struct.unpack_from("<i", d, 8)[0]) or (morte if morte not in ("", "none") else n)
            for it, cai in v:
                if cai:
                    fontes[it].add((campanha(n), "cre", quem))
    for n in l.nomes("sto"):
        d = l.ler(n, "sto")
        if d[:8] == b"STORV1.0" and not RE_SACO_AVULSO.match(n):
            tipo, nome, v = ler_sto(d)
            for it, _q, _inf in v:
                fontes[it].add((campanha(n), "recipiente" if tipo == 5 else "loja", l.txt(nome) or n))
    return itens, fontes


def agrupar(itens, fontes):
    """{nome: {arquivos, saga, blackpits, critico}}"""
    g = {}
    for n, i in itens.items():
        x = g.setdefault(chave_nome(i["nome"]), {"nome": i["nome"], "arquivos": {}, "saga": set(), "blackpits": set(), "critico": False})
        x["critico"] |= i["critico"]
        x["arquivos"][n] = sorted(f"{t}:{q}" for _c, t, q in fontes.get(n, ()))
        for c, t, q in fontes.get(n, ()):
            x[c].add(f"{t}:{q}")
    return {k: {**x, "saga": sorted(x["saga"]), "blackpits": sorted(x["blackpits"])} for k, x in g.items()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta", nargs="?", default=str(Path.home() / "Jogos/EET-ptBR/eet"))
    ap.add_argument("--json")
    ap.add_argument("--minimo", type=int, default=2)
    a = ap.parse_args(argv)
    g = agrupar(*levantar(Leitor(a.pasta)))
    if a.json:
        Path(a.json).write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding="utf-8")
    rep = sorted((x for x in g.values() if len(x["saga"]) >= a.minimo), key=lambda x: (len(x["saga"]), x["nome"]))
    faixas = collections.Counter(min(len(x["saga"]), 10) for x in g.values())
    print(f"{len(g)} nomes unicos; por numero de lugares na saga (10 = 10 ou mais): {dict(sorted(faixas.items()))}")
    for x in rep:
        print(f"{len(x['saga']):3} {x['nome']} [{','.join(x['arquivos'])}]{' CRITICO' if x['critico'] else ''}: {'; '.join(x['saga'][:12])}")
    so_bp = [x["nome"] for x in g.values() if x["blackpits"] and not x["saga"]]
    print(f"so no Black Pits ({len(so_bp)}): {'; '.join(sorted(so_bp))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
