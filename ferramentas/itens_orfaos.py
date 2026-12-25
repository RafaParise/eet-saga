#!/usr/bin/env python3
"""itens_orfaos.py - item que existe no jogo e que o jogador nunca consegue (so le, nunca escreve no jogo).

Pedidos P48 e P22 do Rafael (23/12/2026): itens ocultos ou quebrados DO ORIGINAL. Compara com uma foto de antes para saber de quem e o item.
Classes:
- PEDIDO: nenhum lugar entrega, mas um roteiro ou dialogo o cita (procura, tira ou usa) (missao que nao se cumpre);
- OCULTO: nenhum lugar entrega e ninguem procura;
- PRESO: so aparece no corpo de criatura, marcado para nao cair, ou na mao por efeito de magia (quase sempre certo: arma natural).
Fonte = chao ou bau de area, loja que alguem abre, criatura usada que deixa cair, acao de roteiro ou dialogo, efeito de magia, linha de sorteio usada.
Nome igual em outro arquivo que se consegue tira o item da lista. Criatura "usada" = citada por area, roteiro, dialogo, tabela ou magia.
Cada caso e hipotese: ler o roteiro antes de mexer.
Uso: python3 ferramentas/itens_orfaos.py JOGO [--antes FOTO_SEM_O_MOD] [--json ARQUIVO] [--tudo]
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import EQUIPAMENTO, Leitor, ler_itm, ler_sto, res  # noqa: E402
from unicos_repetidos import RE_ASPAS, atores_are, chave_nome, entregas_bcs, entregas_dlg, itens_cre, textos_dlg  # noqa: E402

SORTEIOS = {"rndtres", "rndtreas"}


def sorteios(texto):
    """{linha: itens} de uma tabela de sorteio; 'item*3' e 'item' sao o mesmo."""
    g = collections.defaultdict(set)
    for linha in texto.lower().splitlines()[3:]:
        p = linha.split()
        if len(p) > 1:
            g[p[0]] |= {q for x in p[1:] for q in re.split(r"[*,]\d*", x) if q}
    return g


def espalhar(tem, linhas):
    """Linha de sorteio usada entrega os itens dela, que podem ser outra linha."""
    fila = [n for n in linhas if n in tem]
    while fila:
        for it in linhas[fila.pop()]:
            if it not in tem:
                tem.add(it)
                if it in linhas:
                    fila.append(it)
    return tem


CRIA_CRIATURA = {67, 135, 151, 410}  # invocar, virar bicho, trocar-se por outro (a forma de dragao do Abazigal e a JWSP02)
CRIA_ITEM = {122, 255}  # poe na mochila


def de_efeitos(d, tipo):
    """(criaturas, itens que vao para a mochila, armas que a magia poe na mao) dos efeitos de um .spl, .itm ou .eff"""
    pares = []
    if tipo == "eff":
        if d[8:16] == b"EFF V2.0" and len(d) >= 0x38:
            pares = [(struct.unpack_from("<I", d, 0x10)[0], res(d[0x30:0x38]))]
    elif len(d) >= 0x72:
        o, = struct.unpack_from("<I", d, 0x6A)
        pares = [(struct.unpack_from("<H", d, p)[0], res(d[p + 0x14:p + 0x1C])) for p in range(o, len(d) - 47, 48)]
    return ({r for op, r in pares if op in CRIA_CRIATURA}, {r for op, r in pares if op in CRIA_ITEM}, {r for op, r in pares if op == 111})


def levantar(l):
    tem, presos, procurados, citados, linhas = set(), set(), collections.defaultdict(set), set(), collections.defaultdict(set)
    for tipo in ("spl", "itm", "eff"):
        for n in l.nomes(tipo):
            bichos, mochila, mao = de_efeitos(l.ler(n, tipo), tipo)
            citados |= bichos
            tem |= mochila
            presos |= mao
    for n in l.nomes("bcs"):
        t = l.ler(n, "bcs").decode("latin-1")
        cita = {x.lower() for x in RE_ASPAS.findall(t)}
        citados |= cita
        entrega = entregas_bcs(t)
        tem |= entrega
        for x in cita - entrega:
            procurados[x].add("bcs:" + n)
    for n in l.nomes("dlg"):
        d = l.ler(n, "dlg")
        acoes = textos_dlg(d)
        citados |= {x.lower() for x in RE_ASPAS.findall(acoes)}
        tem |= entregas_dlg(acoes)
        for x in RE_ASPAS.findall(d.decode("latin-1")):
            procurados[x.lower()].add("dlg:" + n)
    for n in l.nomes("2da"):
        t = l.ler(n, "2da").decode("latin-1")
        if n in SORTEIOS:
            for k, v in sorteios(t).items():
                linhas[k] |= v
        else:
            citados |= set(t.lower().split())
    for n in l.nomes("are"):
        d = l.ler(n, "are")
        if d[:8] == b"AREAV1.0":
            citados |= atores_are(d)
            q, = struct.unpack_from("<H", d, 0x76)
            o, = struct.unpack_from("<I", d, 0x78)
            tem |= {res(d[o + 20 * k:o + 20 * k + 8]) for k in range(q)}
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0" and n in citados:
            for it, cai in itens_cre(d)[0]:
                (tem if cai else presos).add(it)
    for n in l.nomes("sto"):
        d = l.ler(n, "sto")
        if d[:8] == b"STORV1.0" and (n in citados or n in tem):
            tem |= {it for it, _q, _i in ler_sto(d)[2]}
    return espalhar(tem, linhas), presos, procurados


def classificar(l, alvo=None):
    """[(classe, arquivo, nome, equipamento, quem procura)] dos itens de `alvo` (todos, se None) que nao se conseguem."""
    tem, presos, procurados = levantar(l)
    dados = {}
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if d[:4] == b"ITM " and len(d) >= 0x72:
            i = ler_itm(d)
            dados[n] = (l.txt(i["ident"]) or l.txt(i["geral"]), i["cat"] in EQUIPAMENTO)
    nomes_tidos = {chave_nome(nome) for n, (nome, _e) in dados.items() if n in tem and nome}
    out = []
    for n, (nome, equip) in sorted(dados.items()):
        if n in tem or (alvo is not None and n not in alvo) or not nome or chave_nome(nome) in nomes_tidos:
            continue
        quem = sorted(procurados.get(n, ()))
        out.append(("PRESO" if n in presos else "PEDIDO" if quem else "OCULTO", n, nome, equip, quem))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta")
    ap.add_argument("--antes", help="foto do jogo sem o mod: so saem os itens que ele trouxe")
    ap.add_argument("--json")
    ap.add_argument("--tudo", action="store_true", help="lista tambem os PRESO")
    a = ap.parse_args(argv)
    l = Leitor(a.pasta)
    alvo = set(l.nomes("itm")) - set(Leitor(a.antes).nomes("itm")) if a.antes else None
    v = classificar(l, alvo)
    if a.json:
        Path(a.json).write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(alvo) if alvo is not None else 'todos os'} itens olhados; sem fonte: {dict(collections.Counter(x[0] for x in v))}")
    for classe, n, nome, equip, quem in sorted(v):
        if classe != "PRESO" or a.tudo:
            print(f"{classe:6} {n:8} {nome}{'' if equip else ' (nao e equipamento)'}{' <- ' + ', '.join(quem[:5]) if quem else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
