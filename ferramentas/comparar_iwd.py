#!/usr/bin/env python3
"""comparar_iwd.py - o que o Icewind Dale original entrega e a conversao para o EET perdeu (so le, nunca escreve no jogo).

Pedido P48 do Rafael (23/12/2026). Compara o IWD:EE comprado com o EET que tem o iwd1_eet: areas (arNNNN x idNNNN), criaturas e lojas do
mesmo nome, itens que roteiros e dialogos entregam. O item vale pelo arquivo ou, se mudou, pelo NOME na tela; linha de sorteio
vale pelo nome dela (o original usa rndtreNN, o EET o nome antigo, ex.: DE5TRES).
Cada diferenca e hipotese: ha troca de proposito (item do BG no lugar do igual do IWD). Ler antes de consertar.
Uso: python3 ferramentas/comparar_iwd.py IWDEE EET [--equipamento] [--json ARQUIVO]
"""
import argparse
import collections
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from itens_orfaos import sorteios  # noqa: E402
from lojas_itens import EQUIPAMENTO, Leitor, ler_itm, ler_sto, res  # noqa: E402
from unicos_repetidos import chave_nome, entregas_bcs, entregas_dlg, itens_cre, textos_dlg  # noqa: E402


class Lado:
    def __init__(self, leitor):
        self.l = leitor
        self.nome, self.equip = {}, set()
        for n in leitor.nomes("itm"):
            d = leitor.ler(n, "itm")
            if d[:4] == b"ITM " and len(d) >= 0x72:
                i = ler_itm(d)
                self.nome[n] = leitor.txt(i["ident"]) or leitor.txt(i["geral"])
                if i["cat"] in EQUIPAMENTO:
                    self.equip.add(n)
        tabela = lambda t: sorteios(leitor.ler(t, "2da").decode("latin-1")) if t in leitor.nomes("2da") else {}  # noqa: E731
        a, b = tabela("rndtres"), tabela("rndtreas")
        por_itens = {frozenset(v): k for k, v in b.items()}
        self.apelido = {k: por_itens.get(frozenset(v), k) for k, v in a.items()}
        self.linhas = {**a, **b}

    def ver(self, it):
        """Como o item aparece ao jogador; None = nada (sem nome ou inexistente)."""
        if it in self.linhas:
            return "sorteio " + self.apelido.get(it, it)
        return self.nome.get(it) or None

    def area(self, n):
        d = self.l.ler(n, "are")
        if d[:8] != b"AREAV1.0":
            return []
        q, = struct.unpack_from("<H", d, 0x76)
        o, = struct.unpack_from("<I", d, 0x78)
        return [res(d[o + 20 * k:o + 20 * k + 8]) for k in range(q)]

    def cre(self, n):
        d = self.l.ler(n, "cre")
        return [i for i, cai in itens_cre(d)[0] if cai] if d[:8] == b"CRE V1.0" else []

    def sto(self, n):
        d = self.l.ler(n, "sto")
        return [x[0] for x in ler_sto(d)[2]] if d[:8] == b"STORV1.0" else []

    def entregas(self):
        """{item: roteiros e dialogos que o entregam}"""
        out = collections.defaultdict(set)
        for ext, f in (("bcs", lambda d: entregas_bcs(d.decode("latin-1"))), ("dlg", lambda d: entregas_dlg(textos_dlg(d)))):
            for n in self.l.nomes(ext):
                for it in f(self.l.ler(n, ext)):
                    if self.ver(it):
                        out[it].add(f"{ext}:{n}")
        return out


def casar(orig, a, eet, b):
    """(falta, sobra) em arquivos: casa primeiro pelo mesmo arquivo ou linha de sorteio, depois pelo nome na tela."""
    a = [(i, orig.apelido.get(i, i) if i in orig.linhas else i) for i in a if orig.ver(i)]
    resto = [i for i in b if eet.ver(i)]
    for chave in (lambda i, c: i == c, lambda i, c: chave_nome(eet.ver(i)) == chave_nome(orig.ver(c) or "")):
        fica = []
        for o, c in a:
            igual = next((i for i in resto if chave(i, c)), None)
            if igual is None:
                fica.append((o, c))
            else:
                resto.remove(igual)
        a = fica
    return [c for _o, c in a], resto


def comparar(orig, eet, serve=lambda lado, item: True):
    """[(tipo, recurso, [falta], [sobra])], com os nomes da tela; recurso sem par no EET sai com sobra None."""
    out = []
    mostra = lambda lado, v: [lado.ver(i) or i for i in v if serve(lado, i)]  # noqa: E731
    for ext, ler, par in (("are", Lado.area, lambda n: "id" + n[2:]), ("cre", Lado.cre, lambda n: n), ("sto", Lado.sto, lambda n: n)):
        la = set(eet.l.nomes(ext))
        for n in orig.l.nomes(ext):
            a = ler(orig, n)
            if par(n) not in la:
                v = mostra(orig, a)
                if v:
                    out.append((ext, n, v, None))
                continue
            falta, sobra = casar(orig, a, eet, ler(eet, par(n)))
            v = mostra(orig, falta)
            if v:
                out.append((ext, n, v, mostra(eet, sobra)))
    a, b = orig.entregas(), eet.entregas()
    nomes = {chave_nome(eet.ver(i)) for i in b if eet.ver(i)}
    for i, quem in sorted(a.items()):
        if i not in b and serve(orig, i) and chave_nome(orig.ver(i)) not in nomes:
            out.append(("roteiro", i, [orig.ver(i)], sorted(quem)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("iwdee")
    ap.add_argument("eet")
    ap.add_argument("--json")
    ap.add_argument("--equipamento", action="store_true", help="so equipamento e linhas de sorteio (os pergaminhos dependem do IWDification)")
    a = ap.parse_args(argv)
    serve = (lambda lado, i: i in lado.equip or i in lado.linhas) if a.equipamento else (lambda lado, i: True)
    v = comparar(Lado(Leitor(a.iwdee)), Lado(Leitor(a.eet)), serve)
    if a.json:
        Path(a.json).write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding="utf-8")
    print("diferencas:", dict(collections.Counter(t + (" sem par" if s is None else "") for t, _n, _f, s in v)))
    for t, n, falta, sobra in v:
        print(f"{t} {n}{': SEM PAR, tinha ' if sobra is None else ': falta '}{'; '.join(falta)}" + (f" | la ha a mais: {'; '.join(sobra)}" if sobra else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
